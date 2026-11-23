"""Fresh 400-ийн gold-ыг DB дээр нарийвчлан шалгах (2026-11-03) — check-gold-оос гадна:

  * gold / alt / хоёрдмол тайлбар бүрийн үр дүнгийн хураангуй (багана, мөрийн тоо, эхний мөрүүд) — хүний/агентын
    семантик хяналтад (асуулт ↔ SQL ↔ үр дүн);
  * үр дүнгийн hash-ийн давхцал: fresh ↔ dev/test/жишээний сан (утгаараа ижил хариулт = далд давхардал байж болзошгүй),
    fresh ↔ fresh;
  * эвристик: хувь (pct/share/rate/ratio нэртэй багана) [0, 100]-аас гадуур, бүхэлдээ NULL багана, давхардсан мөр,
    сөрөг тоо/дүн, ганц мөр + ганц утга 0, хоёрдмол тайлбаруудын үр дүн ижил.

    python scripts/dev/fresh_audit.py [--out build/fresh_audit.json]     (PostgreSQL + t2s DB шаардлагатай — Modal дотор)
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from mn_text2sql.config import load_config  # noqa: E402
from mn_text2sql.db.conn import bot_dsn  # noqa: E402
from mn_text2sql.db.executor import Executor  # noqa: E402
from mn_text2sql.eval.compare import result_hash  # noqa: E402
from mn_text2sql.eval.goldcheck import make_guard  # noqa: E402

PCT_HINT = ("pct", "percent", "share", "rate", "ratio", "huvi", "хувь")
POOLS = ["evalset/dev.jsonl", "evalset/test.jsonl", "knowledge/examples.jsonl", "knowledge/examples_plus_all.jsonl"]


def _j(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    return v if isinstance(v, (int, float, str, bool)) or v is None else str(v)


def _read(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def _heur(cols: list[str], rows: list[tuple]) -> list[str]:
    out = []
    if not rows:
        return out
    for i, c in enumerate(cols):
        vals = [r[i] for r in rows]
        if all(v is None for v in vals):
            out.append(f"багана '{c}' бүхэлдээ NULL")
        nums = [float(v) for v in vals if isinstance(v, (int, float, Decimal)) and not isinstance(v, bool)]
        if nums and any(h in c.lower() for h in PCT_HINT):
            if max(nums) > 100.0001 or min(nums) < -0.0001:
                out.append(f"'{c}' хувь мэт боловч [0,100]-аас гадуур ({min(nums):.4g}..{max(nums):.4g})")
            elif max(nums) <= 1.0 and len(nums) > 1 and ("pct" in c.lower() or "percent" in c.lower()):
                out.append(f"'{c}' pct нэртэй боловч бүх утга ≤ 1 (бутархай байж болзошгүй)")
        if nums and min(nums) < 0 and not any(k in c.lower() for k in ("change", "diff", "delta", "net", "growth", "pnl")):
            out.append(f"'{c}' сөрөг утгатай ({min(nums):.4g})")
    if len(rows) != len(set(map(tuple, rows))):
        out.append(f"давхардсан мөр {len(rows) - len(set(map(tuple, rows)))}")
    if len(rows) == 1 and len(cols) == 1 and rows[0][0] in (0, Decimal(0), 0.0):
        out.append("ганц утга = 0")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/fresh_audit.json")
    ap.add_argument("--preview", type=int, default=8)
    ap.add_argument("--items", help="шалгах сан (анхдагч: config-ийн fresh_file; жишээ нь evalset/fresh2.jsonl)")
    ap.add_argument("--quiet", action="store_true", help="тэмдэглэгдсэн мөрийн дэлгэрэнгүйг хэвлэхгүй (битүүмжилсэн сан)")
    ap.add_argument("--extra-pool", action="append", default=[],
                    help="нэмэлт лавлах сан (жишээ нь fresh3-т evalset/fresh.jsonl, evalset/fresh2.jsonl); давтаж болно")
    ap.add_argument("--flags", action="store_true",
                    help="--quiet-тэй хамт: тэмдэглэгээг (SQL/үр дүнгийн түвшин, асуултын текстгүй) хэвлэнэ")
    a = ap.parse_args()
    cfg = load_config()
    guard = make_guard(cfg)
    ex = Executor(bot_dsn(cfg), statement_timeout_ms=cfg["db"]["statement_timeout_ms"], max_rows=200000,
                  max_cost=float(cfg["db"]["max_explain_cost"]))

    def run(sql: str):
        g = guard.check(sql)
        if not g.ok:
            return None, f"guard: {g.error}"
        r = ex.run(g.sql)
        return (r, None) if r.ok else (None, f"exec: {r.error}")

    # 1) лавлах сангуудын gold-ийн үр дүнгийн hash (дараалал үл хамаарах)
    pool_hash: dict[str, list[str]] = defaultdict(list)
    for rel in POOLS + [x for x in a.extra_pool if x != a.items]:
        p = ROOT / rel
        if not p.exists():
            continue
        for d in _read(p):
            if d.get("category") == "answerable" and d.get("gold_sql"):
                r, err = run(d["gold_sql"])
                if r is not None and r.rowcount:
                    pool_hash[result_hash(r.columns, r.rows, False)].append(f"{rel.split('/')[-1]}:{d['id']}")
        print(f"[pool] {rel}: hash {sum(len(v) for v in pool_hash.values())}", flush=True)

    # 2) fresh
    items = _read(ROOT / (a.items or cfg["eval"]["fresh_file"]))
    report, fresh_hash = [], defaultdict(list)
    for d in items:
        rec = {"id": d["id"], "category": d["category"], "difficulty": d.get("difficulty"), "domain": d.get("domain"),
               "question_mn": d["question_mn"], "question_en": d.get("question_en"), "notes": d.get("notes"),
               "order_matters": d.get("order_matters"), "results": {}, "flags": []}
        sqls = []
        if d["category"] == "answerable":
            sqls = [("gold", d["gold_sql"])] + [(f"alt{i}", s) for i, s in enumerate(d.get("alt_sql") or [])]
        elif d["category"] == "ambiguous":
            sqls = [(f"interp{i}", x.get("sql")) for i, x in enumerate(d.get("interpretations") or [])]
            rec["interpretations"] = [x.get("reading_mn") or x.get("description") or x.get("label")
                                      for x in d.get("interpretations") or []]
        else:
            rec["unanswerable_reason"] = d.get("unanswerable_reason")
        hashes = {}
        for label, sql in sqls:
            if not sql:
                rec["flags"].append(f"{label}: SQL хоосон")
                continue
            r, err = run(sql)
            if err:
                rec["flags"].append(f"{label}: {err}")
                continue
            h = result_hash(r.columns, r.rows, False)
            hashes[label] = h
            rec["results"][label] = {"sql": sql, "columns": list(r.columns), "rowcount": r.rowcount,
                                     "rows": [[_j(v) for v in row] for row in r.rows[:a.preview]]}
            rec["flags"] += [f"{label}: {x}" for x in _heur(list(r.columns), r.rows)]
            if label in ("gold", "interp0") and r.rowcount:
                fresh_hash[h].append(d["id"])
                if h in pool_hash:
                    rec["flags"].append(f"{label}: үр дүн ижил — {', '.join(pool_hash[h][:5])}")
        if d["category"] == "ambiguous" and len(set(hashes.values())) < len(hashes):
            rec["flags"].append("хоёрдмол: зарим тайлбар ижил үр дүнтэй")
        if d["category"] == "answerable" and "gold" in hashes:
            for k, h in hashes.items():
                if k != "gold" and h != hashes["gold"]:
                    rec["flags"].append(f"{k}: gold-оос өөр үр дүн (hash; дараалал үл хамаарах)")
        report.append(rec)
    for h, ids in fresh_hash.items():
        if len(ids) > 1:
            for rec in report:
                if rec["id"] in ids:
                    rec["flags"].append(f"fresh дотор үр дүн ижил: {', '.join(i for i in ids if i != rec['id'])}")
    ex.close()
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    flagged = [r for r in report if r["flags"]]
    print(f"fresh {len(report)}; тэмдэглэгдсэн {len(flagged)}", flush=True)
    for r in flagged:
        if a.quiet and not a.flags:
            print(f"  {r['id']}: {len(r['flags'])} тэмдэглэгээ", flush=True)
        elif a.quiet:   # тэмдэглэгээ нь SQL/үр дүнгийн түвшинд — асуултын текст агуулахгүй
            print(f"  {r['id']} [{r['category']}/{r.get('difficulty')}]: " + " | ".join(r["flags"]), flush=True)
        else:
            print(f"  {r['id']}: " + " | ".join(r["flags"]), flush=True)
    print(f"→ {out}")


if __name__ == "__main__":
    main()
