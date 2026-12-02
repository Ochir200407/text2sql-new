"""Re-runnable number-ledger check (Phase 3–4, docs/review/PLAN.md Task 1).

usage:
  python -I -X utf8 docs/review/tools/ledger_check.py [--task TNN] [--claims PATH] [--root DIR]
                                                       [--no-snapshot] [--write-snapshot] [--selftest]

1) Claims: every entry of claims.json is a text fix in the report — {"id", "task", "file", "old", "new", "ledger"}.
   "new": "" means the text was deliberately deleted (fixed once old is gone).
   Status: open (old still there, new absent or unknown) · fixed (old gone, new there) · conflict (both, or neither,
   or file missing) · pending (new unknown and old already gone) · restyled (claim marked "restyled": reworded by
   the style pass, old gone and every number of "new" still in the file). With --task, exit 1 unless all of that
   task's claims are fixed or restyled. Without --task, exit 1 only on conflicts in claims whose "new" is known.
2) Snapshot: recompute.py over results/runs; core counts must equal runs_snapshot.json ("results unchanged").
Stdlib only; reads only score fields of run outputs (via recompute.py).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SNAPSHOT_FIELDS = ("split", "config", "stem", "n", "ans_ok", "unans_ok", "amb_ok", "overall_ok")


ID_ARGS = re.compile(r"\\(?:label|ref|eqref|autoref|pageref|cref|Cref|cite[a-z]*|includegraphics|input|include|url|href)"
                     r"\*?(?:\[[^\]]*\])*\{[^}]*\}")
NUM = re.compile(r"\d+(?:[.,]\d+)*")


def numbers(text: str) -> list[str]:
    """Digit runs of the text, with comments and cross-reference/citation arguments (\\ref{sec:ch7}) left out."""
    text = re.sub(r"(?<!\\)%.*", "", text)
    return NUM.findall(ID_ARGS.sub(" ", text))


def claim_status(claim: dict, root: Path) -> str:
    path = Path(root) / claim["file"]
    if not path.is_file():
        return "conflict"
    text = path.read_text(encoding="utf-8")
    old, new = claim["old"], claim.get("new")
    old_hits = text.count(old)
    if new == "":  # text intentionally deleted
        return "open" if old_hits > 0 else "fixed"
    if new:
        new_hits = text.count(new)
        old_hits -= new_hits * new.count(old)  # old text that only appears inside the new text does not count
        if old_hits > 0 and new_hits == 0:
            return "open"
        if old_hits <= 0 and new_hits > 0:
            return "fixed"
        if claim.get("restyled") and old_hits <= 0 and new_hits == 0:
            # reworded by the style pass: the wrong text stays gone and every number of the fix is still in the file
            return "restyled" if set(numbers(new)) <= set(numbers(text)) else "conflict"
        return "conflict"
    return "open" if old_hits > 0 else "pending"


def retired_in_text(retired: list[str], text: str) -> list[tuple[int, str]]:
    """(line number, retired string) for every occurrence, case-insensitively, also when a line break splits it."""
    low = text.casefold()
    out = []
    for s in retired:
        pat = r"\s+".join(re.escape(w) for w in s.casefold().split())
        out += [(low.count("\n", 0, m.start()) + 1, s) for m in re.finditer(pat, low)]
    return sorted(out)


def retired_hits(retired: list[str], tex_root: Path) -> list[tuple[str, int, str]]:
    """(file relative to tex_root, line number, retired string) for every retired string in *.tex."""
    out = []
    for path in sorted(Path(tex_root).rglob("*.tex")):
        rel = path.relative_to(tex_root).as_posix()
        out += [(rel, no, s) for no, s in retired_in_text(retired, path.read_text(encoding="utf-8"))]
    return out


def snapshot_rows(rows: list[dict]) -> list[dict]:
    return [{k: r.get(k) for k in SNAPSHOT_FIELDS} for r in rows]


def snapshot_equal(current: list[dict], stored: list[dict]) -> bool:
    key = lambda r: (r["split"], r["config"], r["stem"])  # noqa: E731
    return sorted(current, key=key) == sorted(stored, key=key)


def _recompute_rows(runs_dir: Path) -> list[dict]:
    sys.path.insert(0, str(HERE))
    import recompute  # noqa: PLC0415  (same folder)

    with tempfile.TemporaryDirectory() as d:
        recompute.main(str(runs_dir), d)
        return json.loads((Path(d) / "runs_metrics.json").read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--claims", default=str(HERE / "claims.json"))
    ap.add_argument("--root", default=str(REPO))
    ap.add_argument("--task")
    ap.add_argument("--retired", default=str(HERE / "retired.json"))
    ap.add_argument("--runs", default=str(REPO / "results" / "runs"))
    ap.add_argument("--snapshot", default=str(HERE / "runs_snapshot.json"))
    ap.add_argument("--no-snapshot", action="store_true")
    ap.add_argument("--write-snapshot", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)

    if a.selftest:
        import unittest  # noqa: PLC0415

        suite = unittest.defaultTestLoader.discover(str(HERE), pattern="test_ledger_check.py")
        return 0 if unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful() else 1

    rc = 0
    claims = json.loads(Path(a.claims).read_text(encoding="utf-8"))
    counts: dict[str, int] = {}
    for c in claims:
        st = claim_status(c, Path(a.root))
        counts[st] = counts.get(st, 0) + 1
        if a.task is None or c["task"] == a.task:
            print(f"{c['id']:7s} {st:8s} {c['task']} {c['file']}")
        if a.task and c["task"] == a.task and st not in ("fixed", "restyled"):
            rc = 1
        if a.task is None and st == "conflict" and c.get("new"):
            rc = 1
    print("claims:", " · ".join(f"{k} {v}" for k, v in sorted(counts.items())))

    retired = json.loads(Path(a.retired).read_text(encoding="utf-8")) if Path(a.retired).is_file() else []
    hits = retired_hits(retired, Path(a.root) / "report_diplom")
    for f, no, s in hits:
        print(f"retired  report_diplom/{f}:{no}  «{s}»")
    print(f"retired wording: {len(hits)} hit(s) for {len(retired)} string(s)")
    rc = rc or (1 if hits else 0)

    if not a.no_snapshot:
        rows = snapshot_rows(_recompute_rows(Path(a.runs)))
        snap = Path(a.snapshot)
        if a.write_snapshot:
            snap.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"runs snapshot: written ({len(rows)} files)")
        else:
            same = snapshot_equal(rows, json.loads(snap.read_text(encoding="utf-8")))
            print("runs snapshot:", "unchanged" if same else "CHANGED")
            rc = rc or (0 if same else 1)
    return rc


if __name__ == "__main__":
    sys.exit(main())
