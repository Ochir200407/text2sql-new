"""«Нийт зөв»-ийг зөвхөн summary.json-оос гаргах (битүүмжилсэн сангуудад JSONL нээхгүй).
overall = round(ex% * n_ans) + round(unans_detected% * n_unans) + round(ambiguous.interp_match% * n_amb)
Хэрэглээ: python -I -X utf8 overall_from_summary.py SUMMARY.json [JSONL-д тулгах (test/fresh л)]"""
import json, sys
def overall(p):
    d = json.load(open(p, encoding="utf-8"))
    a = round(d["ex"] * d["n_answerable"] / 100)
    u = round(d["unanswerable_detected_pct"] * d["n_unanswerable"] / 100)
    m = round(d["ambiguous"]["interp_match_pct"] * d["n_ambiguous"] / 100)
    return d["n"], a, d["n_answerable"], u, m, a + u + m
if __name__ == "__main__":
    n, a, na, u, m, o = overall(sys.argv[1])
    msg = f"n={n} answerable {a}/{na} unans_ok {u} amb_ok {m} overall {o}/{n} ({100*o/n:.1f}%)"
    if len(sys.argv) > 2:
        rows = [json.loads(x) for x in open(sys.argv[2], encoding="utf-8") if x.strip()]
        msg += f" | JSONL sum(correct) {sum(bool(r.get('correct')) for r in rows)}/{len(rows)}"
    print(msg)
