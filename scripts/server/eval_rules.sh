#!/usr/bin/env bash
# M1sq (M1a + ерөнхий SQL дүрэм) ба дүрмийн v3-ийн хэмжилт (2026-11-06). Modal: launch.py --fn run_gpu --cmd "bash scripts/server/eval_rules.sh"
#   STEPS: gen — D2 (served=d2) дээр M1sq-ийг EVAL_SPLITS дээр; post — M1sq/M1a-г ижил кодоор дахин сонгоно, чуулгад M1sq нэмнэ (M1ens6).
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
cd "$T2S_ROOT"
S=scripts/server
MODEL=arctic-r1-7b
D2M="adapters/d2__${MODEL}__merged16"
STEPS="${STEPS:-gen post}"
has() { [[ " $STEPS " == *" $1 "* ]]; }
SPLITS="${EVAL_SPLITS:-fresh test}"
FX="--refix afx --kpi-fix --trunc-date"
compact() { python scripts/notebook/compact_results.py "results/runs/$1/$2/${MODEL}__mn__s0.jsonl" || true; }

if has gen; then
  bash "$S/ensure_d2.sh"
  MODEL_PATH="$D2M" SERVED=d2 T2S_VLLM_ARGS="--dtype half --tensor-parallel-size 1 --max-model-len 32768 --gpu-memory-utilization 0.90 --enable-prefix-caching" \
    bash "$S/serve_model.sh" "$MODEL"
  for SPL in $SPLITS; do
    log "=== M1sq $SPL"
    T2S_LLM_TIMEOUT_S=900 python -m mn_text2sql eval --run M1sq --model "$MODEL" --split "$SPL" --variants mn \
      --workers "${WORKERS:-8}" --var best_a="${BEST_A:-A7}"
    compact "$SPL" M1sq
  done
  bash "$S/serve_model.sh" stop || true
fi

if has post; then
  for SPL in $SPLITS; do
    for R in M1a M1sq; do
      [ -f "results/runs/$SPL/$R/${MODEL}__mn__s0.jsonl" ] || { log "$R $SPL алга"; continue; }
      python -m mn_text2sql reselect --from "$R" --to "${R}_v3" --split "$SPL" --no-filter $FX --rules v3 && compact "$SPL" "${R}_v3"
    done
    python -m mn_text2sql reselect --from M1rr --to M1ensv3 --split "$SPL" --extra M1ks M1a M1g8 M1m $FX --rules v3 --lint \
      && compact "$SPL" M1ensv3 || log "M1ensv3 $SPL: алдаа"
    python -m mn_text2sql reselect --from M1rr --to M1ensv2 --split "$SPL" --extra M1ks M1a M1g8 M1m $FX --rules v2 --lint \
      && compact "$SPL" M1ensv2 || log "M1ensv2 $SPL: алдаа"
    python -m mn_text2sql reselect --from M1rr --to M1ens6 --split "$SPL" --extra M1ks M1a M1g8 M1m M1sq $FX --rules v3 --lint \
      && compact "$SPL" M1ens6 || log "M1ens6 $SPL: алдаа"
  done
fi
log "eval_rules: дууслаа (STEPS=$STEPS)"
