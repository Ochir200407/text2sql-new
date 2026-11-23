"""d6: сургалтын gold-ын эцсийн SELECT-ээс асуултад байхгүй туслах баганыг (rnk, avg_total, prev_total, cur_total) хасна.
Гаралт нь exec_validate-ийн оролт (шалгалт PG дээр). Ашиглалт: python -X utf8 scripts/dev/fix_train_golds.py IN.jsonl OUT.jsonl"""
import json
import re
import sys

import sqlglot
from sqlglot import exp

HELPERS = {"rnk", "avg_total", "prev_total", "cur_total"}
ASKED = re.compile(r"\b(rank|ranking|ranked|average|mean|previous|prior|current|change|both|side by side|alongside|along with|"
                   r"together with|as well as|each period|totals?)\b", re.I)


def fix(sql: str) -> str | None:
    tree = sqlglot.parse_one(sql, read="postgres")
    if not isinstance(tree, exp.Select):
        return None
    drop = [e for e in tree.expressions if e.alias_or_name.lower() in HELPERS]
    if not drop or len(drop) == len(tree.expressions):
        return None
    defs = {e.alias_or_name.lower(): e for e in drop}
    order = tree.args.get("order")
    if order:   # ORDER BY-ийн alias хасагдах тул илэрхийллээр солино
        for c in list(order.find_all(exp.Column)):
            if not c.table and c.name.lower() in defs:
                e = defs[c.name.lower()]
                c.replace((e.this if isinstance(e, exp.Alias) else e).copy())
    for e in drop:
        e.pop()
    return tree.sql(dialect="postgres")


def main() -> int:
    n = fixed = asked = 0
    with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as out:
        for line in open(sys.argv[1], encoding="utf-8"):
            d = json.loads(line)
            if not any(re.search(rf"\b{h}\b", d["gold_sql"]) for h in HELPERS):
                continue
            n += 1
            if ASKED.search(d.get("question_en") or ""):
                asked += 1
                continue
            try:
                new = fix(d["gold_sql"])
            except Exception:  # noqa: BLE001
                new = None
            if not new:
                continue
            fixed += 1
            out.write(json.dumps({"id": f"T6F{fixed:04d}", "family": f"T6F-{fixed:04d}", "domain": "fix", "category": "answerable",
                                  "difficulty": d.get("difficulty") or "medium", "question_mn": d["question_mn"],
                                  "question_latin": d.get("question_latin"), "question_en": d["question_en"],
                                  "question_mixed": None, "gold_sql": new, "alt_sql": [], "order_matters": bool(d.get("order_matters")),
                                  "tags": ["fix"], "pattern": "fixed", "fixed_from": d["id"]}, ensure_ascii=False) + "\n")
    print(f"helper_in_sql={n} question_asks={asked} fixed={fixed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
