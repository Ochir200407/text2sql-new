#!/usr/bin/env bash
# =====================================================================
# Өөрийн DB-ийн их хэмжээний сургалтын өгөгдлөөр (agent + synth_own) D2-оос үргэлжлүүлэн сургах — жор d5 (2026-11-03).
# docs/TRAIN_OWN.md. Modal: scripts/modal/t2s_modal.py --action train-own --steps "<алхмууд>".
#   validate — synth_own (build/synth_own/candidates.jsonl) ба агентын асуулт (build/train_q/train_q.jsonl)-ыг PG дээр
#              гүйцэтгэж шүүнэ → data/train/own_synth.jsonl (угтвар synth_own- / own_agent-) → t2s_train dedup
#              (dev/test/fresh/fresh2-тэй ойролцоог хасна) → own_synth_clean.jsonl
#   sample   — D2-ийн нэгтгэсэн жинг served=arctic-r1-7b болгож H4s prompt-оор 8 гаргалт (T 0.8), зөвийг хадгална; дараа
#              нь нэг ч зөвгүй асуултад cot (gold-guided reasoning). L4.
#   build    — t2s_train build --recipe d5
#   sft      — LoRA, суурь = D2-ийн нэгтгэсэн жин (A100: run_a100)
#   merge    — adapters/d5__arctic-r1-7b__merged16 (fp16)
#   eval     — served=d5: M1s5 (d5 + H4s + I3 сан + MADLAD) ба хяналт M1s2 (d2, ижил prompt) EVAL_SPLITS дээр
# =====================================================================
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
cd "$T2S_ROOT"
S="scripts/server"
MODEL=arctic-r1-7b
STEPS="${STEPS:?STEPS=\"validate sample build sft merge eval\"}"
D2M="adapters/d2__${MODEL}__merged16"
D5="adapters/d5__${MODEL}"
D5M="adapters/d5__${MODEL}__merged16"
has() { [[ " $STEPS " == *" $1 "* ]]; }
export T2S_BEST_A="${BEST_A:-A7}"

need_d2m() {   # D2-ийн нэгтгэсэн жин: volume-д байхгүй бол адаптер + суурь загвараас нэгтгэнэ (шинэ данс)
  bash "$S/ensure_d2.sh"
  [ -f "$D2M/config.json" ] || { log "D2 нэгтгэсэн жин алга: $D2M"; exit 2; }
}

if has validate; then
  log "### validate: synth_own ба агентын асуулт PG дээр"
  mkdir -p data/train build/synth_own build/train_q
  if [ -f build/synth_own/candidates.jsonl ]; then
    python scripts/synth/exec_validate.py --in build/synth_own/candidates.jsonl --out build/synth_own/validated.jsonl \
      --rejected build/synth_own/rejected.jsonl --train-out data/train/own_synth.jsonl --append \
      --origin synth_own --source-name own_synth --stats-out build/synth_own/exec_stats.json | tail -40
  fi
  if [ -f build/train_q/train_q.jsonl ]; then
    python scripts/synth/exec_validate.py --in build/train_q/train_q.jsonl --out build/train_q/validated.jsonl \
      --rejected build/train_q/rejected.jsonl --train-out data/train/own_synth.jsonl --append \
      --origin own_agent --source-name own_agent --stats-out build/train_q/exec_stats.json | tail -40
  fi
  t2s_train dedup | tail -30
fi

if has sample; then
  need_d2m
  log "### sample (H4s, D2 → served=arctic-r1-7b)"
  if [ ! -f build/index_plus/.ok ]; then   # H4s-ийн жишээний сан (160 + 195, dev-гүй) — vLLM асахаас өмнө GPU-гаар
    T2S_EMBED_DEVICE=auto t2s index-build --extra-examples knowledge/examples_plus.jsonl --out build/index_plus \
      > build/index_plus.json && touch build/index_plus/.ok
  fi
  MODEL_PATH="$D2M" SERVED="$MODEL" T2S_VLLM_ARGS="${T2S_VLLM_ARGS:---dtype half --tensor-parallel-size 1 --max-model-len 16384 --gpu-memory-utilization 0.90 --enable-prefix-caching}" \
    bash "$S/serve_model.sh" "$MODEL"
  LIM=(); [ -n "${SAMPLE_LIMIT:-}" ] && LIM=(--limit "$SAMPLE_LIMIT")
  for SRC in ${SAMPLE_SOURCES:-own_synth_clean.jsonl human.jsonl}; do
    t2s_train sample --model "$MODEL" --source "$SRC" --prompt h4s "${LIM[@]}" | tail -20
    t2s_train cot --model "$MODEL" --source "$SRC" --prompt h4s | tail -20
  done
  bash "$S/serve_model.sh" stop || true
fi

if has build; then
  t2s_train build --recipe d5 --model "$MODEL" | tail -40
fi

if has sft; then
  need_d2m
  log "### SFT d5 (суурь $D2M)"
  t2s_train sft --recipe d5 --model "$MODEL" --base "$D2M" | tail -40
fi

if has merge; then
  need_d2m
  [ -f "$D5M/config.json" ] || t2s_train merge --model "$MODEL" --base "$D2M" --adapter "$D5" --out "$D5M" --dtype fp16
fi

if has eval; then
  [ -f "$D5M/config.json" ] || { log "d5 нэгтгэсэн жин алга: $D5M"; exit 2; }
  ARGS="${T2S_VLLM_ARGS:---dtype half --tensor-parallel-size 1 --max-model-len 32768 --gpu-memory-utilization 0.90 --enable-prefix-caching}"
  for SPL in ${EVAL_SPLITS:-fresh}; do
    for PAIR in ${EVAL_RUNS:-M1s5:d5 M1s2:d2}; do
      RID="${PAIR%%:*}"; AD="${PAIR##*:}"
      MP="$D5M"; [ "$AD" = d2 ] && MP="$D2M"
      if ! curl -sf "http://localhost:${T2S_VLLM_PORT:-8000}/v1/models" 2>/dev/null | grep -q "\"$AD\""; then
        bash "$S/serve_model.sh" stop >/dev/null 2>&1 || true
        MODEL_PATH="$MP" SERVED="$AD" T2S_VLLM_ARGS="$ARGS" bash "$S/serve_model.sh" "$MODEL"
      fi
      log "=== eval $RID ($AD) $SPL"
      T2S_LLM_TIMEOUT_S=900 python -m mn_text2sql eval --run "$RID" --model "$MODEL" --split "$SPL" --variants mn \
        --workers "${WORKERS:-8}" --var best_a="$T2S_BEST_A"
      python scripts/notebook/compact_results.py "results/runs/$SPL/$RID/${MODEL}__mn__s0.jsonl" || true
    done
  done
  bash "$S/serve_model.sh" stop || true
fi
log "train_own: дууслаа (STEPS=$STEPS)"
