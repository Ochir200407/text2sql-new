"""Triage кэшийг хадгалсан run-д хэрэглэвэл нийт EX хэрхэн өөрчлөгдөхийг загваргүйгээр тооцно (2026-11-17).

    python scripts/dev/triage_sim.py --triage build/triage/qwen3.5-9b.jsonl --root results/runs \
        --run M1s7e_v3f --splits fresh test fresh2 [--ta 0.6 --tu 0.6]

Дүрэм (status == answered үед л): p[ambiguous] ≥ ta → clarify (хоёрдмол бол зөв, бусад нь буруу);
p[unanswerable] ≥ tu → refuse (боломжгүй бол зөв, бусад нь буруу). Босгыг өгөөгүй бол сүлжээгээр (0.4…1.0) хайж
хөгжүүлэлтийн split-ийн (--tune, анхдагч fresh test) нийлбэрээр сонгоод бусад split-д тайлагнана.
Зөвхөн тоо хэвлэнэ (асуултын текстгүй) — битүүмжилсэн/ашиглагдсан сангуудад аюулгүй.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_run(root: Path, split: str, run: str) -> list[dict]:
    rows = []
    for f in sorted((root / split / run).glob("*__mn__*.jsonl")):
        rows += [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    return rows


def load_triage(path: Path) -> dict[str, dict]:
    out = {}
    for x in path.read_text(encoding="utf-8").splitlines():
        if x.strip():
            d = json.loads(x)
            out[f"{d['id']}:{d['variant']}"] = d
    return out


def apply(rows, tri, ta, tu):
    """→ (шинэ зөв, base зөв, +, −, хамрагдаагүй)."""
    base = new = plus = minus = missing = 0
    for r in rows:
        ok = bool(r.get("correct"))
        base += ok
        res = ok
        t = tri.get(f"{r.get('question_id') or r.get('id')}:{r.get('variant', 'mn')}")
        if t is None:
            missing += 1
        elif r.get("status") == "answered":
            p = t["p"]
            if p.get("unanswerable", 0) >= tu and p.get("unanswerable", 0) >= p.get("ambiguous", 0):
                res = r["category"] == "unanswerable"
            elif p.get("ambiguous", 0) >= ta:
                res = r["category"] == "ambiguous"
        new += res
        plus += res and not ok
        minus += ok and not res
    return new, base, plus, minus, missing


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--triage", required=True)
    ap.add_argument("--root", default="results/runs")
    ap.add_argument("--run", default="M1s7e_v3f")
    ap.add_argument("--splits", nargs="+", default=["fresh", "test", "fresh2"])
    ap.add_argument("--tune", nargs="+", default=["fresh", "test"])
    ap.add_argument("--ta", type=float)
    ap.add_argument("--tu", type=float)
    a = ap.parse_args()
    tri = load_triage(Path(a.triage))
    data = {s: load_run(Path(a.root), s, a.run) for s in a.splits}
    grid = [x / 10 for x in range(4, 11)] + [1.01]
    if a.ta is None or a.tu is None:
        best = None
        for ta in grid:
            for tu in grid:
                gain = sum(apply(data[s], tri, ta, tu)[0] - apply(data[s], tri, ta, tu)[1] for s in a.tune if s in data)
                if best is None or gain > best[0]:
                    best = (gain, ta, tu)
        print(f"tune {a.tune}: шилдэг ta={best[1]} tu={best[2]} (нийлбэр {best[0]:+d}; 1.01 = унтраасан)")
        ta, tu = best[1], best[2]
    else:
        ta, tu = a.ta, a.tu
    for s, rows in data.items():
        new, base, plus, minus, miss = apply(rows, tri, ta, tu)
        n = len(rows)
        print(f"{s:7} {a.run}: {base}/{n} ({100*base/n:.1f}%) → {new}/{n} ({100*new/n:.1f}%)  +{plus} −{minus}"
              f"{'  кэшгүй ' + str(miss) if miss else ''}{'  [tune]' if s in a.tune else ''}")


if __name__ == "__main__":
    main()
