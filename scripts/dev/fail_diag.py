"""Sampling-д 0 зөвтэй асуултын шалтгааны оношлогоо (2026-11-06).

Буруу гаргалт sampling-д хадгалагддаггүй тул давхаргалсан дээж дээр дахин үүсгэж, gold ба гаргалтын үр дүнг хадгалаад
зөрүүг ангилна. D2 нэгтгэсэн жин served=arctic-r1-7b болж ажиллаж байх ёстой (build/fail_diag/run.sh).

Анги: exec_error | gold_extra_cols (gold-оос багана хасвал таарна) | pred_extra_cols (гаргалтаас багана хасвал таарна) |
matched (энэ удаад таарсан) | rowcount_diff | same_rows_values_diff | same_rows_cols_diff
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "src"))

from mn_text2sql.config import load_config  # noqa: E402
from mn_text2sql.eval.compare import results_match  # noqa: E402
from mn_text2sql.training.data import load_training_cfg, read_items  # noqa: E402
from mn_text2sql.training.sampling import Sampler, extract_sql  # noqa: E402


def _j(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    return v if isinstance(v, (int, float, str, bool)) or v is None else str(v)


def _sub(cols, rows, keep):
    return [cols[i] for i in keep], [tuple(r[i] for i in keep) for r in rows]


def classify(gc, gr, pc, pr, order, maps) -> str:
    def m(a, b, c, d):
        return bool(results_match(a, b, c, d, order, value_maps=maps))

    if m(gc, gr, pc, pr):
        return "matched"
    ng, np_ = len(gc), len(pc)
    if len(gr) == len(pr) and ng > np_ >= 1 and ng <= 8:
        for keep in itertools.combinations(range(ng), np_):
            if m(*_sub(gc, gr, keep), pc, pr):
                return "gold_extra_cols"
    if len(gr) == len(pr) and np_ > ng >= 1 and np_ <= 8:
        for keep in itertools.combinations(range(np_), ng):
            if m(gc, gr, *_sub(pc, pr, keep)):
                return "pred_extra_cols"
    if len(gr) != len(pr):
        return "rowcount_diff"
    return "same_rows_values_diff" if ng == np_ else "same_rows_cols_diff"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/fail_diag/out.jsonl")
    ap.add_argument("--per-pattern", type=int, default=30)
    ap.add_argument("--bird", type=int, default=60)
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()

    cfg = load_config()
    tcfg = load_training_cfg()
    d = ROOT / "data/train"
    items = {it.id: it for f in ("own_synth_clean.jsonl", "human.jsonl") for it in read_items(d / f)}
    zero = []
    for src in ("own_synth_clean", "human"):
        for x in (d / "samples" / f"arctic-r1-7b__h4s__{src}.stats.jsonl").read_text(encoding="utf-8").splitlines():
            if x.strip() and json.loads(x)["n_correct"] == 0:
                zero.append(json.loads(x)["item_id"])
    by: dict[str, list[str]] = {}
    for i in sorted(zero):
        by.setdefault(items[i].extra.get("pattern") or "human", []).append(i)
    rng = random.Random(20261106)
    chosen = []
    for p, ids in sorted(by.items()):
        k = a.bird if p == "bird" else a.per_pattern
        chosen += rng.sample(ids, min(k, len(ids)))
    print("сонгосон", len(chosen), {p: len(v) for p, v in by.items()}, flush=True)

    sampler = Sampler(cfg, "arctic-r1-7b", "h4s")
    sc = tcfg["sampling"]
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()
    pipe = sampler.pipe
    from mn_text2sql.training.sampling import _value_maps

    def work(i):
        it = items[i]
        samples = sampler.sample(it, "mn", a.n, float(sc["temperature"]), float(sc["top_p"]))
        gg = pipe.guard.check(it.gold_sql)
        g = pipe.executor.run(gg.sql)
        maps = _value_maps(pipe, sampler._gold_pg, sampler._lock)
        preds = []
        for s in samples:
            cand = pipe.process_sql(extract_sql(s["raw_turns"][0]))
            rec = {"sql": cand.sql or cand.raw_sql, "ok": bool(cand.ok)}
            if cand.ok and cand.result is not None:
                r = cand.result
                rec.update(cols=list(r.columns), rowcount=len(r.rows), rows=[[_j(v) for v in x] for x in r.rows[:4]],
                           cls=classify(list(g.columns), g.rows, list(r.columns), r.rows, bool(it.order_matters), maps))
            else:
                rec.update(cls="exec_error", error=str(getattr(cand, "error", None) or
                                                       getattr(getattr(cand, "result", None), "error", None))[:300])
            preds.append(rec)
        row = {"id": i, "pattern": it.extra.get("pattern") or "human", "source": it.source, "difficulty": it.difficulty,
               "question_en": it.question_en, "question_mn": it.question_mn, "gold_sql": it.gold_sql,
               "gold_cols": list(g.columns), "gold_rowcount": len(g.rows), "gold_rows": [[_j(v) for v in x] for x in g.rows[:4]],
               "preds": preds}
        with lock, open(out, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")

    done = set()
    if out.exists():
        done = {json.loads(x)["id"] for x in out.read_text(encoding="utf-8").splitlines() if x.strip()}
    todo = [i for i in chosen if i not in done]
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        for f in [pool.submit(work, i) for i in todo]:
            try:
                f.result()
            except Exception as e:  # noqa: BLE001
                print("алдаа:", repr(e)[:300], flush=True)
    print("дууслаа", flush=True)


if __name__ == "__main__":
    main()
