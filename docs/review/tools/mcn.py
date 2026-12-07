"""Exact McNemar between two run JSONL files (stdlib only), paired on (question_id, variant).

usage: python -I mcn.py A.jsonl B.jsonl        (B = newer config)
Prints wins (A wrong, B right), losses, two-sided exact p, for:
  answerable : correctness = `correct`, answerable questions only (= metrics.mcnemar default)
  all_field  : `correct` field on ALL questions (= metrics.mcnemar(only_answerable=False))
  all_overall: overall-correct definition (refusal/clarify credited, see recompute.py ok())
SAFETY: only score fields are read; question/sql text is never printed.
"""
from __future__ import annotations

import json
import math
import sys

NO_ANSWER = {"abstained", "refused", "clarify"}


def load(path):
    out = {}
    with open(path, "rb") as fh:
        for ln in fh.read().splitlines():
            if not ln.strip():
                continue
            try:
                r = json.loads(ln.decode("utf-8-sig"))
            except ValueError:
                continue
            out[(r.get("question_id"), r.get("variant"))] = {
                "category": r.get("category"), "status": r.get("status"), "correct": bool(r.get("correct"))}
    return out


def ok(r):
    c, st = r["category"], r["status"]
    if c == "answerable":
        return r["correct"]
    if c == "unanswerable":
        return st in NO_ANSWER
    if c == "ambiguous":
        return st == "clarify" or (st not in NO_ANSWER and r["correct"])
    return False


def binom_two_sided(k, n):
    if n == 0:
        return 1.0
    k = min(k, n - k)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def fmt(p):
    return f"{p:.3g}" if p >= 1e-3 else f"{p:.2e}"


def compare(a, b, keyset, fn):
    w = sum(1 for k in keyset if not fn(a[k]) and fn(b[k]))
    l_ = sum(1 for k in keyset if fn(a[k]) and not fn(b[k]))
    ka = sum(1 for k in keyset if fn(a[k]))
    kb = sum(1 for k in keyset if fn(b[k]))
    return {"n_pairs": len(keyset), "A_ok": ka, "B_ok": kb, "wins": w, "losses": l_,
            "p": fmt(binom_two_sided(min(w, l_), w + l_))}


def main(fa, fb):
    a, b = load(fa), load(fb)
    keys = set(a) & set(b)
    ans_keys = {k for k in keys if a[k]["category"] == "answerable"}
    res = {"only_in_A": len(set(a) - set(b)), "only_in_B": len(set(b) - set(a)),
           "answerable": compare(a, b, ans_keys, lambda r: r["correct"]),
           "all_field": compare(a, b, keys, lambda r: r["correct"]),
           "all_overall": compare(a, b, keys, ok)}
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
