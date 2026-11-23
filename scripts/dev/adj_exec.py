"""Тестийн буруу хариултыг дахин шүүх үзлэгт бэлтгэх (2026-11-06).

Эцсийн run-ий correct=False мөр бүрийн системийн SQL ба gold/alt/тайлбарын SQL-ийг DB дээр ажиллуулж, үр дүн ба автомат
ангиллыг хадгална. Evalset ба run-ий файлыг өөрчлөхгүй. PostgreSQL + t2s DB хэрэгтэй (Modal cpu-db).

    python build/adj/adj_exec.py   # cwd = repo root
"""
from __future__ import annotations

import itertools
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "src"))

from mn_text2sql.config import load_config  # noqa: E402
from mn_text2sql.db.conn import bot_dsn  # noqa: E402
from mn_text2sql.db.executor import Executor  # noqa: E402
from mn_text2sql.eval.compare import build_code_maps, results_match  # noqa: E402
from mn_text2sql.eval.goldcheck import make_guard  # noqa: E402

RUNS = {"fresh": ("results/runs/fresh/M1ensfxv2lk/arctic-r1-7b__mn__s0.jsonl", "evalset/fresh.jsonl"),
        "test": ("results/runs/test/M1ensfxv2lk_f6/arctic-r1-7b__mn__s0.jsonl", "evalset/test.jsonl")}


def _j(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    return v if isinstance(v, (int, float, str, bool)) or v is None else str(v)


def _sub(cols, rows, keep):
    return [cols[i] for i in keep], [tuple(r[i] for i in keep) for r in rows]


def _drop_null_rows(rows):
    return [r for r in rows if not any(v is None for v in r)]


def classify(gc, gr, pc, pr, order, maps) -> str:
    def m(a, b, c, d):
        return bool(results_match(a, b, c, d, order, value_maps=maps))

    ng, np_ = len(gc), len(pc)
    if len(gr) == len(pr) and ng > np_ >= 1 and ng <= 8:
        for keep in itertools.combinations(range(ng), np_):
            if m(*_sub(gc, gr, keep), pc, pr):
                return "gold_extra_cols"
    if len(gr) == len(pr) and np_ > ng >= 1 and np_ <= 8:
        for keep in itertools.combinations(range(np_), ng):
            if m(gc, gr, *_sub(pc, pr, keep)):
                return "pred_extra_cols"
    if ng == np_ and len(pr) > len(gr) and m(gc, gr, pc, _drop_null_rows(pr)):
        return "pred_extra_null_row"
    if ng == np_ and len(gr) > len(pr) and m(gc, _drop_null_rows(gr), pc, pr):
        return "gold_extra_null_row"
    if m(gc, gr, pc, pr):
        return "matches_now"
    if len(gr) != len(pr):
        return "rowcount_diff"
    return "same_rows_values_diff" if ng == np_ else "same_rows_cols_diff"


def main() -> None:
    cfg = load_config()
    guard = make_guard(cfg)
    ex = Executor(bot_dsn(cfg), statement_timeout_ms=cfg["db"]["statement_timeout_ms"], max_rows=5000, maxconn=10)
    maps = build_code_maps(ex)
    out_dir = ROOT / "build/adj"
    out_dir.mkdir(parents=True, exist_ok=True)

    def run(sql):
        if not sql:
            return None
        g = guard.check(sql)
        if not g.ok:
            return {"error": f"guard: {g.error}"[:300]}
        r = ex.run(g.sql)
        if not r.ok:
            return {"error": str(r.error)[:300]}
        return {"cols": list(r.columns), "rows": r.rows, "rowcount": len(r.rows)}

    def pub(r):
        if r is None or "error" in r:
            return r
        return {"cols": r["cols"], "rowcount": r["rowcount"], "rows": [[_j(v) for v in x] for x in r["rows"][:8]]}

    for split, (run_file, ev_file) in RUNS.items():
        ev = {}
        for x in (ROOT / ev_file).read_text(encoding="utf-8").splitlines():
            if x.strip():
                d = json.loads(x)
                ev[d["id"]] = d
        rows = [json.loads(x) for x in (ROOT / run_file).read_text(encoding="utf-8").splitlines() if x.strip()]
        wrong = [r for r in rows if not r["correct"]]

        def work(r):
            e = ev[r["question_id"]]
            sql = r.get("sql")
            pred = run(sql) if r.get("status") == "answered" else None
            gold = run(e.get("gold_sql"))
            alts = [run(s) for s in (e.get("alt_sql") or [])]
            interps = [{"label": i.get("label_mn"), "sql": i.get("sql"), "result": run(i.get("sql"))}
                       for i in (e.get("interpretations") or [])]
            order = bool(e.get("order_matters"))
            cls = None
            if pred and "error" not in pred and gold and "error" not in gold:
                cls = classify(gold["cols"], gold["rows"], pred["cols"], pred["rows"], order, maps)
            return {"id": r["question_id"], "split": split, "category": e["category"], "difficulty": e.get("difficulty"),
                    "domain": e.get("domain"), "status": r.get("status"), "question_mn": e.get("question_mn"),
                    "question_en": e.get("question_en"), "question_used": r.get("question_used"),
                    "notes": e.get("notes"), "clarification_mn": e.get("clarification_mn"),
                    "unanswerable_reason": e.get("unanswerable_reason"), "order_matters": order,
                    "gold_sql": e.get("gold_sql"), "gold": pub(gold), "alt_sql": e.get("alt_sql"), "alts": [pub(a) for a in alts],
                    "interpretations": [{**i, "result": pub(i["result"])} for i in interps],
                    "pred_sql": sql, "pred": pub(pred), "auto": cls, "error": r.get("error"), "soft_f1": r.get("soft_f1")}

        with ThreadPoolExecutor(max_workers=8) as pool:
            res = list(pool.map(work, wrong))
        with open(out_dir / f"{split}.jsonl", "w", encoding="utf-8") as fh:
            for x in res:
                fh.write(json.dumps(x, ensure_ascii=False, default=str) + "\n")
        from collections import Counter
        print(split, "нийт", len(rows), "буруу", len(res), Counter(str(x["auto"]) for x in res).most_common(), flush=True)
    ex.close()


if __name__ == "__main__":
    main()
