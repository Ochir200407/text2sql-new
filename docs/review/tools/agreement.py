#!/usr/bin/env python3
"""Хүний шалгалт (docs/review/08-human-check.*): хоёр үнэлгээчийн тохирол ба 60 асуултын сонголт.

Хийдэг зүйл:
  1. Хоёр үнэлгээчийн экспорт (08-human-check.html-ийн JSON эсвэл CSV) -> талбар бүрийн тохирлын хувь, Cohen-ий κ,
     эрэмбэт талбарт шугаман жинтэй κ, Gwet-ийн AC1, κ-ийн bootstrap 95% CI; сохор ангилал/хүндрэлийг сангийн
     (gold) шошготой харьцуулна; санал зөрсөн асуулт, хосын жагсаалт; тайлангийн ноорогт орох {{...}} утгууд.
  2. --selection: evalset/dev.jsonl + evalset/test.jsonl-ээс 60 асуултыг давхаргажуулж (seed 20261126) дахин сонгож,
     хуваарилалтын хүснэгтийг хэвлэнэ; --check-page-ээр HTML хуудсанд суулгасан жагсаалттай тулгана.
  3. --selftest: скрипт дотор үүсгэсэн синтетик өгөгдлөөр бүх тооцоог шалгана (гараар бодсон утгатай тулгана).

Зөвхөн стандарт сан. dev.jsonl, test.jsonl-ээс өөр eval файл (fresh*) хэзээ ч уншихгүй.

Ажиллуулах (репогийн үндсэн хавтаснаас):
  python -I -X utf8 docs/review/tools/agreement.py --selftest
  python -I -X utf8 docs/review/tools/agreement.py --selection --check-page docs/review/08-human-check.html
  python -I -X utf8 docs/review/tools/agreement.py r1.json r2.json [--json out.json] [--placeholders] [--boot 2000]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import random
import re
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SEED = 20261126
SCHEMA = "t2s-human-check/1"
CATS = ("answerable", "unanswerable", "ambiguous")
DIFFS = ("easy", "medium", "hard")
EVAL_FILES = ("dev.jsonl", "test.jsonl")          # зөвхөн эдгээр; fresh* битүүмжлэлтэй

# (нэр, эрэмбэлсэн утгууд, төрөл, тооцоонд оруулахгүй утга, хамаарах gold ангилал)
Q_FIELDS = [
    ("clarity", ("0", "1", "2"), "ordinal", (), None),
    ("naturalness", ("0", "1", "2"), "ordinal", (), None),
    ("category_blind", CATS, "nominal", (), None),
    ("difficulty_blind", DIFFS, "ordinal", (), "answerable"),
    ("label_ok", ("yes", "unsure", "no"), "nominal", (), None),
    ("gold_ok", ("wrong", "minor", "correct"), "ordinal", ("cannot",), "answerable"),
    ("interp_ok", ("no", "partly", "yes"), "ordinal", ("cannot",), "ambiguous"),
    ("reason_ok", ("yes", "no"), "nominal", ("cannot",), "unanswerable"),
]
MT_FIELDS = [
    ("adequacy", ("1", "2", "3"), "ordinal", (), None),
    ("fluency", ("1", "2", "3"), "ordinal", (), None),
    ("terms", ("yes", "no", "na"), "nominal", (), None),
]
FIELD_MN = {
    "clarity": "Асуулт ойлгомжтой", "naturalness": "Байгалийн хэллэг", "category_blind": "Ангилал (сохор)",
    "difficulty_blind": "Хүндрэл (сохор)", "label_ok": "Ангиллын шошго зөв", "gold_ok": "Gold SQL зөв",
    "interp_ok": "Хоёрдмол тайлбар зөв", "reason_ok": "Татгалзах шалтгаан зөв",
    "adequacy": "MT: утга дамжуулалт", "fluency": "MT: хэлний чанар", "terms": "MT: нэр томьёо/утга хадгалалт",
}


# ----------------------------------------------------------------------------- тохирлын хэмжүүр
def _table(a, b, cats):
    idx = {c: i for i, c in enumerate(cats)}
    m = [[0] * len(cats) for _ in cats]
    for x, y in zip(a, b):
        m[idx[x]][idx[y]] += 1
    return m


def agreement(a, b):
    return sum(x == y for x, y in zip(a, b)) / len(a) if a else None


def kappa(a, b, cats, weights=None):
    """Cohen-ий κ. weights=None -> жингүй; 'linear' -> шугаман жин (эрэмбэт). pe = 1 бол тодорхойгүй (None)."""
    n = len(a)
    if n == 0:
        return None
    k = len(cats)
    m = _table(a, b, cats)
    if weights == "linear" and k > 1:
        w = [[1 - abs(i - j) / (k - 1) for j in range(k)] for i in range(k)]
    else:
        w = [[1.0 if i == j else 0.0 for j in range(k)] for i in range(k)]
    ra = [sum(m[i]) / n for i in range(k)]
    rb = [sum(m[i][j] for i in range(k)) / n for j in range(k)]
    po = sum(w[i][j] * m[i][j] for i in range(k) for j in range(k)) / n
    pe = sum(w[i][j] * ra[i] * rb[j] for i in range(k) for j in range(k))
    if abs(1 - pe) < 1e-12:
        return None
    return (po - pe) / (1 - pe)


def gwet_ac1(a, b, cats):
    """Gwet-ийн AC1 (тархалт хэт тэгш бус үед κ-ийн «парадокс»-ыг тайлбарлахад)."""
    n, q = len(a), len(cats)
    if n == 0 or q < 2:
        return None
    po = agreement(a, b)
    cnt = Counter(a) + Counter(b)
    pi = [cnt[c] / (2 * n) for c in cats]
    pe = sum(p * (1 - p) for p in pi) / (q - 1)
    if abs(1 - pe) < 1e-12:
        return None
    return (po - pe) / (1 - pe)


def boot_ci(a, b, fn, reps, seed=SEED):
    """Асуултыг буцаан сонгох percentile bootstrap 95% CI. Тодорхойгүй утга 10%-иас олон бол None."""
    n = len(a)
    if reps <= 0 or n < 2:
        return None
    rng = random.Random(seed)
    vals, none = [], 0
    for _ in range(reps):
        ix = [int(rng.random() * n) for _ in range(n)]
        v = fn([a[i] for i in ix], [b[i] for i in ix])
        if v is None:
            none += 1
        else:
            vals.append(v)
    if none > 0.1 * reps or not vals:
        return None
    vals.sort()
    lo = vals[int(0.025 * (len(vals) - 1))]
    hi = vals[int(math.ceil(0.975 * (len(vals) - 1)))]
    return (lo, hi)


# ----------------------------------------------------------------------------- экспорт унших
def _s(v):
    if v is None:
        return None
    if isinstance(v, bool):
        return "true" if v else "false"
    v = str(v).strip()
    return v or None


def load_export(path):
    """08-human-check.html-ийн JSON эсвэл CSV экспортыг {rater, page, questions{id: rec}, mt{id: rec}} болгоно."""
    raw = Path(path).read_text(encoding="utf-8-sig")
    out = {"path": str(path), "rater": {}, "page": {}, "questions": {}, "mt": {}}
    if raw.lstrip().startswith("{"):
        d = json.loads(raw)
        if d.get("schema") != SCHEMA:
            raise ValueError(f"{path}: schema '{d.get('schema')}' ({SCHEMA} хүлээгдэж байсан)")
        out["rater"] = {k: _s(v) for k, v in (d.get("rater") or {}).items()}
        out["page"] = d.get("page") or {}
        for r in d.get("questions") or []:
            out["questions"][str(r["id"])] = {k: _s(v) for k, v in r.items()}
        for r in d.get("mt") or []:
            out["mt"][str(r["id"])] = {k: _s(v) for k, v in r.items()}
        return out
    rows = list(csv.DictReader(io.StringIO(raw)))
    if not rows or "section" not in rows[0]:
        raise ValueError(f"{path}: CSV-д 'section' багана алга")
    for r in rows:
        rec = {k: _s(v) for k, v in r.items()}
        sec = rec.get("section")
        if not out["rater"]:
            out["rater"] = {"name": rec.get("rater_name"), "role": rec.get("rater_role"), "note": rec.get("rater_note")}
            out["page"] = {"version": rec.get("page_version"), "mt_source": rec.get("mt_source"),
                           "mt_hash": rec.get("mt_hash"), "exported_at": rec.get("exported_at")}
        if sec == "question":
            out["questions"][rec["id"]] = rec
        elif sec == "mt":
            out["mt"][rec["id"]] = rec
    return out


def load_gold(evalset_dir):
    """dev + test-ийн id -> бичлэг. Зөвхөн EVAL_FILES."""
    gold = {}
    for name in EVAL_FILES:
        p = Path(evalset_dir) / name
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                gold[r["id"]] = r
    return gold


# ----------------------------------------------------------------------------- шинжилгээ
def _pairs(ra, rb, ids, field, scale, excl):
    a, b, used = [], [], []
    for i in ids:
        x, y = ra.get(i, {}).get(field), rb.get(i, {}).get(field)
        if x in scale and y in scale and x not in excl and y not in excl:
            a.append(x), b.append(y), used.append(i)
    return a, b, used


def _field_stats(a, b, used, scale, kind, reps):
    st = {"n": len(a), "agree": agreement(a, b), "kappa": kappa(a, b, scale),
          "kappa_w": kappa(a, b, scale, "linear") if kind == "ordinal" else None, "ac1": gwet_ac1(a, b, scale),
          "dist_a": dict(Counter(a)), "dist_b": dict(Counter(b)),
          "disagree_ids": [i for i, x, y in zip(used, a, b) if x != y]}
    st["kappa_ci"] = boot_ci(a, b, lambda x, y: kappa(x, y, scale), reps)
    if kind == "ordinal":
        st["kappa_w_ci"] = boot_ci(a, b, lambda x, y: kappa(x, y, scale, "linear"), reps)
    return st


def analyze(exp_a, exp_b, gold=None, reps=2000):
    warn = []
    if (exp_a["rater"].get("name") or "") == (exp_b["rater"].get("name") or "") and exp_a["rater"].get("name"):
        warn.append("Хоёр файлын үнэлгээчийн нэр ижил байна — өөр хүний файл мөн эсэхийг шалгана уу.")
    ha, hb = exp_a["page"].get("mt_hash"), exp_b["page"].get("mt_hash")
    if ha and hb and ha != hb:
        warn.append(f"Орчуулгын хосын багц ялгаатай (mt_hash {ha} ≠ {hb}); зөвхөн давхцсан id-аар тооцно.")
    qa, qb = exp_a["questions"], exp_b["questions"]
    q_ids = sorted(set(qa) & set(qb))
    if set(qa) ^ set(qb):
        warn.append(f"Асуултын жагсаалт зөрсөн: зөвхөн нэг файлд {len(set(qa) ^ set(qb))} id.")
    gcat, gdiff = {}, {}
    for i in q_ids:
        rec = gold.get(i) if gold else None
        if gold is not None and rec is None:
            warn.append(f"{i}: evalset (dev/test)-д алга.")
        for src in (qa[i], qb[i]):
            if rec and src.get("gold_category") and src["gold_category"] != rec["category"]:
                warn.append(f"{i}: экспортын gold_category={src['gold_category']} ≠ evalset {rec['category']} (evalset-ийг авна).")
        gcat[i] = rec["category"] if rec else (qa[i].get("gold_category") or qb[i].get("gold_category"))
        gdiff[i] = rec["difficulty"] if rec else (qa[i].get("gold_difficulty") or qb[i].get("gold_difficulty"))
    res = {"raters": [exp_a["rater"], exp_b["rater"]], "files": [exp_a["path"], exp_b["path"]], "warnings": warn,
           "questions": {}, "mt": {}, "vs_gold": {}, "rater_rates": {}, "flags": {}}
    for f, scale, kind, excl, applies in Q_FIELDS:
        ids = [i for i in q_ids if applies is None or gcat.get(i) == applies]
        a, b, used = _pairs(qa, qb, ids, f, scale, excl)
        res["questions"][f] = _field_stats(a, b, used, scale, kind, reps)
        res["questions"][f]["n_cannot"] = sum(1 for i in ids for r in (qa, qb) if r[i].get(f) in excl)
    ma, mb = exp_a["mt"], exp_b["mt"]
    mt_ids = sorted(set(ma) & set(mb))
    for f, scale, kind, excl, _ in MT_FIELDS:
        a, b, used = _pairs(ma, mb, mt_ids, f, scale, excl)
        res["mt"][f] = _field_stats(a, b, used, scale, kind, reps)
    # сохор шошго ба сангийн (gold) шошго
    for tag, exp in (("r1", qa), ("r2", qb)):
        ids = [i for i in q_ids if exp[i].get("blind_changed") != "true"]
        a = [exp[i]["category_blind"] for i in ids if exp[i].get("category_blind") in CATS]
        g = [gcat[i] for i in ids if exp[i].get("category_blind") in CATS]
        cm = _table(a, g, CATS) if a else None
        res["vs_gold"][f"category_{tag}"] = {"n": len(a), "agree": agreement(a, g), "kappa": kappa(a, g, CATS),
                                             "ac1": gwet_ac1(a, g, CATS),
                                             "kappa_ci": boot_ci(a, g, lambda x, y: kappa(x, y, CATS), reps),
                                             "confusion_rater_rows_gold_cols": cm,
                                             "n_blind_changed": sum(1 for i in q_ids if exp[i].get("blind_changed") == "true")}
        ids_d = [i for i in ids if gcat.get(i) == "answerable" and exp[i].get("difficulty_blind") in DIFFS]
        a = [exp[i]["difficulty_blind"] for i in ids_d]
        g = [gdiff[i] for i in ids_d]
        res["vs_gold"][f"difficulty_{tag}"] = {"n": len(a), "agree": agreement(a, g), "kappa": kappa(a, g, DIFFS),
                                               "kappa_w": kappa(a, g, DIFFS, "linear")}
        rates = {}
        ans = [exp[i].get("gold_ok") for i in q_ids if gcat.get(i) == "answerable"]
        ok = [x for x in ans if x in ("correct", "minor", "wrong")]
        rates["gold_correct"] = (sum(x == "correct" for x in ok), len(ok))
        rates["gold_wrong"] = (sum(x == "wrong" for x in ok), len(ok))
        lab = [exp[i].get("label_ok") for i in q_ids if exp[i].get("label_ok") in ("yes", "unsure", "no")]
        rates["label_yes"] = (sum(x == "yes" for x in lab), len(lab))
        for f in ("clarity", "naturalness"):
            v = [exp[i].get(f) for i in q_ids if exp[i].get(f) in ("0", "1", "2")]
            rates[f + "_yes"] = (sum(x == "2" for x in v), len(v))
        mexp = ma if tag == "r1" else mb
        for f, top in (("adequacy", "3"), ("fluency", "3")):
            v = [mexp[i].get(f) for i in mt_ids if mexp[i].get(f) in ("1", "2", "3")]
            rates[f"mt_{f}_top"] = (sum(x == top for x in v), len(v))
        v = [mexp[i].get("terms") for i in mt_ids if mexp[i].get("terms") in ("yes", "no")]
        rates["mt_terms_yes"] = (sum(x == "yes" for x in v), len(v))
        res["rater_rates"][tag] = rates
    both_ans = [i for i in q_ids if gcat.get(i) == "answerable"]
    res["flags"]["gold_wrong_any"] = [i for i in both_ans if "wrong" in (qa[i].get("gold_ok"), qb[i].get("gold_ok"))]
    res["flags"]["gold_minor_any"] = [i for i in both_ans if "minor" in (qa[i].get("gold_ok"), qb[i].get("gold_ok"))]
    res["flags"]["gold_both_correct"] = [i for i in both_ans
                                         if qa[i].get("gold_ok") == "correct" and qb[i].get("gold_ok") == "correct"]
    res["flags"]["label_no_any"] = [i for i in q_ids if "no" in (qa[i].get("label_ok"), qb[i].get("label_ok"))]
    res["flags"]["mt_bad_any"] = [i for i in mt_ids if "1" in (ma[i].get("adequacy"), mb[i].get("adequacy"))
                                  or "no" in (ma[i].get("terms"), mb[i].get("terms"))]
    res["n_questions_both"], res["n_answerable_both"], res["n_mt_both"] = len(q_ids), len(both_ans), len(mt_ids)
    return res


# ----------------------------------------------------------------------------- хэвлэх
def _f(x, nd=2):
    return "—" if x is None else f"{x:.{nd}f}"


def _pct(x):
    return "—" if x is None else f"{100 * x:.1f}"


def _ci(ci):
    return "—" if not ci else f"[{ci[0]:.2f}; {ci[1]:.2f}]"


def _rate(t):
    k, n = t
    return "—" if not n else f"{100 * k / n:.1f}"


def placeholders(res):
    """Тайлангийн ноорог (08-human-check.md §6) дахь {{нэр}} -> утга."""
    q, m, vg, rr = res["questions"], res["mt"], res["vs_gold"], res["rater_rates"]
    p = {
        "n_q_both": str(res["n_questions_both"]), "n_ans_both": str(res["n_answerable_both"]),
        "n_mt_both": str(res["n_mt_both"]),
        "agree_pct": _pct(q["category_blind"]["agree"]), "κ_category": _f(q["category_blind"]["kappa"]),
        "κ_category_ci": _ci(q["category_blind"]["kappa_ci"]),
        "κ_gold_r1": _f(vg["category_r1"]["kappa"]), "κ_gold_r2": _f(vg["category_r2"]["kappa"]),
        "agree_gold_r1": _pct(vg["category_r1"]["agree"]), "agree_gold_r2": _pct(vg["category_r2"]["agree"]),
        "κw_diff_gold_r1": _f(vg["difficulty_r1"]["kappa_w"]), "κw_diff_gold_r2": _f(vg["difficulty_r2"]["kappa_w"]),
        "gold_ok_pct_r1": _rate(rr["r1"]["gold_correct"]), "gold_ok_pct_r2": _rate(rr["r2"]["gold_correct"]),
        "gold_wrong_pct_r1": _rate(rr["r1"]["gold_wrong"]), "gold_wrong_pct_r2": _rate(rr["r2"]["gold_wrong"]),
        "gold_both_ok_n": str(len(res["flags"]["gold_both_correct"])),
        "gold_wrong_ids": ", ".join(res["flags"]["gold_wrong_any"]) or "байхгүй",
        "agree_pct_gold_sql": _pct(q["gold_ok"]["agree"]), "κ_gold_sql": _f(q["gold_ok"]["kappa"]),
        "label_ok_pct_r1": _rate(rr["r1"]["label_yes"]), "label_ok_pct_r2": _rate(rr["r2"]["label_yes"]),
        "label_no_ids": ", ".join(res["flags"]["label_no_any"]) or "байхгүй",
        "clarity_ok_pct_r1": _rate(rr["r1"]["clarity_yes"]), "clarity_ok_pct_r2": _rate(rr["r2"]["clarity_yes"]),
        "natural_ok_pct_r1": _rate(rr["r1"]["naturalness_yes"]), "natural_ok_pct_r2": _rate(rr["r2"]["naturalness_yes"]),
        "κw_clarity": _f(q["clarity"]["kappa_w"]), "κw_natural": _f(q["naturalness"]["kappa_w"]),
        "mt_adequacy_full_pct_r1": _rate(rr["r1"]["mt_adequacy_top"]),
        "mt_adequacy_full_pct_r2": _rate(rr["r2"]["mt_adequacy_top"]),
        "mt_fluency_good_pct_r1": _rate(rr["r1"]["mt_fluency_top"]),
        "mt_fluency_good_pct_r2": _rate(rr["r2"]["mt_fluency_top"]),
        "mt_terms_ok_pct_r1": _rate(rr["r1"]["mt_terms_yes"]), "mt_terms_ok_pct_r2": _rate(rr["r2"]["mt_terms_yes"]),
        "agree_pct_mt_adequacy": _pct(m["adequacy"]["agree"]), "κw_mt_adequacy": _f(m["adequacy"]["kappa_w"]),
        "κw_mt_fluency": _f(m["fluency"]["kappa_w"]), "κ_mt_terms": _f(m["terms"]["kappa"]),
        "ac1_mt_adequacy": _f(m["adequacy"]["ac1"]), "ac1_gold_sql": _f(q["gold_ok"]["ac1"]),
        "mt_bad_n": str(len(res["flags"]["mt_bad_any"])),
    }
    return p


def print_report(res, show_placeholders=False):
    w = sys.stdout.write
    ra, rb = res["raters"]
    w(f"# Хүний шалгалтын тохирол\n\nҮнэлгээч 1: {ra.get('name') or '?'} ({ra.get('role') or '?'}) — {res['files'][0]}\n")
    w(f"Үнэлгээч 2: {rb.get('name') or '?'} ({rb.get('role') or '?'}) — {res['files'][1]}\n")
    w(f"Хоёулаа үнэлсэн: асуулт {res['n_questions_both']} (хариулах боломжтой {res['n_answerable_both']}), "
      f"орчуулгын хос {res['n_mt_both']}\n")
    for x in res["warnings"]:
        w(f"АНХААР: {x}\n")
    w("\n## Үнэлгээч хоорондын тохирол\n\n| Талбар | n | Тохирол % | κ | κ 95% CI | κ_w (шугаман) | AC1 | Үнэлэх боломжгүй |\n"
      "|---|---:|---:|---:|---|---:|---:|---:|\n")
    for sec, fields in (("questions", Q_FIELDS), ("mt", MT_FIELDS)):
        for f, *_ in fields:
            s = res[sec][f]
            w(f"| {FIELD_MN[f]} (`{f}`) | {s['n']} | {_pct(s['agree'])} | {_f(s['kappa'])} | {_ci(s['kappa_ci'])} | "
              f"{_f(s['kappa_w'])} | {_f(s['ac1'])} | {s.get('n_cannot', 0)} |\n")
    w("\n## Сохор шошго ба сангийн (gold) шошго\n\n| Үнэлгээч | Харьцуулалт | n | Тохирол % | κ | κ 95% CI | κ_w | AC1 |\n"
      "|---|---|---:|---:|---:|---|---:|---:|\n")
    for tag in ("r1", "r2"):
        c, d = res["vs_gold"][f"category_{tag}"], res["vs_gold"][f"difficulty_{tag}"]
        w(f"| {tag} | ангилал (бүх асуулт) | {c['n']} | {_pct(c['agree'])} | {_f(c['kappa'])} | {_ci(c['kappa_ci'])} | — | "
          f"{_f(c['ac1'])} |\n")
        w(f"| {tag} | хүндрэл (хариулах боломжтой) | {d['n']} | {_pct(d['agree'])} | {_f(d['kappa'])} | — | "
          f"{_f(d['kappa_w'])} | — |\n")
    for tag in ("r1", "r2"):
        c = res["vs_gold"][f"category_{tag}"]
        if c["confusion_rater_rows_gold_cols"]:
            w(f"\nАнгиллын хүснэгт ({tag}; мөр = үнэлгээч, багана = gold; {', '.join(CATS)}; "
              f"сохор хариугаа өөрчилсөн {c['n_blind_changed']} асуулт хасагдсан):\n")
            for cat, row in zip(CATS, c["confusion_rater_rows_gold_cols"]):
                w(f"  {cat:<13} {row}\n")
    w("\n## Үнэлгээч бүрийн хувь\n\n| Хэмжүүр | r1 | r2 |\n|---|---:|---:|\n")
    for key, mn in (("gold_correct", "Gold SQL «зөв» %"), ("gold_wrong", "Gold SQL «буруу» %"),
                    ("label_yes", "Шошго «зөв» %"), ("clarity_yes", "Ойлгомжтой «тийм» %"),
                    ("naturalness_yes", "Байгалийн «тийм» %"), ("mt_adequacy_top", "MT утга «бүрэн» %"),
                    ("mt_fluency_top", "MT хэл «сайн» %"), ("mt_terms_yes", "MT нэр томьёо «тийм» %")):
        a, b = res["rater_rates"]["r1"][key], res["rater_rates"]["r2"][key]
        w(f"| {mn} | {_rate(a)} ({a[0]}/{a[1]}) | {_rate(b)} ({b[0]}/{b[1]}) |\n")
    w("\n## Хэлэлцэх (adjudication) жагсаалт\n\n")
    for key, mn in (("gold_wrong_any", "Gold SQL-ийг ядаж нэг нь «буруу» гэсэн"),
                    ("gold_minor_any", "Gold SQL-ийг ядаж нэг нь «жижиг засвартай» гэсэн"),
                    ("label_no_any", "Шошгыг ядаж нэг нь «буруу» гэсэн"),
                    ("mt_bad_any", "MT: утга «буруу» эсвэл нэр томьёо «үгүй» (ядаж нэг)")):
        ids = res["flags"][key]
        w(f"- {mn}: {len(ids)} — {', '.join(ids) if ids else '—'}\n")
    for sec, fields in (("questions", Q_FIELDS), ("mt", MT_FIELDS)):
        for f, *_ in fields:
            ids = res[sec][f]["disagree_ids"]
            if ids:
                w(f"- Санал зөрсөн `{f}`: {len(ids)} — {', '.join(ids)}\n")
    if show_placeholders:
        w("\n## Ноорогт орох утга ({{нэр}} -> утга)\n\n")
        for k, v in placeholders(res).items():
            w(f"{{{{{k}}}}} = {v}\n")


# ----------------------------------------------------------------------------- 60 асуултын сонголт
def _rank(*parts):
    return hashlib.sha256(":".join(str(p) for p in parts).encode("utf-8")).hexdigest()


def alloc(total, weights, minimum, tag):
    """Пропорциональ хуваарилалт, доод хязгаартай (Hamilton / хамгийн их үлдэгдэл). quota < min бол min-д
    тогтоож, үлдсэнийг дахин хуваана; тэнцсэн үлдэгдлийг sha256(seed:alloc:tag:key)-ээр шийднэ."""
    keys = [k for k in weights if weights[k] > 0]
    mins = {k: (minimum[k] if isinstance(minimum, dict) else minimum) for k in keys}
    fixed, free = {}, list(keys)
    while True:
        rest = total - sum(fixed.values())
        wsum = sum(weights[k] for k in free)
        quota = {k: rest * weights[k] / wsum for k in free}
        low = [k for k in free if quota[k] < mins[k]]
        if not low:
            break
        for k in low:
            fixed[k] = mins[k]
            free.remove(k)
    out = dict(fixed)
    for k in free:
        out[k] = int(math.floor(quota[k]))
    left = total - sum(out.values())
    order = sorted(free, key=lambda k: (-(quota[k] - math.floor(quota[k])), _rank(SEED, "alloc", tag, k)))
    for k in order[:left]:
        out[k] += 1
    assert sum(out.values()) == total, (tag, out)
    return out


def select_sample(evalset_dir, seed=SEED, max_attempts=200000):
    """Буцаах: (сонгосон бичлэгүүдийн жагсаалт, хуваарилалтын мэдээлэл). Детерминист (зөвхөн sha256)."""
    gold = load_gold(evalset_dir)
    rows = sorted(gold.values(), key=lambda r: r["id"])
    by_cat = {c: [r for r in rows if r["category"] == c] for c in CATS}
    domains = sorted({r["domain"] for r in rows})
    n_cat = alloc(60, {c: len(by_cat[c]) for c in CATS}, len(domains), "category")
    info = {"seed": seed, "n_category": n_cat, "cells": {}, "split": {}, "attempts": {}, "secondary": {}}
    used_fam, picked = set(), []
    for cat in CATS:                     # дараалал: answerable -> unanswerable -> ambiguous (family давхардахгүй)
        pool, n = by_cat[cat], n_cat[cat]
        sp = Counter(r["split"] for r in pool)
        split_t = alloc(n, dict(sp), 0, f"split:{cat}")
        diffs = [d for d in DIFFS if any(r["difficulty"] == d for r in pool)]
        if cat == "answerable":
            # хүндрэл: пропорциональ, домэйн бүрт нэгээс доошгүй байхаар min = домэйны тоо
            n_diff = alloc(n, {d: sum(r["difficulty"] == d for r in pool) for d in diffs}, len(domains), "diff:A")
            cells = {}
            for d in diffs:
                w = {dom: sum(r["difficulty"] == d and r["domain"] == dom for r in pool) for dom in domains}
                for dom, k in alloc(n_diff[d], w, 1, f"cell:A:{d}").items():
                    cells[(dom, d)] = k
            reason_t, diff_t = None, None
        else:
            cells = {(dom, None): 1 for dom in domains}          # домэйн бүрт яг 1
            diff_t = alloc(n, {d: sum(r["difficulty"] == d for r in pool) for d in diffs}, 0, f"diff:{cat}")
            reason_t = None
            if cat == "unanswerable":
                rc = Counter(r["unanswerable_reason"] for r in pool)
                reason_t = alloc(n, dict(rc), 1, "reason")
        info["cells"][cat] = {f"{dom}|{d or '*'}": k for (dom, d), k in sorted(cells.items())}
        info["split"][cat] = split_t
        if diff_t:
            info["secondary"][f"difficulty:{cat}"] = diff_t
        if reason_t:
            info["secondary"]["reason:unanswerable"] = reason_t
        for t in range(max_attempts):
            got = []
            for (dom, d), k in sorted(cells.items(), key=lambda x: (x[0][0], x[0][1] or "")):
                cand = [r for r in pool if r["domain"] == dom and (d is None or r["difficulty"] == d)]
                cand.sort(key=lambda r: _rank(seed, cat, t, r["id"]))
                got += cand[:k]
            fams = [r["family"] for r in got]
            if len(set(fams)) != len(fams) or used_fam & set(fams):
                continue
            if Counter(r["split"] for r in got) != Counter(split_t):
                continue
            if diff_t and Counter(r["difficulty"] for r in got) != Counter(diff_t):
                continue
            if reason_t and Counter(r["unanswerable_reason"] for r in got) != Counter(reason_t):
                continue
            info["attempts"][cat] = t
            break
        else:
            raise RuntimeError(f"{cat}: {max_attempts} оролдлогоор нөхцөл хангагдсангүй")
        used_fam |= set(fams)
        picked += got
    order = sorted(picked, key=lambda r: _rank(seed, "order", r["id"]))     # хуудсан дээрх дараалал (ангиллыг холино)
    sel = [{"order": i + 1, "id": r["id"], "split": r["split"], "category": r["category"], "domain": r["domain"],
            "difficulty": r["difficulty"], "family": r["family"], "unanswerable_reason": r.get("unanswerable_reason")}
           for i, r in enumerate(order)]
    info["population"] = {c: len(by_cat[c]) for c in CATS}
    return sel, info


def page_ids(html_path):
    html = Path(html_path).read_text(encoding="utf-8")
    m = re.search(r'<script type="application/json" id="hc-questions">(.*?)</script>', html, re.S)
    if not m:
        raise ValueError("хуудсанд hc-questions өгөгдөл олдсонгүй")
    return [q["id"] for q in json.loads(m.group(1).replace("<\\/", "</"))]


def print_selection(sel, info):
    w = sys.stdout.write
    w(f"# 60 асуултын сонголт (seed {info['seed']})\n\nАнгилал (эх олонлог -> түүвэр): "
      + ", ".join(f"{c} {info['population'][c]} -> {info['n_category'][c]}" for c in CATS) + "\n")
    w("Оролдлого (нөхцөл хангасан анхных): " + ", ".join(f"{c} t={info['attempts'][c]}" for c in CATS) + "\n")
    w("dev/test: " + ", ".join(f"{c} {info['split'][c]}" for c in CATS) + "\n")
    for k, v in info["secondary"].items():
        w(f"{k}: {v}\n")
    w("\n| № | id | хуваалт | ангилал | домэйн | хүндрэл | шалтгаан |\n|---:|---|---|---|---|---|---|\n")
    for s in sel:
        w(f"| {s['order']} | {s['id']} | {s['split']} | {s['category']} | {s['domain']} | {s['difficulty']} | "
          f"{s['unanswerable_reason'] or ''} |\n")


# ----------------------------------------------------------------------------- selftest
def _synthetic_export(name, role, q_items, mt_items, seed, flip_q, flip_mt):
    """Синтетик үнэлгээч: gold-ыг дагаад, flip_* id-уудад зориуд өөр утга өгнө."""
    rng = random.Random(seed)
    qs = []
    for it in q_items:
        cat, dif = it["gold_category"], it["gold_difficulty"]
        r = {"id": it["id"], "split": "dev", "domain": "loans", "gold_category": cat, "gold_difficulty": dif,
             "clarity": "2", "naturalness": rng.choice(["2", "2", "1"]), "category_blind": cat,
             "difficulty_blind": dif if cat == "answerable" else None, "revealed": True, "blind_changed": False,
             "label_ok": "yes", "gold_ok": "correct" if cat == "answerable" else None,
             "interp_ok": "yes" if cat == "ambiguous" else None, "reason_ok": "yes" if cat == "unanswerable" else None,
             "comment": "синтетик, \"хашилт\", таслал, мөр\nшилжилт"}
        if it["id"] in flip_q:
            r["category_blind"] = "ambiguous" if cat != "ambiguous" else "answerable"
            r["label_ok"] = "no"
            if cat == "answerable":
                r["gold_ok"] = "wrong"
        qs.append(r)
    mts = []
    for it in mt_items:
        r = {"id": it["id"], "domain": "loans", "register": "R1", "adequacy": "3", "fluency": "3", "terms": "yes",
             "comment": ""}
        if it["id"] in flip_mt:
            r["adequacy"], r["terms"] = "1", "no"
        mts.append(r)
    return {"schema": SCHEMA, "exported_at": "2026-11-26T00:00:00Z",
            "page": {"version": "selftest", "seed": SEED, "mt_source": "selftest", "mt_hash": "deadbeef"},
            "rater": {"name": name, "role": role, "note": ""}, "questions": qs, "mt": mts}


def _to_csv(exp):
    cols = ["section", "id", "order", "split", "domain", "register", "gold_category", "gold_difficulty", "clarity",
            "naturalness", "category_blind", "difficulty_blind", "revealed", "blind_changed", "label_ok", "gold_ok",
            "interp_ok", "reason_ok", "adequacy", "fluency", "terms", "comment", "updated_at", "rater_name",
            "rater_role", "rater_note", "exported_at", "page_version", "mt_source", "mt_hash"]
    buf = io.StringIO()
    wr = csv.DictWriter(buf, fieldnames=cols, lineterminator="\r\n")
    wr.writeheader()
    meta = {"rater_name": exp["rater"]["name"], "rater_role": exp["rater"]["role"], "rater_note": "",
            "exported_at": exp["exported_at"], "page_version": exp["page"]["version"],
            "mt_source": exp["page"]["mt_source"], "mt_hash": exp["page"]["mt_hash"]}
    for r in exp["questions"]:
        wr.writerow({**{k: ("" if v is None else ("true" if v is True else "false" if v is False else v))
                        for k, v in r.items()}, "section": "question", **meta})
    for r in exp["mt"]:
        wr.writerow({**r, "section": "mt", **meta})
    return "﻿" + buf.getvalue()


def selftest():
    ok = True

    def check(name, got, want, tol=1e-4):
        nonlocal ok
        good = (got is None and want is None) or (got is not None and want is not None and abs(got - want) <= tol)
        print(f"  [{'OK ' if good else 'FAIL'}] {name}: {got} (хүлээгдэх {want})")
        ok &= good

    print("1. Гараар бодсон жишээ")
    a = ["y"] * 20 + ["y"] * 5 + ["n"] * 10 + ["n"] * 15          # 2x2: yy20 yn5 ny10 nn15
    b = ["y"] * 20 + ["n"] * 5 + ["y"] * 10 + ["n"] * 15
    check("2x2 po", agreement(a, b), 0.70)
    check("2x2 κ (po .70, pe .50)", kappa(a, b, ("y", "n")), 0.40)
    check("2x2 AC1 (pe_g .495)", gwet_ac1(a, b, ("y", "n")), 0.205 / 0.505)
    a3, b3 = ["1", "1", "1", "2", "2", "3"], ["1", "2", "3", "2", "3", "3"]
    check("3x3 κ (po .5, pe 10/36)", kappa(a3, b3, ("1", "2", "3")), (0.5 - 10 / 36) / (1 - 10 / 36))
    check("3x3 шугаман κ_w (po_w 4/6, pe_w .5)", kappa(a3, b3, ("1", "2", "3"), "linear"), 1 / 3)
    check("бүрэн тохирол κ", kappa(["a", "b", "c"], ["a", "b", "c"], ("a", "b", "c")), 1.0)
    check("бүрэн эсрэг κ", kappa(["y", "n", "y", "n"], ["n", "y", "n", "y"], ("y", "n")), -1.0)
    check("нэг ангилал: κ тодорхойгүй", kappa(["y"] * 5, ["y"] * 5, ("y", "n")), None)
    check("нэг ангилал: AC1", gwet_ac1(["y"] * 5, ["y"] * 5, ("y", "n")), 1.0)
    check("хоосон", kappa([], [], ("y", "n")), None)
    ci1 = boot_ci(a, b, lambda x, y: kappa(x, y, ("y", "n")), 500)
    ci2 = boot_ci(a, b, lambda x, y: kappa(x, y, ("y", "n")), 500)
    good = ci1 == ci2 and ci1[0] < 0.40 < ci1[1]
    print(f"  [{'OK ' if good else 'FAIL'}] bootstrap CI детерминист, κ-г агуулна: {ci1}")
    ok &= good

    print("2. Синтетик экспорт (JSON ба CSV) -> бүтэн урсгал")
    q_items = ([{"id": f"S{i:03d}", "gold_category": "answerable", "gold_difficulty": DIFFS[i % 3]} for i in range(44)]
               + [{"id": f"U{i:03d}", "gold_category": "unanswerable", "gold_difficulty": "easy"} for i in range(8)]
               + [{"id": f"M{i:03d}", "gold_category": "ambiguous", "gold_difficulty": "medium"} for i in range(8)])
    mt_items = [{"id": f"MT-{i:03d}"} for i in range(150)]
    flip_b_q = {"S001", "S002", "S003", "U001", "M001"}             # r2 зөвхөн эдгээрт өөр
    flip_b_mt = {f"MT-{i:03d}" for i in range(0, 150, 10)}          # 15 хос
    ea = _synthetic_export("Синтетик А", "owner", q_items, mt_items, 1, set(), set())
    eb = _synthetic_export("Синтетик Б", "expert", q_items, mt_items, 2, flip_b_q, flip_b_mt)
    with tempfile.TemporaryDirectory() as td:
        pa, pb = Path(td, "a.json"), Path(td, "b.json")
        pa.write_text(json.dumps(ea, ensure_ascii=False), encoding="utf-8")
        pb.write_text(json.dumps(eb, ensure_ascii=False), encoding="utf-8")
        ca, cb = Path(td, "a.csv"), Path(td, "b.csv")
        ca.write_text(_to_csv(ea), encoding="utf-8")
        cb.write_text(_to_csv(eb), encoding="utf-8")
        rj = analyze(load_export(pa), load_export(pb), None, reps=200)
        rc = analyze(load_export(ca), load_export(cb), None, reps=200)
        csv_comment = load_export(ca)["questions"]["S000"]["comment"]
    cat = rj["questions"]["category_blind"]
    check("ангилал: тохирол = 55/60", cat["agree"], 55 / 60)
    check("ангилал: зөрсөн 5", float(len(cat["disagree_ids"])), 5.0)
    check("r1 vs gold ангилал = 1.0", rj["vs_gold"]["category_r1"]["agree"], 1.0)
    check("r2 vs gold ангилал = 55/60", rj["vs_gold"]["category_r2"]["agree"], 55 / 60)
    check("r1 vs gold κ = 1", rj["vs_gold"]["category_r1"]["kappa"], 1.0)
    check("gold SQL: зөвхөн хариулах боломжтой (n = 44)", float(rj["questions"]["gold_ok"]["n"]), 44.0)
    check("gold SQL r2 «буруу» = 3", float(rj["rater_rates"]["r2"]["gold_wrong"][0]), 3.0)
    check("MT утга: тохирол = 135/150", rj["mt"]["adequacy"]["agree"], 135 / 150)
    check("MT утга: r1 нэг утгатай -> κ = 0", rj["mt"]["adequacy"]["kappa"], 0.0)
    check("тайлбар (мөр шилжилт, хашилт) CSV-ээр алдагдаагүй",
          1.0 if csv_comment == ea["questions"][0]["comment"] else 0.0, 1.0)
    rj_cmp, rc_cmp = dict(rj, files=None), dict(rc, files=None)
    same = json.dumps(rj_cmp, sort_keys=True, default=str) == json.dumps(rc_cmp, sort_keys=True, default=str)
    print(f"  [{'OK ' if same else 'FAIL'}] JSON ба CSV экспортоос ижил үр дүн")
    ok &= same
    ph = placeholders(rj)
    good = all("{" not in v for v in ph.values()) and ph["agree_pct"] == "91.7"
    print(f"  [{'OK ' if good else 'FAIL'}] placeholders: agree_pct = {ph['agree_pct']}, κ_category = {ph['κ_category']}")
    ok &= good

    print("3. Сонголт (evalset/dev.jsonl + test.jsonl, зөвхөн унших)")
    ev = ROOT / "evalset"
    if (ev / "dev.jsonl").exists() and (ev / "test.jsonl").exists():
        s1, info = select_sample(ev)
        s2, _ = select_sample(ev)
        good = [x["id"] for x in s1] == [x["id"] for x in s2]
        print(f"  [{'OK ' if good else 'FAIL'}] давтагдана (2 удаа ижил)")
        ok &= good
        c = Counter(x["category"] for x in s1)
        sp = Counter(x["split"] for x in s1)
        good = (len(s1) == 60 and c == Counter(answerable=44, unanswerable=8, ambiguous=8)
                and sp == Counter(dev=36, test=24) and len({x["family"] for x in s1}) == 60)
        print(f"  [{'OK ' if good else 'FAIL'}] 60 = 44/8/8, dev/test 36/24, family давхардалгүй: {dict(c)}, {dict(sp)}")
        ok &= good
        cells = Counter((x["domain"], x["difficulty"]) for x in s1 if x["category"] == "answerable")
        doms = {x["domain"] for x in s1}
        good = all(cells[(d, f)] >= 1 for d in doms for f in DIFFS) and all(
            sum(1 for x in s1 if x["category"] == cat and x["domain"] == d) == 1
            for cat in ("unanswerable", "ambiguous") for d in doms)
        print(f"  [{'OK ' if good else 'FAIL'}] хариулах: домэйн × хүндрэл бүрт ≥ 1; боломжгүй/хоёрдмол: домэйн бүрт 1")
        ok &= good
    else:
        print("  (алгасав: evalset олдсонгүй)")
    print("SELFTEST:", "АМЖИЛТТАЙ" if ok else "АЛДАА")
    return 0 if ok else 1


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description="Хүний шалгалтын тохирол (Cohen κ) ба 60 асуултын сонголт")
    ap.add_argument("files", nargs="*", help="хоёр үнэлгээчийн экспорт (JSON эсвэл CSV)")
    ap.add_argument("--evalset-dir", default=str(ROOT / "evalset"), help="dev.jsonl, test.jsonl-ийн хавтас")
    ap.add_argument("--no-gold", action="store_true", help="evalset уншихгүй, экспортын gold талбарыг ашиглана")
    ap.add_argument("--json", help="үр дүнг JSON файлд бичих")
    ap.add_argument("--placeholders", action="store_true", help="ноорогт орох {{...}} утгуудыг хэвлэх")
    ap.add_argument("--boot", type=int, default=2000, help="κ-ийн bootstrap давталт (0 = CI-гүй)")
    ap.add_argument("--selection", action="store_true", help="60 асуултыг seed-ээр дахин сонгож хэвлэх")
    ap.add_argument("--check-page", help="--selection-тэй: HTML хуудсанд суулгасан id-тай тулгах")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.selection:
        sel, info = select_sample(args.evalset_dir)
        print_selection(sel, info)
        if args.json:
            Path(args.json).write_text(json.dumps({"selection": sel, "info": info}, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
        if args.check_page:
            got = page_ids(args.check_page)
            want = [s["id"] for s in sel]
            same = got == want
            print(f"\nХуудастай тулгалт: {'ТААРСАН' if same else 'ЗӨРСӨН'} ({len(got)} id хуудсанд)")
            if not same:
                print("  зөвхөн хуудсанд:", sorted(set(got) - set(want)), " зөвхөн сонголтод:", sorted(set(want) - set(got)))
                return 1
        return 0
    if len(args.files) != 2:
        ap.error("хоёр экспорт файл өгнө үү (эсвэл --selection / --selftest)")
    gold = None if args.no_gold else load_gold(args.evalset_dir)
    res = analyze(load_export(args.files[0]), load_export(args.files[1]), gold, reps=args.boot)
    print_report(res, args.placeholders)
    if args.json:
        res["placeholders"] = placeholders(res)
        Path(args.json).write_text(json.dumps(res, ensure_ascii=False, indent=1, default=list), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
