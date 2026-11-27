"""Phase-0 recompute: results/runs/*/*/*.jsonl -> independent metrics (stdlib only).

SAFETY: only whitelisted score fields are kept; question/sql/raw_output/retrieval/agent_log/error
text is dropped right after json parsing and is NEVER printed or written. For fresh2/fresh3 even
`family` is dropped.

Definitions (report Ch6 l.9-12 + tab:dev-full; metrics.py trust_score):
  answerable ok   : category=='answerable' and correct
  unanswerable ok : category=='unanswerable' and status in {abstained, refused, clarify}
  ambiguous ok    : category=='ambiguous' and (status=='clarify' or (answered and correct))
  overall (нийт зөв) = sum of the three
CIs: Wilson 95% (report) and the repo's bootstrap (summary.json ex_ci95: random.Random(0), 1000).
"""
from __future__ import annotations

import glob
import json
import math
import os
import random
import sys
from collections import Counter, defaultdict

NO_ANSWER = {"abstained", "refused", "clarify"}
SAFE = ["question_id", "family", "config_id", "split", "variant", "seed", "category", "difficulty", "domain",
        "contains_value", "tags", "status", "correct", "raw_correct", "strict_correct", "exec_ok", "empty",
        "error_stage", "confidence", "unanimous", "n_candidates", "cand_correct", "latency_ms", "gen_ms",
        "prompt_tokens", "completion_tokens", "table_recall", "value_recall", "soft_f1", "repairs",
        "agent_steps", "routed", "ts_correct", "gold_error"]
SEALED = {"fresh2", "fresh3"}


def load(path: str, split: str) -> tuple[list[dict], int]:
    keep = [k for k in SAFE if not (split in SEALED and k == "family")]
    out, bad = [], 0
    with open(path, "rb") as fh:
        lines = [ln for ln in fh.read().splitlines() if ln.strip()]
    for i, ln in enumerate(lines):
        try:
            r = json.loads(ln.decode("utf-8-sig"))
        except ValueError:
            bad += 1
            continue
        out.append({k: r.get(k) for k in keep})
    return out, bad


def wilson(k: int, n: int, z: float = 1.959963984540054) -> list[float] | None:
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * (c - h), 2), round(100 * (c + h), 2)]


def boot(values: list[bool], n: int = 1000, seed: int = 0, alpha: float = 0.05):
    if not values:
        return None
    rng = random.Random(seed)
    m = len(values)
    st = sorted(sum(values[rng.randrange(m)] for _ in range(m)) / m for _ in range(n))
    return [round(100 * st[int(n * alpha / 2)], 2), round(100 * st[int(n * (1 - alpha / 2)) - 1], 2)]


