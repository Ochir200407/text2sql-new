"""Style-pass guard (docs/review/10-style-guide.md): rewording the thesis for readability must keep its facts.

usage:
  python -I -X utf8 docs/review/tools/style_check.py [--base REV] [--quiet] [FILE ...]

Compares each FILE (default: the prose files of report_diplom) between git REV (default: the commit the style pass
started from) and the working tree.

FAIL (exit 1) when, in a file:
  - a number (digit run) appears that the base did not have, or a number of the base is gone altogether
  - the set of \\cite keys, \\label names or \\ref targets changed
  - an environment other than itemize/enumerate was added or removed
  - a calibrated term present in the base is gone (see PROTECTED), or «эцсийн» is used more often
  - wording of docs/review/tools/retired.json is back
WARN: a number or \\cite key now occurs fewer or more times (repeat removed or added: check it is the same fact).
INFO: style metrics before → after (words per sentence, long sentences, brackets, semicolons, dashes, Latin words).
Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import ledger_check as lc  # noqa: E402

BASE = "b39f921"  # review/predefense HEAD before the style pass (2026-12-02)
FILES = ["report_diplom/FrontBackMatter/Abstract.tex", "report_diplom/Chapters/Intro.tex",
         *[f"report_diplom/Chapters/{c}.tex" for c in ("Ch1_Related", "Ch2_Method", "Ch3_Data", "Ch4_Model",
                                                      "Ch5_System", "Ch6_Results", "Conclusion")],
         *[f"report_diplom/Appendices/Appendix{x}.tex" for x in "ABCD"]]
# Terms the review calibrated (claim strength, labels, glossary). Present in the base → must stay in the file.
PROTECTED = ["урьдчилан бүртгэсэн", "битүүмжилсэн", "хөгжүүлэлтийн", "өөдрөг", "батлагдсан", "батлагдаагүй",
             "сул дэмжих", "засваргүй", "бидний хайлтаар", "Holm", "домэйн хоорондын", "эргэн төлөлт",
             "ерөнхий дэвтэр", "Хиймэл оюуны хэрэгслийн ашиглалт", "Claude Code", "68\\%"]
FREE_ENVS = {"itemize", "enumerate"}
NON_PROSE_ENVS = ("table", "table*", "tabular", "tabularx", "longtable", "figure", "figure*", "sidewaysfigure",
                  "tikzpicture", "lstlisting", "verbatim", "equation", "align", "align*")


def strip_comments(t: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", t)


def keys(t: str, cmd: str) -> Counter:
    out: Counter = Counter()
    for m in re.finditer(r"\\(?:" + cmd + r")\*?(?:\[[^\]]*\])*\{([^}]*)\}", strip_comments(t)):
        out.update(k.strip() for k in m.group(1).split(",") if k.strip())
    return out


def envs(t: str) -> Counter:
    return Counter(re.findall(r"\\begin\{([^}]+)\}", strip_comments(t)))


def prose(t: str) -> str:
    """Running text only: no comments, maths, tables, figures or code; commands dropped, their text kept."""
    t = strip_comments(t)
    for e in NON_PROSE_ENVS:
        t = re.sub(r"\\begin\{" + re.escape(e) + r"\}.*?\\end\{" + re.escape(e) + r"\}", " ", t, flags=re.S)
    t = re.sub(r"\$[^$]*\$", " 0 ", t)
    t = lc.ID_ARGS.sub(" ", t)
    t = re.sub(r"\\tsql\{[^}]*\}", " code ", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", t)
    return t.replace("{", " ").replace("}", " ").replace("~", " ")


def metrics(t: str) -> dict:
    p = prose(t)
    words = re.findall(r"[А-Яа-яЁёӨөҮүA-Za-z0-9]+", p)
    n = max(len(words), 1)
    sents = [s for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", p)) if len(s.split()) > 3]
    lens = [len(s.split()) for s in sents]
    latin = [w for w in re.findall(r"\b[A-Za-z][A-Za-z-]{2,}\b", p) if not w.isupper()]
    return {"words": len(words), "w/sent": round(sum(lens) / max(len(lens), 1), 1),
            ">35w": sum(1 for x in lens if x > 35), "(/1k": round(1000 * p.count("(") / n, 1),
            ";/1k": round(1000 * p.count(";") / n, 1),
            "dash/1k": round(1000 * (p.count("---") + p.count("—")) / n, 1), "latin": len(latin)}


def compare(base: str, new: str) -> tuple[list[str], list[str]]:
    fails, warns = [], []
    bn, nn = Counter(lc.numbers(base)), Counter(lc.numbers(new))
    if added := sorted(set(nn) - set(bn)):
        fails.append(f"new numbers: {added}")
    if lost := sorted(set(bn) - set(nn)):
        fails.append(f"numbers gone: {lost}")
    if moved := sorted(k for k in set(bn) & set(nn) if bn[k] != nn[k]):
        warns.append("number counts changed: " + ", ".join(f"{k} {bn[k]}→{nn[k]}" for k in moved))
    for cmd, name in (("cite[a-z]*", "cite keys"), ("label", "labels"),
                      ("ref|eqref|autoref|pageref|cref|Cref", "refs")):
        b, w = keys(base, cmd), keys(new, cmd)
        if set(b) != set(w):
            fails.append(f"{name}: gone {sorted(set(b) - set(w))}, new {sorted(set(w) - set(b))}")
        elif b != w:
            warns.append(f"{name} counts changed: " + ", ".join(f"{k} {b[k]}→{w[k]}" for k in sorted(b) if b[k] != w[k]))
    be, we = envs(base), envs(new)
    if diff := sorted(k for k in set(be) | set(we) if k not in FREE_ENVS and be[k] != we[k]):
        fails.append("environments changed: " + ", ".join(f"{k} {be[k]}→{we[k]}" for k in diff))
    bc, nc = strip_comments(base), strip_comments(new)
    if gone := [p for p in PROTECTED if p in bc and p not in nc]:
        fails.append(f"calibrated terms gone: {gone}")
    if nc.count("эцсийн") > bc.count("эцсийн"):
        fails.append(f"«эцсийн» used more often: {bc.count('эцсийн')}→{nc.count('эцсийн')}")
    return fails, warns


def git_show(rev: str, path: str) -> str:
    r = subprocess.run(["git", "-C", str(REPO), "show", f"{rev}:{path}"], capture_output=True)
    if r.returncode:
        raise SystemExit(f"git show {rev}:{path} failed: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout.decode("utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--quiet", action="store_true", help="only FAIL/WARN lines and the verdict")
    a = ap.parse_args(argv)
    files = [Path(f).resolve().relative_to(REPO).as_posix() if Path(f).is_absolute() or Path(f).exists() else f
             for f in (a.files or FILES)]
    retired = json.loads((HERE / "retired.json").read_text(encoding="utf-8"))
    rc = 0
    for f in files:
        base, new = git_show(a.base, f), (REPO / f).read_text(encoding="utf-8")
        fails, warns = compare(base, new)
        if back := lc.retired_in_text(retired, strip_comments(new)):
            fails.append("retired wording back: " + ", ".join(f"line {n} «{s}»" for n, s in back))
        status = "FAIL" if fails else ("same" if base == new else "ok")
        print(f"== {f}: {status}")
        for x in fails:
            print("   FAIL", x)
        for x in warns:
            print("   WARN", x)
        if not a.quiet:
            mb, mn = metrics(base), metrics(new)
            print("   " + "  ".join(f"{k} {mb[k]}→{mn[k]}" for k in mb))
        rc = rc or (1 if fails else 0)
    print("style check:", "FAIL" if rc else "ok")
    return rc


if __name__ == "__main__":
    sys.exit(main())
