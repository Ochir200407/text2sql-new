#!/usr/bin/env bash
# adapters/d2__arctic-r1-7b__merged16 байхгүй бол D2 адаптерыг суурь загвартай нэгтгэнэ (run_plan_l4.sh serve_d2_merged-ийн алхам).
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
cd "$T2S_ROOT"
MODEL=arctic-r1-7b
AD="adapters/d2__${MODEL}"
M="${AD}__merged16"
[ -f "$M/t2s_merge.json" ] && [ -f "$M/config.json" ] && exit 0
[ -f "$AD/adapter_model.safetensors" ] || { log "D2 адаптер алга: $AD"; exit 2; }
HF_ID="$(python -c "import yaml; print(yaml.safe_load(open('config/models.yaml', encoding='utf-8'))['models']['$MODEL']['hf_id'])")"
log "D2 LoRA-г нэгтгэж байна → $M"
python scripts/notebook/merge_lora.py --base "$HF_ID" --adapter "$AD" --out "$M"