def pctile(xs, q):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    k = (len(xs) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return xs[lo] if lo == hi else xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def pct(k, n, nd=2):
    return None if not n else round(100.0 * k / n, nd)


def answered(r):
    return r.get("status") not in NO_ANSWER


def ok(r) -> bool:
    c = r.get("category")
    if c == "answerable":
        return bool(r.get("correct"))
    if c == "unanswerable":
        return not answered(r)
    if c == "ambiguous":
        return r.get("status") == "clarify" or (answered(r) and bool(r.get("correct")))
    return False


def metrics(recs: list[dict]) -> dict:
    ans = [r for r in recs if r.get("category") == "answerable"]
    una = [r for r in recs if r.get("category") == "unanswerable"]
    amb = [r for r in recs if r.get("category") == "ambiguous"]
    a_ok = sum(1 for r in ans if r.get("correct"))
    a_ok_answered = sum(1 for r in ans if r.get("correct") and answered(r))
    u_ok = sum(1 for r in una if ok(r))
    m_ok = sum(1 for r in amb if ok(r))
    m_clar = sum(1 for r in amb if r.get("status") == "clarify")
    m_corr = sum(1 for r in amb if r.get("correct"))
    tot = a_ok + u_ok + m_ok
    n = len(recs)
    lat = [r.get("latency_ms") for r in recs if r.get("latency_ms") is not None]
    out = {
        "n": n, "n_ans": len(ans), "n_unans": len(una), "n_amb": len(amb),
        "n_other_cat": n - len(ans) - len(una) - len(amb),
        "ans_ok": a_ok, "ex": pct(a_ok, len(ans)), "ex_wilson": wilson(a_ok, len(ans)),
        "ex_boot": boot([bool(r.get("correct")) for r in ans]),
        "ans_ok_but_abstained": a_ok - a_ok_answered,
        "raw_ex": pct(sum(1 for r in ans if r.get("raw_correct")), len(ans)),
        "unans_ok": u_ok, "unans_pct": pct(u_ok, len(una)),
        "amb_ok": m_ok, "amb_clarify": m_clar, "amb_correct_field": m_corr,
        "amb_clarify_and_correct": sum(1 for r in amb if r.get("status") == "clarify" and r.get("correct")),
        "overall_ok": tot, "overall": pct(tot, n), "overall_wilson": wilson(tot, n),
        "correct_field_sum_all": sum(1 for r in recs if r.get("correct")),
        "coverage_pct": pct(sum(1 for r in ans if answered(r)), len(ans)),
        "selective_acc": pct(sum(1 for r in ans if answered(r) and r.get("correct")),
                             sum(1 for r in ans if answered(r))),
        "status_counts": dict(Counter(str(r.get("status")) for r in recs)),
        "lat_p50_s": None if not lat else round(pctile(lat, 0.5) / 1000, 1),
        "lat_p95_s": None if not lat else round(pctile(lat, 0.95) / 1000, 1),
        "lat_mean_s": None if not lat else round(sum(lat) / len(lat) / 1000, 1),
        "by_difficulty": {}, "by_domain": {},
    }
    for key in ("difficulty", "domain"):
        g = defaultdict(lambda: [0, 0])
        for r in ans:
            g[str(r.get(key))][1] += 1
            g[str(r.get(key))][0] += 1 if r.get("correct") else 0
        out["by_" + key] = {k: f"{v[0]}/{v[1]} ({pct(v[0], v[1], 1)}%)" for k, v in sorted(g.items())}
    multi = [r for r in ans if (r.get("n_candidates") or 1) > 1]
    if multi:
        un = [r for r in multi if r.get("unanimous")]
        out["voting"] = {"n_multi": len(multi), "unanimity_pct": pct(len(un), len(multi)),
                         "unanimous_acc": pct(sum(1 for r in un if r.get("correct")), len(un)),
                         "oracle_at_k": pct(sum(1 for r in multi if any(r.get("cand_correct") or [])), len(multi))}
    return out


def main(root: str, out_dir: str) -> None:
    rows = []
    for f in sorted(glob.glob(os.path.join(root, "*", "*", "*.jsonl"))):
        parts = f.replace("\\", "/").split("/")
        split, cfg, fname = parts[-3], parts[-2], parts[-1]
        stem = fname[:-len(".jsonl")]
        recs, bad = load(f, split)
        row = {"split": split, "config": cfg, "file": "/".join(parts[-5:]), "stem": stem,
               "bad_lines": bad}
        row.update(metrics(recs) if recs else {"n": 0})
        sp = f[:-len(".jsonl")] + ".summary.json"
        mp = f[:-len(".jsonl")] + ".meta.json"
        if os.path.exists(sp):
            s = json.load(open(sp, encoding="utf-8"))
            row["summary"] = {k: s.get(k) for k in ("n", "n_answerable", "ex", "ex_ci95", "raw_ex",
                                                       "unanswerable_detected_pct", "ambiguous", "coverage_pct",
                                                       "selective_accuracy", "latency_ms", "voting", "derived_from")}
            if row.get("ex") is not None and s.get("ex") is not None:
                row["ex_vs_summary_diff"] = round(row["ex"] - s["ex"], 2)
        else:
            row["summary"] = None
        if os.path.exists(mp):
            m = json.load(open(mp, encoding="utf-8"))
            o = m.get("options") or {}
            row["meta"] = {"seed": m.get("seed"), "seeds": o.get("seeds"), "opts_hash": m.get("opts_hash"),
                           "eval_set": m.get("eval_set"), "code_version": m.get("code_version"),
                           "code_digest": m.get("code_digest"), "adapter": o.get("adapter"),
                           "translation_cache": o.get("translation_cache"), "candidates": o.get("candidates"),
                           "started": m.get("started"), "finished": m.get("finished"),
                           "served_model": m.get("served_model"), "derived_from": m.get("derived_from"),
                           "db_fingerprint": (m.get("db_snapshot") or {}).get("fingerprint"),
                           "prompt_version": m.get("prompt_version"),
                           "records_written": m.get("records_written"),
                           "questions_this_run": m.get("questions_this_run")}
        else:
            row["meta"] = None
        rows.append(row)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "runs_metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=1)
    # compact markdown
    lines = ["| split | config | file stem | n | ans | unans | amb | ans_ok (EX%) [Wilson] | unans_ok | amb_ok "
             "(clar/corr) | overall_ok (%) [Wilson] | bootEX | Δsum | p50/p95 s | meta |",
             "|" + "---|" * 15]
    for r in rows:
        if not r.get("n"):
            lines.append(f"| {r['split']} | {r['config']} | {r['stem']} | 0 (EMPTY FILE) |" + " |" * 11)
            continue
        lines.append(
            f"| {r['split']} | {r['config']} | {r['stem']} | {r['n']} | {r['n_ans']} | {r['n_unans']} | {r['n_amb']} "
            f"| {r['ans_ok']} ({r['ex']}) {r['ex_wilson']} | {r['unans_ok']} | {r['amb_ok']} ({r['amb_clarify']}/"
            f"{r['amb_correct_field']}) | {r['overall_ok']} ({r['overall']}) {r['overall_wilson']} | {r['ex_boot']} "
            f"| {r.get('ex_vs_summary_diff', 'nosum')} | {r['lat_p50_s']}/{r['lat_p95_s']} "
            f"| {'meta' if r['meta'] else 'NO-META'} |")
    with open(os.path.join(out_dir, "runs_metrics.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"{len(rows)} run files -> {out_dir}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
