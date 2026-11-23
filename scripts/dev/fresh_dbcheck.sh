#!/usr/bin/env bash
# Fresh 400-ийн gold-ийн DB шалгалт (2026-11-03; Modal: t2s_modal.py --action cpu-db --cmd "bash scripts/dev/fresh_dbcheck.sh"):
# check-gold (+ test-suite хуулбар DB) → build/fresh_checkgold_ts.json; fresh_audit.py → build/fresh_audit.json.
set -uo pipefail
# $1 = сан (анхдагч evalset/fresh.jsonl), $2 = гаралтын угтвар (анхдагч build/fresh); $3 = --quiet (битүүмжилсэн сан)
ITEMS="${1:-evalset/fresh.jsonl}"; OUTP="${2:-build/fresh}"; Q="${3:-}"
python -m mn_text2sql check-gold "$ITEMS" --testsuite > "${OUTP}_checkgold_ts.json"
CG="${OUTP}_checkgold_ts.json" python -X utf8 - <<'PY'
import json
import os
r = json.load(open(os.environ["CG"], encoding="utf-8"))
print("stats", r["stats"])
for e in r["errors"]:
    print("E", e)
for w in r["warnings"]:
    print("W", w)
PY
python -X utf8 scripts/dev/fresh_audit.py --items "$ITEMS" --out "${OUTP}_audit.json" $Q
