"""Сургалтын асуултын (exec_validate-ийн validated.jsonl) үр дүнгийн хураангуй ба сэжигтэй тэмдэглэгээ (2026-11-04).

    python scripts/dev/train_audit.py --items build/train_q/validated.jsonl --out build/train_q/audit.json

Тэмдэглэгээ: ганц мөр + тоон утга 0/NULL, бүх тоон утга 0, олон мөрт тогтмол багана, NULL бүлэг (GROUP BY-ийн текст
багана NULL), хувь мэт багана яг 0 эсвэл 100 (бүх мөрөнд), маш олон мөр (> 200). PostgreSQL + t2s DB хэрэгтэй (Modal).
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from mn_text2sql.config import load_config  # noqa: E402
from mn_text2sql.db.conn import bot_dsn  # noqa: E402
from mn_text2sql.db.executor import Executor  # noqa: E402
from mn_text2sql.eval.goldcheck import make_guard  # noqa: E402

PCT = ("pct", "percent", "share", "rate", "ratio")


def _j(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    return v if isinstance(v, (int, float, str, bool)) or v is None else str(v)


def flags(cols, rows) -> list[str]:
    out = []
    if not rows:
        return ["empty"]
    num = lambda x: isinstance(x, (int, float, Decimal)) and not isinstance(x, bool)  # noqa: E731
    if len(rows) == 1 and any(num(v) or v is None for v in rows[0]) and \
            all((v is None or v == 0) for v in rows[0] if num(v) or v is None):
        out.append("single_row_all_zero_or_null")
    allnums = [v for r in rows for v in r if num(v)]
    if allnums and all(v == 0 for v in allnums):
        out.append("all_numeric_zero")
    for i, c in enumerate(cols):
        vals = [r[i] for r in rows]
        if len(rows) > 1 and all(num(v) for v in vals) and len(set(vals)) == 1:
            out.append(f"constant:{c}")
        if len(rows) > 1 and any(v is None for v in vals) and not any(num(v) for v in vals if v is not None):
            out.append(f"null_group:{c}")
        if any(h in c.lower() for h in PCT) and all(num(v) for v in vals) and vals and \
                all(float(v) in (0.0, 100.0) for v in vals):
            out.append(f"pct_0_or_100:{c}")
    if len(rows) > 200:
        out.append(f"many_rows:{len(rows)}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", type=int, default=6)
    a = ap.parse_args()
    cfg = load_config()
    guard = make_guard(cfg)
    ex = Executor(bot_dsn(cfg), statement_timeout_ms=cfg["db"]["statement_timeout_ms"], max_rows=5000, maxconn=10)
    items = [json.loads(x) for x in (ROOT / a.items).read_text(encoding="utf-8").splitlines() if x.strip()]

    def work(d):
        g = guard.check(d["gold_sql"])
        rec = {"id": d["id"], "question_mn": d.get("question_mn"), "question_en": d.get("question_en"),
               "gold_sql": d["gold_sql"], "pattern": d.get("pattern"), "notes": d.get("notes")}
        if not g.ok:
            rec.update(flags=[f"guard:{g.error}"], columns=[], rows=[], rowcount=0)
            return rec
        r = ex.run(g.sql)
        if not r.ok:
            rec.update(flags=[f"exec:{r.error}"], columns=[], rows=[], rowcount=0)
            return rec
        rec.update(columns=list(r.columns), rowcount=r.rowcount, rows=[[_j(v) for v in row] for row in r.rows[:a.preview]],
                   flags=flags(list(r.columns), r.rows))
        return rec

    with ThreadPoolExecutor(max_workers=8) as pool:
        out = list(pool.map(work, items))
    ex.close()
    p = ROOT / a.out
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    from collections import Counter
    c = Counter(f.split(":")[0] for r in out for f in r["flags"])
    print(f"{a.items}: {len(out)} мөр; тэмдэглэгдсэн {sum(1 for r in out if r['flags'])}; {dict(c)}")


if __name__ == "__main__":
    main()
