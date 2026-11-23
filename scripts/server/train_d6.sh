#!/usr/bin/env bash
# d6 (2026-11-07): d5-аас үргэлжлүүлэх зорилтот fine-tune. Modal: launch.py --fn run_gpu|run_a100 --cmd "bash scripts/server/train_d6.sh" --env STEPS=...
#   validate — build/train_q6/train_q6.jsonl PG дээр шүүж → own_d6.jsonl → eval-тэй давхардлыг хасаж own_d6_clean.jsonl
#   sample   — d5-ын нэгтгэсэн жин, H4s, SAMPLE_N гаргалт; нэг ч зөвгүйд cot (L4)
#   build    — t2s_train build --recipe d6
#   sft      — суурь = d5-ын нэгтгэсэн жин (A100: run_a100); merge — adapters/d6__arctic-r1-7b__merged16
#   eval     — M1s6 (d6) EVAL_SPLITS дээр; хяналт нь хадгалагдсан M1s5
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
cd "$T2S_ROOT"
S=scripts/server
MODEL=arctic-r1-7b
STEPS="${STEPS:?STEPS=\"validate sample build sft merge eval\"}"
D5M="adapters/d5__${MODEL}__merged16"
D6="adapters/d6__${MODEL}"
D6M="${D6}__merged16"
has() { [[ " $STEPS " == *" $1 "* ]]; }
export T2S_BEST_A="${BEST_A:-A7}"
[ -f "$D5M/config.json" ] || { log "d5 нэгтгэсэн жин алга: $D5M"; exit 2; }

if has validate; then
  mkdir -p data/train
  rm -f data/train/own_d6.jsonl
  python scripts/synth/exec_validate.py --in build/train_q6/train_q6.jsonl --out build/train_q6/validated.jsonl \
    --rejected build/train_q6/rejected.jsonl --train-out data/train/own_d6.jsonl --append \
    --origin own_d6 --source-name own_d6 --stats-out build/train_q6/exec_stats.json | tail -30
  t2s_train dedup --only own_d6.jsonl | tail -20
fi

if has sample; then
  MODEL_PATH="$D5M" SERVED="$MODEL" T2S_VLLM_ARGS="--dtype half --tensor-parallel-size 1 --max-model-len 16384 --gpu-memory-utilization 0.90 --enable-prefix-caching" \
    bash "$S/serve_model.sh" "$MODEL"
  t2s_train sample --model "$MODEL" --source own_d6_clean.jsonl --prompt h4s --n "${SAMPLE_N:-4}" --max-keep "${MAX_KEEP:-2}" | tail -20
  t2s_train cot --model "$MODEL" --source own_d6_clean.jsonl --prompt h4s | tail -20
  bash "$S/serve_model.sh" stop || true
fi

if has build; then t2s_train build --recipe d6 --model "$MODEL" | tail -40; fi
if has sft; then t2s_train sft --recipe d6 --model "$MODEL" --base "$D5M" | tail -40; fi
if has merge; then
  [ -f "$D6M/config.json" ] || t2s_train merge --model "$MODEL" --base "$D5M" --adapter "$D6" --out "$D6M" --dtype fp16
fi

if has eval; then
  [ -f "$D6M/config.json" ] || { log "d6 нэгтгэсэн жин алга: $D6M"; exit 2; }
  MODEL_PATH="$D6M" SERVED=d6 T2S_VLLM_ARGS="--dtype half --tensor-parallel-size 1 --max-model-len 32768 --gpu-memory-utilization 0.90 --enable-prefix-caching" \
    bash "$S/serve_model.sh" "$MODEL"
  for SPL in ${EVAL_SPLITS:-fresh test}; do
    T2S_LLM_TIMEOUT_S=900 python -m mn_text2sql eval --run M1s6 --model "$MODEL" --split "$SPL" --variants mn \
      --workers "${WORKERS:-8}" --var best_a="$T2S_BEST_A"
    python scripts/notebook/compact_results.py "results/runs/$SPL/M1s6/${MODEL}__mn__s0.jsonl" || true
  done
  bash "$S/serve_model.sh" stop || true
fi
log "train_d6: дууслаа (STEPS=$STEPS)"
