# Сургалт (C, D, F4, F6, F10)

> **2026-11-23-ны байдлаар одоогийн.** Эцсийн тоо — `docs/RESULTS_FINAL.md` (зөрвөл тэр баримт ба `docs/WORKLOG.md` зөв).

Сургалт A100 80 GB дээр явагдана: GRPO-д rollout ба сургалт нэг GPU-д зэрэг багтах ёстой. sqrl-9b-ийн RAG-тай SFT
L4-д багтахгүй. Скрипт: `scripts/server/train_a100.sh <model>` — хоёр үе шат: `STEPS="data sample build sft"`, дараа нь L4 дээрх үнэлгээгээр C-шилдгийг сонгоод `STEPS=grpo BEST_SFT=...`. Бүх үе шатад `BEST_A` заавал (сургалтын prompt = A-шилдэг). Тохиргоо: `config/training.yaml`.

C, D бүлгийн дараа SQL бичигчийг өөрийн DB-ийн өгөгдлөөр дөрвөн шат дараалан сургасан (d5, d6 — Modal A100, LoRA; d7, d8 —
Kaggle 2×T4, QLoRA), орчуулагчийг (MADLAD-400-3B, M1) мөн нэмж сургасан. Эдгээрийг доорх «Өөрийн DB-ийн дараалсан сургалт
(d5 → d6 → d7 → d8)» ба «Орчуулагчийн сургалт (MADLAD-400-3B, M1)» хэсэгт бичив.

## Өгөгдөл

| Эх сурвалж | Лиценз | Ашиглалт |
|---|---|---|
| BIRD train (9.4k асуулт, 69 SQLite DB) | CC BY-SA 4.0 | 5k асуулт сонгоно (DB-ээр давхаргалж), BIRDTurk маягаар монгол руу орчуулна |
| Өөрийн DB-ийн синтетик (C3) | — | Хүний жишээний SQL-ийн тогтмолыг сольж, LLM-ээр монгол асуулт бичүүлнэ, гүйцэтгэлээр шалгана |
| Жишээний сан (`knowledge/examples.jsonl`) | — | 160 асуулт (eval-д ороогүй; eval set-тэй ижил аргаар LLM агентаар ноороглож, gold-ийг гүйцэтгэлээр баталгаажуулсан) |
| Spider (сонголттой) | CC BY-SA 4.0 | `data/train_raw/spider`-д гараар байршуулбал |

Орчуулга ба синтез Apache лицензтэй загвараар (qwen3.5-9b) хийгдэнэ. NLLB-200 нь CC-BY-NC тул хэрэглэхгүй.

- **Галиг.** Сургалтын асуултын 30%-ийг галиг хувилбараар үүсгэнэ.
- **Давхардлын шүүлт (`t2s_train dedup`).** Dev/test асуулт ба тэдгээрийн хувилбартай ойролцоог хасна:
  embedding cosine ≥ 0.9 (bge-m3), эсвэл тэмдэгтийн n-gram ≥ 0.8. Мөн өөрийн DB дээр eval-ийн gold-той ижил үр дүнтэй
  мөрийг хасна.

```bash
t2s_train fetch-bird          # data/train/bird_selected.jsonl
t2s_train translate           # → bird_mn.jsonl (qwen3.5-9b асаалттай)
t2s_train synth               # → own_synth.jsonl
t2s_train dedup               # → bird_mn.jsonl (шүүсэн), own_synth_clean.jsonl, human.jsonl, dedup_report.json
```

## C1/C2 — rejection sampling ба CoT

```bash
t2s_train sample --model arctic-r1-7b --source bird_mn.jsonl         # 8 гаргалт (T 0.8), зөвийг ≤ 4 хадгална
t2s_train cot    --model arctic-r1-7b --source bird_mn.jsonl         # n_correct = 0 асуултад gold-guided reasoning
t2s_train sample --model arctic-r1-7b --source bird_mn.jsonl --variants en     # C4/C7-ийн англи гаргалт
```

- **Sampling.** Prompt нь үнэлгээний A-шилдэг протоколтой ижил. BIRD асуултад evidence-ийг (BIRD-ийн стандарт оролт) оруулна; F1 (A1 аналог) үнэлгээ evidence-гүй хэвээр. sqrl-ийн
  `<sql>`-ээр DB судалсан алхмууд траектор хэлбэрээр хадгалагдана.
- **C2 шүүлт.** «Gold-ыг шууд хуулсан» гаргалтыг хасна: эцсийн хариултын SQL-ээс бусад хэсэгт gold SQL үгчлэн гарсан,
  эсвэл hint-ийг дурдсан («the note», «private», «correct query», «given/provided SQL» г.м., `cot.drop_phrases`).
  Completion бүхэлдээ (reasoning + `<answer>`-ийн хураангуй) шалгагдана — доорх «2026-10-30 засвар» (B2). Сургалтын
  prompt-оос hint-ийг хасна.
- **stats.jsonl.** Асуулт бүрийн n_correct-ийг хадгална. GRPO-д «заримдаа шийддэг» (1..7/8) асуултыг эндээс сонгоно.

## SFT (LoRA)

```bash
t2s_train build --recipe c3 --model arctic-r1-7b     # data/train/sft/c3__arctic-r1-7b.jsonl ({prompt, completion})
t2s_train sft   --recipe c3 --model arctic-r1-7b     # adapters/c3__arctic-r1-7b/
```

Hyperparameter (`sft_defaults`): LoRA r = 32, α = 64, бүх linear давхарга, LR 2e-4, cosine, 2 epoch, max_length 8192,
bf16, gradient checkpointing, loss зөвхөн completion дээр.

| Жор | Онцлог |
|---|---|
| c1 | Rejection |
| c2 | + cot |
| c3 | + synth + human |
| c4_en30 / c4_en50 | Англи 30% / 50% |
| c5_r64 | r = 64 |
| d2 | RAG-тай prompt: C-ийн гаргалтыг дахин ашиглаж prompt-ыг B5-аар солино |
| d3 | H4s-ийн богино prompt, өөрийн DB + BIRD 600, QLoRA (T4 fp16) |
| d5 / d6 / d7 / d8 | Өөрийн DB-ийн дараалсан сургалт, H4s prompt — доорх тусдаа хэсэг |
| f6 | «Restated: …» pivot |
| f10 | sqrl, search_values траектор |

Qwen3.5 (sqrl) нь `...ForConditionalGeneration` архитектуртай тул `AutoModelForImageTextToText`-оор ачаална. Unsloth
нь Qwen3.5-ийн bf16 LoRA-г дэмждэг (сонголттой хувилбар).

## GRPO (C6, C7, D4, F4)

```bash
t2s_train merge --model arctic-r1-7b --adapter adapters/c3__arctic-r1-7b --out adapters/c3__arctic-r1-7b__merged
t2s_train grpo  --recipe c6 --model arctic-r1-7b --init adapters/c3__arctic-r1-7b__merged
```

- **Reward:** 1 (үр дүн таарсан), 0.1 (ажилласан ч буруу), 0 (алдаа).
- **Тохиргоо:** 8 rollout, T 0.8, β 0.001, LR 1e-6, 2000 «заримдаа шийддэг» асуулт. TRL GRPOTrainer, vLLM colocate.
- **C7.** Англи асуултыг 25% replay хийнэ.
- **F4.** Асуулт бүрийн 3 хувилбарыг (mn, latin, en) дараалуулж нэг generation batch-д оруулна. Гурвуулаа ижил үр
  дүн өгвөл +0.2 нэмнэ.
- **sqrl.** RL нь нэг ээлжит (A5 протокол, max_steps = 0): TRL GRPO олон ээлжит tool орчин дэмждэггүй. Тиймээс eval_adapters.sh нь sqrl-ийн GRPO загварыг нэмэлтээр `--set agent_max_steps=0 --tag s0`-оор (сургалттай ижил протоколоор) үнэлнэ.
- **Гаралт.** LoRA-г эхлэлийн загвартай нэгтгэж (`adapters/c6__<model>__merged`) vLLM-д `SERVED=c6`-ээр ажиллуулна.

## Мартагдал ба ерөнхий чадвар

- **Англи dev:** `--variants en`.
- **BIRD-dev (англи):** `eval --run F1 --set adapter=c3 --tag c3 --variants en`.
- **Монгол ерөнхий (Belebele khk_Cyrl, 300 асуулт):**
  `t2s_train general-eval --model arctic-r1-7b --served-name c3`. Суурь загвартай харьцуулна.

`eval_adapters.sh` эдгээрийг автоматаар ажиллуулна.

## Өөрийн DB-ийн дараалсан сургалт (d5 → d6 → d7 → d8)

D2-ын сургалтад өөрийн DB-ийн жишээ бараг ороогүй: B5-ын prompt (~20k токен) `max_length: 16384`-д багтаагүй тул өөрийн
DB-ийн 344 мөр бүгд хасагдсан. D2 ахиц өгөөгүй (dev 14.3 → 15.7%; ижил кодоор 82 → 81, +12/−13, p = 1.0). Иймд
2026-11-03-аас SQL бичигчийг (Arctic-Text2SQL-R1-7B) өөрийн DB-ийн шинэ асуултаар дөрвөн шат дараалан сургав.

- **Дараалал.** Шат бүр өмнөх adapter-ыг суурь загварт нэгтгэсэн жин дээр сургагдана: HF суурь + d2 → d5 → d6 → d7 → d8.
  Шат бүр зөвхөн тухайн шатны шинэ асуултаар сургагдана (өмнөх шатны мөрийг давтахгүй).
- **Prompt.** Бүх шатанд H4s — schema linking-тэй богино prompt (`prompt: h4s`, `sample_prompt: h4s`, жишээний сан
  `build/index_plus`, `max_length: 9216`, `drop_truncated: true`). Rejection sampling-ийг зорилтот prompt-оор шууд хийнэ.
- **Жор.** `config/training.yaml`-ийн `d5`, `d6`, `d7`, `d8`. Үнэлгээний run нь `config/experiments.yaml`-ийн
  `M1s5` … `M1s8e` (docs/EXPERIMENTS.md «Өөрийн DB-ийн сургалтын run-ууд»).
- **Тоо.** Эцсийн тоо `docs/RESULTS_FINAL.md` §5.2-т. Доорх тоог түүнээс ба `docs/WORKLOG.md`-ээс (2026-11-04 … 11-23) авав.

### Хураангуй

| Шат | Бичсэн асуулт | Шалгалт, dedup-ийн дараа | SFT мөр | Суурь жин | GPU, арга | Алхам, эпох | Loss |
|---|---|---|---|---|---|---|---|
| D2 | — (өөрийн DB-ийн жишээ бараг ороогүй) | — | 3 756 | Arctic-R1-7B | A100, LoRA | 470 алхам | — |
| d5 | доорх задаргаа | 2 552 | 5 010 (+ хяналтын 249) | D2 нэгтгэсэн | Modal A100, LoRA r = 32, bf16, LR 1e-4 | 2 эпох | train_loss 0.249 |
| d6 | 860 | 740 | 1 028 (+ хяналтын 48) | d5 нэгтгэсэн | Modal A100, LoRA r = 32, bf16, LR 5e-5 | 116/130 алхамд зогссон → checkpoint-100 | — |
| d7 | 625 (хяналтын дараа 618) | 568 | 797 | d6 merged16 | Kaggle 2×T4, QLoRA fp16, LR 1e-4 | 100 алхам, 2 эпох, 5.2 цаг | train_loss 0.130 |
| d8 | 520 (хяналтын дараа 512) | 472 | 622 | d7 merged16 | Kaggle 2×T4, QLoRA fp16, LR 1e-4 | 78 алхам (2 эпох × 39) | алхмын loss 0.138 → 0.087–0.097 |

`docs/RESULTS_FINAL.md` §5.2-ын «Шинэ асуулт» багана d5–d7-д шалгалтын дараах тоог (2 552, 740, 568), d8-д хяналтын дараах
512-ыг (шалгалтын дараа 472) өгсөн. d6-ийн loss бүртгэгдээгүй.

Хэмжсэн нөлөө (McNemar, хоёр талт, засваргүй p; «+a/−b» = шинэ шатанд зөв болсон / буруу болсон асуулт):

| Шат | Харьцуулалт | fresh 400 | test 200 | fresh + test 600 |
|---|---|---|---|---|
| d5 | M1s2 (D2) → M1s5, хариулах боломжтой асуулт; ганц загвар, reselect-гүй | 115 → 134, +36/−17, **p = 0.013** | 90 → 97, +15/−8, p = 0.21 | — |
| d6 | M1s5_v3 → M1s6_v3, нийт зөв | 208 → 218, +30/−20, p = 0.20 | 155 → 161, +14/−8, p = 0.29 | 363 → 379 (63.2%) |
| d7 | M1s6_v3 → M1s7_v3, нийт зөв | 218 → 236, +38/−20, **p = 0.025** | 161 → 161, +9/−9, p = 1.0 | 379 → 397 (66.2%) |
| d8 | M1s7e → M1s8e, загварын түүхий гаралт | 193 → 207, +22/−8, **p = 0.016** | 125 → 129, +8/−4, p = 0.39 | 318 → 336, +30/−12, **p = 0.008** |
| d8 | M1s7e_v3f → M1s8e_v3f, эцсийн тохиргоо | 255 → 262, +19/−12, p = 0.28 | 166 → 163, +4/−7, p = 0.55 | 421 → 425, +23/−19, p = 0.64 |

- fresh, test нь 2026-11-01-ээс хойш тааруулалтад ашиглагдсан тул дээрх тоо **өөдрөг**. Test дээр d5–d8-ын ахиц
  ажиглагдаагүй.
- Бие даасан хэмжилт (битүүмжилсэн сан, тус бүр нэг удаа): fresh2 дээр d7 (M1s7e_v3f) 172/304 = 56.6%, fresh3 дээр d8
  (M1s8e_v3f) 175/304 = 57.6%. **68%-ийн зорилтод хүрээгүй**; fresh + test-ийн 70.2% (d7) / 70.8% (d8) нь хөгжүүлэлтийн
  өөдрөг дүн.

### Шат бүрийн өгөгдөл

- **d5 (2026-11-03 … 11-06).** Нийт 2 552 асуулт: `synth_own` 2 779-өөс DB-ийн шалгалт (2 106) ба семантик хяналтын дараа
  1 485; BIRD-ийн SQL бүтцийг манай схем рүү агентуудаар буулгасан 930 (`own_agent`; `build/train_q/TRAIN_BRIEF.md`, `BIRD_BRIEF.md`); `human` 137 жишээ.
  D2-ын нэгтгэсэн жингээр 8 гаргалт (T 0.8): `own_synth_clean` 2 415 асуултын 1 415-д ≥ 1 зөв гаргалт, cot 832-ыг нөхсөн;
  `human` 137-гийн 103-т зөв, cot 29. SFT 5 010 мөр (2 203 өвөрмөц prompt) + хяналтын 249 мөр (`eval_share: 0.05`).
  Modal A100, bf16, LoRA r = 32 / α = 64, 2 эпох. Modal-ын данс солигдсон тул checkpoint-350-аас үргэлжилсэн.
- **d6 (2026-11-07).** Шинэ 860 асуулт → DB-ийн шалгалт 749 → dedup 740 (`own_d6_clean`). d5-аар sampling; шийдэгдээгүй
  247-гийн 231-ийг cot нөхсөн. SFT 1 028 мөр + хяналтын 48. Кредитийн хамгаалагч сургалтыг 116/130 алхамд зогсоосон тул
  `checkpoint-100`-г эцсийн adapter болгож ашигласан. Үнэлгээг Kaggle 2×T4 дээр хийсэн (`STAGE=d6eval`,
  `config/kaggle_overrides_d6.env`).
- **d7 (2026-11-08).** M1s6_v3-ийн fresh дээрх сул талыг (хэцүү 16/63, payments, cross, loans, CTE) онилсон. 4 агент 625
  асуулт бичсэн (`build/train_q7/D7_BRIEF.md`): multistep 20%, ratio 15%, date 15%, stats 10%, distinct / filter /
  outshape / join тус бүр 10%. Давхардал 6 ба хянагчийн хассан 1-ийг хасаад 618 (18 засвар) → DB-ийн шалгалт ба dedup-ийн
  дараа 568. d6-аар sampling (4 гаргалт, ≤ 2 хадгална): 336/568 шийдэгдсэн; cot 197/210; SFT 797 мөр. QLoRA (4 бит, fp16),
  batch 1 × GA 8 × 2 процесс (DDP) = үр дүнтэй batch 16; 100 алхам, 18 710 с, train_loss 0.1299. Хяналтын мөргүй
  (`eval_share: 0`).
- **d8 (2026-11-18 … 11-20).** Fresh2 дээр хамгийн сул гарсан хэцүү ба олон домэйн холилдсон (cross) асуултыг онилсон
  (`build/train_q8/D8_BRIEF.md`: хүнд 55%; multistep 25, ratio 20, fanout 20, join 15, filter 10, outshape 10 хувь).
  4 агент 520 асуулт → давхардал 7 ба хяналтын дараах 1-ийг хасаад **512** (хүнд 280, дунд 181, хялбар 51; cross 154;
  9 засвар) → DB-ийн шалгалт 486 (хасагдсан 26: үнэлгээний сантай ижил үр дүн 24, тогтмол хэмжүүр 1, ганц 0 — 1) → dedup
  **472**. d7-оор sampling (4 гаргалт, ≤ 2 хадгална, 2 дамжлага): 240/472 (50.8%) шийдэгдсэн; дараа нь cot; SFT **622** мөр
  (тасарсан 3 хасагдсан; токен median 6 528, max 8 682). Жор d7-той ижил; 78 алхам (2 эпох × 39), ~3 мин/алхам.
  **Шинэ зүйл:** sample-ийн prompt-д зохиогчийн цэвэр англи асуултын (`question_en`) оронд сургалтын асуултын MADLAD M1
  орчуулгыг өгсөн (`T2S_TRAIN_EN_CACHE`; 472/472 мөрт). d5–d7-д сургалтын prompt цэвэр англи, үнэлгээнд MADLAD-ын
  орчуулга ордог зөрүү байсан. cot нь цэвэр англи хэвээр.

### Нийтлэг өгөгдлийн урсгал

Дөрвөн шат ижил дарааллаар явсан (d5 — Modal дээр `scripts/server/train_own.sh`, STEPS: validate sample build sft merge
eval; d7, d8 — Kaggle дээр `scripts/server/run_plan_l4.sh`-ийн `STAGE=d7`, `STAGE=d8`):

1. **Асуулт зохиох.** Чадварын бүлэг, домэйны хуваарьтай заавраар (brief) агентууд асуулт ба PostgreSQL gold SQL бичнэ;
   зохиогчоос өөр хянагч агентууд шалгаж засна. Статик шалгагч `build/fresh_tools/validate.py` давхардлыг шалгана
   (битүүмжилсэн fresh2, fresh3-ийн текстийг хэвлэхгүй).
2. **Gold SQL-ийг DB дээр шалгах.** `scripts/synth/exec_validate.py` — гүйцэтгэлийн алдаатай, хоосон, бүгд NULL, ганц 0,
   тогтмол хэмжүүртэй, үнэлгээний сантай ижил үр дүнтэй мөрийг хасна.
3. **Үнэлгээний сантай давхардлыг хасах.** `t2s_train dedup --only own_dN.jsonl` → `own_dN_clean.jsonl`. Харьцуулах сан
   нь `eval.dataset.heldout_files()` = dev, test, fresh, fresh2, fresh3 — битүүмжилсэн сангууд орно (асуултын n-gram /
   embedding, үр дүнгийн hash).
4. **Rejection sampling.** Өмнөх шатны нэгтгэсэн загвараар H4s prompt-оор гаргалт үүсгэж, DB дээр gold-той ижил үр дүн
   өгсөн гаргалтыг хадгална. d5: 8 гаргалт; d7, d8:
   `t2s_train sample --model arctic-r1-7b --source own_dN_clean.jsonl --prompt h4s --n 4 --max-keep 2`.
5. **Gold-guided reasoning.** Нэг ч зөв гаргалтгүй асуултад gold SQL-ээр чиглүүлсэн reasoning бичүүлнэ
   (`t2s_train cot --model arctic-r1-7b --source own_dN_clean.jsonl --prompt h4s`); gold-ыг хуулсан гаргалтыг C2-ийн
   шүүлт хасна.
6. **SFT мөр угсрах.** `t2s_train build --recipe dN --model arctic-r1-7b` → `data/train/sft/dN__arctic-r1-7b.jsonl`.
7. **SFT.** `t2s_train sft --recipe dN --model arctic-r1-7b --data-file <мөр> --base <өмнөх шатны нэгтгэсэн жин>`
   (2×T4 дээр `python -m torch.distributed.run --standalone --nproc_per_node 2 -m mn_text2sql.training sft …`).
8. **Adapter-ыг суурьт нэгтгэх.** `python scripts/notebook/merge_lora.py --base <өмнөх merged16> --adapter
   adapters/dN__arctic-r1-7b --out adapters/dN__arctic-r1-7b__merged16` (fp16). Нэгтгэсэн жинг vLLM-д `SERVED=dN`
   нэрээр ажиллуулна; дараагийн шатны sample ба SFT-ийн суурь болно.
9. **Үнэлгээ.** `t2s eval --run <M1s…> --split fresh|test --variants mn`, дараа нь GPU-гүй `t2s reselect` (`_v3`, `_v3f` —
   docs/EXPERIMENTS.md «Дахин сонголтын дагавар»).

### Kaggle дээр ажиллуулах (d7, d8)

`run_plan_l4.sh` нь эхэндээ `config/kaggle_overrides.env`-ийг (KEY=VALUE мөрүүд) уншдаг тул notebook-ийн нүдийг засалгүй
тохиргоог кодын dataset-ээр өгнө. `KO_UNTIL` (UTC огноо) өнгөрсөн override-оор ажиллахгүй (exit 2).

```bash
# аль нэгийг нь kaggle_overrides.env болгож хуулна
cp config/kaggle_overrides_d7.env config/kaggle_overrides.env   # d7: сургалт → M1s7 fresh, test → M1s7_v3
cp config/kaggle_overrides_d8.env config/kaggle_overrides.env   # d8: сургалт → M1s8e fresh, test → M1s8e_v3f
# кодын dataset-ийг дахин багцалж байршуулаад notebook-ийг GPU T4×2-оор Save & Run All; notebook дотор:
bash scripts/server/run_plan_l4.sh                              # STAGE-ийг override-оос авна
```

Notebook input:

- `STAGE=d7` — кодын dataset (`build/train_q7/train_q7.jsonl` орсон), `t2s-adapter-d2`, `t2s-adapter-d5d6` (d5-ын эцсийн
  adapter + d6-ийн checkpoint-100).
- `STAGE=d8` — кодын dataset (`build/train_q8/train_q8.jsonl` орсон), `t2s-adapter-d2`, `t2s-adapter-d5d6`, d7 adapter
  (`adapters_out/d7__arctic-r1-7b`), MADLAD M1 adapter (`madlad_m1`).

Алхмууд (дууссан алхмыг дараагийн сесс алгасна):

| Алхам | `STAGE=d7` | `STAGE=d8` |
|---|---|---|
| 1. validate (PG) | → `build/d7/own_d7_clean.jsonl` | → `build/d8/own_d8_clean.jsonl`, `build/d8/INPUT_SHA` |
| 1b. сургалтын асуултын орчуулга | — | train_q8 → `build/translations/m1_madlad_train_q8.jsonl`; хамралт 100% биш бол зогсоно |
| 2. суурь | d2 → d5 → d6 merged16 | d2 → d5 → d6 → d7 merged16 |
| 3. индекс | `build/index_plus`, `build/index_plus_dev` | ижил |
| 4. sample + cot | d6-аар | d7-оор; sample MADLAD-ын орчуулгатай prompt-оор 2 дамжлага, cot цэвэр англиар |
| 5. build | `--recipe d7` | `--recipe d8` |
| 6. QLoRA SFT (DDP) | суурь d6 merged16 | суурь d7 merged16 |
| 7. merge | d7 → fp16 | d8 → fp16 |
| 8. eval + reselect | `D7_RUN` (анхдагч M1s7) × `D7_SPLITS` → `_v3`; олон хувилбартай run-д мөн `_v3f` | `D8_RUN` (анхдагч M1s8e) × `D8_SPLITS` → `_v3f` |

| Хувьсагч | Анхдагч | Утга |
|---|---|---|
| `D7_BUDGET_MIN` / `D8_BUDGET_MIN` | 680 | сессийн төсөв, минут (d8-ын override-д 570) |
| `D7_EVAL_RESERVE_MIN` / `D8_EVAL_RESERVE_MIN` | 200 / 60 | SFT төсөв дуусахаас энэ хугацааны өмнө checkpoint хадгалаад зогсоно |
| `D7_RUN` / `D8_RUN` | M1s7 / M1s8e | үнэлэх run (V39-д `D7_RUN=M1s7e`) |
| `D7_SPLITS` / `D8_SPLITS` | "fresh test" | үнэлэх сан |
| `D7_EVAL_ONLY` / `D8_EVAL_ONLY` | 0 | 1: validate, sample, SFT-ийг алгасна; сургасан adapter input-д алга бол дахин сургахгүй (exit 2) |
| `D8_TRAIN_ONLY` | 0 | 1: SFT-ийн дараа eval-гүй дуусна |
| `D7_ADAPTER_SHA256` / `D8_ADAPTER_SHA256` | — | adapter-ийн sha256-г тулгана; таарахгүй бол exit 2 |
| `D8_MT_TRAIN` | 1 | сургалтын асуултыг MADLAD M1-ээр орчуулж sample-ийн prompt-д өгнө |
| `SAMPLE_N`, `MAX_KEEP` | 4, 2 | sample-ийн гаргалтын тоо, асуулт бүрээс хадгалах дээд тоо |
| `T2S_SAMPLE_WORKERS`, `T2S_LLM_TIMEOUT_S` | override-д 16, 600 | sample-ийн зэрэгцээ хүсэлт, LLM-ийн timeout (с) |
| `WORKERS` | 8 | eval-ийн зэрэгцээ хүсэлт (M1s7e-ийн V39-д 4, timeout 1200 с) |
| `D7_PINS` / `D8_PINS` | 1 | stage эхлэхдээ `requirements-d3.txt`-ийн түгжсэн хувилбарыг суулгана |
| `PIN_VERSIONS` | — (d8-ын override-д 1) | bootstrap-д хувилбарын түгжээ (доорх «2026-10-31 — хувилбарын түгжээ») |

Override файлууд:

- `config/kaggle_overrides_d7.env` — d7 сургалт + M1s7 (2026-11-08).
- `config/kaggle_overrides_d7e.env` — M1s7e test, fresh (2026-11-09, V39): `D7_RUN=M1s7e`, `D7_SPLITS="test fresh"`,
  `WORKERS=4`, `T2S_LLM_TIMEOUT_S=1200`.
- `config/kaggle_overrides_d8.env` — d8 сургалт + M1s8e (2026-11-18; `PIN_VERSIONS=1`).
- `config/kaggle_overrides_d7f2.env`, `config/kaggle_overrides_f3final_d8.env`, `config/kaggle_overrides_f3final_d7.env` —
  битүүмжилсэн fresh2 / fresh3-ийн эцсийн хэмжилтийн түүхэн бичлэг. Хоёр сан ашиглагдсан тул **дахин ажиллуулахгүй**
  (docs/EXPERIMENTS.md «Үнэлгээний сангууд ба хэмжилтийн дүрэм»).

### Тасалдлаас үргэлжлүүлэх (checkpoint + сэргээсэн архив)

Kaggle-ийн сесс 12 цагаар хязгаарлагддаг тул stage хэд хэдэн сессээр дуусдаг. Дүрэм: **өмнөх version-ий Output-ыг notebook
input болгоод ижил override-оор дахин ажиллуулна** — дууссан алхмыг алгасна.

- **Алхмын төлөв.** `build/d7/`, `build/d8/`-д `own_dN_clean.jsonl`, `samples/` (sample-ийн `.stats`), `sample.ok`,
  `cot.ok`, `dN__arctic-r1-7b.jsonl` (SFT мөр), `build_report.json` үлдэнэ. Notebook `build/`-ийг 15 минут тутам
  архивладаг; дараагийн сесс архиваас сэргээнэ. d8-д `INPUT_SHA` нэмэгдсэн: `train_q8.jsonl` өөрчлөгдсөн бол хуучин
  төлөвөөр сургахгүй (exit 2).
- **sample.** `.stats`-аас үргэлжилнэ. Timeout болсон асуулт stats-д бичигдэхгүй тул дараагийн дуудлагад дахин
  оролдогдоно (d8 stage sample-ийг 2 удаа дуудна).
- **SFT-ийн checkpoint.** `T2S_SAVE_STEPS` (10) алхам тутам `/kaggle/working/dN_train/dN__arctic-r1-7b/checkpoint-*`.
  `T2S_TRAIN_DEADLINE` (төсвийн төгсгөл − `D*_EVAL_RESERVE_MIN`) хүрэхэд checkpoint хадгалаад «dN SFT дуусаагүй» гэж
  exit 0-оор зогсоно. Дараагийн сесс input-ээс хамгийн их дугаартай `checkpoint-N`-ийг хуулж үргэлжлүүлнэ.
- **Дууссан adapter.** `/kaggle/working/adapters_out/dN__arctic-r1-7b/` (`adapter_config.json`,
  `adapter_model.safetensors`, `t2s_meta.json`, `build_report.json`). Дараагийн сесс input-ээс олж SFT-ийг алгасна.
- **merge, eval.** merge-ийг ≥ 40 минут үлдсэн үед л эхлүүлнэ. eval төсвийн төгсгөлөөс 5 минутын өмнө `timeout`-оор
  зогсож, дараагийн сесст үргэлжилнэ. reselect зөвхөн бүх асуулттай (бүрэн) run-д хийгдэнэ.
- **Kaggle-ийн онцлог.** (1) Амжилтгүй version-ий Output-ыг notebook input болгож болдоггүй — Output-ыг dataset-ийн шинэ
  хувилбар болгож оруулна (`t2s-v8-output`). (2) Notebook-ийн өөрийн Output input нь хамгийн сүүлийн **амжилттай**
  version-ийг mount хийдэг, автоматаар шинэчлэгддэггүй. (3) SFT-ийн дараа vLLM асаахын өмнө `NCCL_P2P_DISABLE`,
  `TORCH_NCCL_ASYNC_ERROR_HANDLING`, `PYTORCH_CUDA_ALLOC_CONF`-ийг unset хийнэ — үлдвэл vLLM TP=2
  `custom_all_reduce.cuh:164 'invalid argument'`-аар унадаг (V37, V49).

Бодит явц (Kaggle version):

| Шат | Version | Юу болсон |
|---|---|---|
| d7 | V35 | sample 4.7 цагт 528/568 асуулт дээр LLM timeout-оор унасан → timeout-ийг асуулт тутамд алгасдаг болгосон |
| d7 | V37 | sample, cot, build, SFT бүрэн дууссан (100 алхам); vLLM унасан (NCCL env) |
| d7 | V38 | d7 adapter-ыг сэргээж M1s7 fresh, test → M1s7_v3 |
| d7 | V39 | M1s7e test, fresh → M1s7e_v3, M1s7e_v3f |
| d8 | V48 | validate → MADLAD → sample → cot → build → SFT; 192 минутын хязгаарт 64/78 алхамд `checkpoint-64` |
| d8 | V49 | `checkpoint-64`-өөс 78 хүртэл үргэлжилж SFT дууссан; vLLM унасан (`expandable_segments`) |
| d8 | V50 | d8 adapter-ыг input-ээс сэргээж (SFT алгассан) M1s8e fresh, test → M1s8e_v3f |

### d8-ийн сургамж: түүхий гаралт сайжирсан ч эцсийн дүн сайжраагүй

- **Загварын түүхий гаралт сайжирсан.** M1s7e → M1s8e (дүрэм, шүүлтгүй): fresh 193 → 207 (+22/−8, p = 0.016); fresh + test
  600 асуултад +30/−12 (p = 0.008).
- **Эцсийн дүн сайжраагүй.** Засвар, санал хураалт, шүүлт, rules v3-ын дараа (`_v3f`) 421 → 425 (+23/−19, p = 0.64);
  test-д 166 → 163. Санал хураалт ба шүүлт d7-ийн алдааны нэг хэсгийг аль хэдийн засдаг тул хоёр ашиг давхцдаг.
- **Бие даасан хэмжилт.** fresh2 (d7) 56.6%, fresh3 (d8) 57.6% — сан өөр тул d7, d8-ын шууд харьцуулалт биш; итгэх завсар
  давхцана. d8 хэцүү асуултыг онилсон ч fresh3-т хэцүү асуулт 27.1% (13/48). 68%-ийн зорилтод хүрээгүй.
- **Дүгнэлт.** (1) Сургалтын шатыг дан загварын гаралтаар биш, эцсийн тохиргоогоор (8 хувилбар + шүүлт + дүрэм) хэмжинэ.
  (2) Аль загвараар эцсийн хэмжилт хийхийг дүнг харахаас өмнө дүрмээр тогтооно (M1s8e_v3f fresh + test ≥ 421 бол d8).
  (3) Үлдсэн нөөц нь сонголт (fresh3: 8 хувилбарын ядаж нэг нь зөв 156/232, сонгогдсон 132), зөв хувилбар огт үүсээгүй
  76 асуулт, хоёрдмол асуултыг таних (тодруулга 3/32). Цаашдын сайжруулалтыг шинэ битүүмжилсэн сан дээр хэмжинэ.

## Орчуулагчийн сургалт (MADLAD-400-3B, M1)

Эцсийн тохиргоонд SQL бичигчид асуултын англи орчуулгыг өгдөг (H4-ийн горим). Орчуулгаас үүдэх алдааг багасгахын тулд
MADLAD-400-3B-MT-г санхүүгийн хэллэгийн өгөгдлөөр QLoRA-аар нэмж сургав (M1, adapter `madlad_m1`; 2026-10-26).
Төлөвлөгөө ба дэлгэрэнгүй — `docs/MT_INVARIANT_PLAN.md` §5; эцсийн тоо — `docs/RESULTS_FINAL.md` §5.1.

| Зүйл | Утга |
|---|---|
| Өгөгдөл (MT v2) | санхүүгийн хэллэгийн 2 828 хос (val 287) → 8 601 сургалтын мөр (`data/mt/v2/MANIFEST.json`); кирилл ба латин оролт, нэр томьёоны зөвлөмж `[T: …]` |
| Арга | QLoRA: 4 бит NF4, тооцоолол fp32; LoRA r = 32, α = 64, dropout 0.05 |
| Оновчлол | LR 3e-4, cosine, warmup 3%, 2 эпох (270 алхам), дээд урт 256 токен |
| Batch | 4 × GA 8 × 2 GPU (DataParallel) = 64 — доорх «B7 — MADLAD M1 (баримт)» |
| GPU | Kaggle T4×2, 3.7 цаг (Version 16); loss 43.3 → 7.9 |
| Скрипт | `scripts/mt/train_mt.py --backend seq2seq`; Kaggle-д `STAGE=mt` (`MT_STEPS`, docs/MT_INVARIANT_PLAN.md §5.8) |
| Орчуулгын чанар | chrF++ 53.5 → **74.8** (Qwen3.5-9B: 58.0) |

- **Нөлөө.** dev-ийн хариулах боломжтой асуултад +40/−18 (p = 0.0054); test-д 41.1% → 53.6% (+32/−13, p = 0.0066).
- **Анхааруулга (leakage).** Сургалтын өгөгдөлд test-ийн алдааны шинжилгээнээс гарсан нэр томьёо орсон. Нөлөөлсөн 13
  асуултыг хасвал p = 0.047, төстэй 6-г ч хасвал p = 0.16. Иймд test дээрх ахицыг батлагдсан гэж үзэхгүй.
- **Хэрэглээ.** Орчуулгыг кэшээр өгнө: `build/translations/m1_madlad_improved.jsonl` (run-ийн
  `translation_cache: m1_madlad_improved`; M1a ба M1s… run-ууд). Шинэ сан эсвэл сургалтын асуултыг
  `scripts/mt/m0_translate.py --backend hf_seq2seq --model google/madlad400-3b-mt --adapter <madlad_m1> --hints lexicon
  --translit improved`-ээр орчуулна; d7, d8 stage кэшийн хамралтыг шалгаж, дутууг өөрөө орчуулдаг. d8-д сургалтын
  асуултын M1 орчуулгыг sample-ийн prompt-д өгсөн (`T2S_TRAIN_EN_CACHE`).

## 2026-10-30 засвар (сургалтын кодын review: B2–B10, L5)

Одоо байгаа өгөгдөл, adapter (c1–c3, d2, d3, MADLAD M1) хөндөгдөөгүй. Доорх засвар зөвхөн **дараагийн** ажиллуулалтад
нөлөөлнө. Тест: `tests/test_training_fixes.py`, `tests/test_training_fixes_sft.py`.

### Зан төлөв өөрчлөгдсөн (зөв болгох засвар — дараагийн ажиллуулалтад)

| # | Өмнө | Одоо |
|---|---|---|
| B2 | C2-ийн шүүлт зөвхөн `<answer>`-ийн өмнөх reasoning-ийг харж, «note», «private», «correct query» зэргийг таньдаггүй байсан. Hint нь «Private note … a correct query is …» гэж бичигдсэн | Completion бүхэлдээ шалгагдана (reasoning, `<answer>`-ийн хураангуй, sqrl-ийн бүх ээлж). Gold SQL-ийг эцсийн хариултын SQL-ээс бусад хэсэгт хайна (sqrl-ийн судлах `<sql>` алхам орно). `drop_phrases`-д note, private, correct/provided/given/reference query, тэмдэглэл, өгөгдсөн асуулга нэмэгдсэн. Хэллэг үгийн эхнээс таарна: «denote»-д «note» таарахгүй, «gold_sql»-д «gold» таарна. Hint-гүй prompt-д (асуулт, схем, evidence, sqrl-ийн observation) аль хэдийн байгаа хэллэгийг тухайн гаргалтад тооцохгүй. Жишээ нь асуулт «private schools» гэж агуулсан, эсвэл sqrl prompt «the hints» гэж агуулсан тохиолдол. `cot`-ийн гаралтад `dropped_by_reason` (`gold_verbatim`, `phrase:<хэллэг>`), мөн лог бичигдэнэ. «Note that …» гэх мэт ердийн хэллэг ч хасагдана (алдагдал нь хуурамч «тэмдэглэл» сурахаас бага). `phrase:note` олон гарвал жагсаалтыг «the note»/«private note» болгож нарийсгана |
| B3/F9 | plain/rag горимын prompt `item_id=None`-оор угсрагддаг байсан. Тиймээс RAG-тай (B5: D2/D4) prompt-д human мөр жишээний сангаас **өөрийгөө** few-shot болгон хардаг байв | Бүх горимд (plain/rag/h4s) мөрийн id ба family дамжина (`Sampler._pg_messages`; өмнө нь h4s-д л). Few-shot-оос human мөрийн өөрийн family, own_synth мөрийн эх жишээний family хасагдана. **plain (A7) prompt өөрчлөгдөхгүй**, учир нь retrieval/few-shot байхгүй. rag prompt өөрчлөгдөнө. D2 adapter өөрийгөө харсан prompt-оор сургагдсан гэдгийг харьцуулалтад тэмдэглэх |
| B4 | GRPO-ийн reward өөрийн DB-ийн SQL-ийг шууд PostgreSQL дээр ажиллуулдаг байсан (`sqlite_to_postgres`/postproc-гүй). BEST_A=A7 үед prompt «SQLite» гэж заадаг тул зөв SQLite хариулт (strftime, `= 1` boolean) reward 0 авдаг байв | Reward нь жорын prompt-той ижил RunOptions-той `Pipeline.process_sql`-ээр явна (A7-ийн хөрвүүлэлт → postproc → guard → гүйцэтгэл), үнэлгээ ба sampling-тай ижил. Зөвийн дүрэм sampling-тай нэг (`sampling.pg_correct`). Dataset зөвхөн BIRD мөртэй бол PG-ийн Pipeline үүсгэхгүй |
| L5 | `dedup` сургалтын мөрийн `question_mixed`-ийг шалгадаггүй байсан | Шалгана. `human_items` нь жишээний сангийн `question_mixed`-ийг `extra.question_mixed`-д хадгална (`data.item_questions`) |

### Анхдагч зан төлөв хэвээр (шинэ сонголт)

- **B5 — GRPO init.** `--init` өгөөгүй бол жорын `init`-ийг ашиглана: `best_sft` → `adapters/<best_sft>__<model>__merged`
  (c6/c7/f4-ийн өмнөх зам), жорын нэр → `adapters/<нэр>__<model>__merged` (d4 → d2), бусад нь зам/HF id.
  `t2s_meta.json`-д `init_source` бичигдэнэ. `train_a100.sh` `--init`-ийг тодорхой өгдөг тул өөрчлөлтгүй.
- **B6 — merge.** `t2s_train merge` нь W + (α/r)·B·A-г fp32-оор бодоод нэг удаа дугуйлна
  (`scripts/notebook/merge_lora.py`, numpy, тензор нэг нэгээр). PEFT-ийн bf16 merge-ийг ашиглахаа больсон.
  `--dtype bf16` анхдагч бөгөөд өмнөх гаралтын dtype-тай ижил. `fp16` (T4/vLLM) ба `fp32` сонгож болно. Tokenizer-ийг
  adapter-аас авна (өмнөх шиг). `merge_lora.py --dtype` анхдагч нь fp16 хэвээр. Энгийн LoRA-г л нэгтгэнэ (DoRA,
  modules_to_save дэмжихгүй — алдаа өгнө).
- **B9 — R2-A бэлэн байдал** (docs/research/R2_finetune_kaggle.md «R2-A»):
  - `sample --prompt h4s` нь зорилтот H4s prompt-оор шууд түүвэрлэж `__h4s__` файл бичнэ. `--index-dir`-ийг (анхдагч
    H4s = `build/index_plus`, dev-гүй) `cot`-д ч өгнө.
  - Хадгалах дүрэм: `sample --max-keep N --max-keep-all M` эсвэл `training.yaml` `sampling.max_keep` /
    `max_keep_all_correct`. Анхдагч нь 4 / null буюу өмнөх «≤ 4». R2-A-д 2 / 1: 1–7/8 зөв асуултаас ≤ 2, 8/8-аас ≤ 1, 0/8-аас 0.
  - Жорын `sample_prompt: h4s` нь `__h4s__` гаргалтыг цуглуулна. Жорын prompt-той ижил бол хадгалсан prompt-ыг
    дахин угсралгүй шууд ашиглана. Анхдагч: plain гаргалтыг цуглуулж prompt-ыг солих (D2/D3).
  - Validation: жорын `eval_share` (жишээ нь 0.1) тохируулбал `build` нь family-ээр бүлэглэсэн хэсгийг
    `data/train/sft/<recipe>__<model>.eval.jsonl`-д тусгаарлана. Нэг family-ийн мөр (human жишээ, түүний синтетик
    хувилбар, synth_own-ийн skeleton) бүгд нэг талд орно; BIRD мөр асуултаараа бүлэглэгдэнэ. `sft` тэр файлыг
    уншина (эсвэл `--eval-file`). `eval_steps` (анхдагч = save_steps) тутам eval_loss бодно. `early_stopping_patience`
    тохируулбал хамгийн бага eval_loss-тай checkpoint-ийг төгсгөлд ачаална; save_steps нь eval_steps-ийн үржвэр байх ёстой.
    Eval batch нь сургалтын batch-тай ижил (T4: 1). Анхдагч: `eval_share: 0`, eval-гүй.
  - `sft --base <хавтас|HF id>` нь суурийг (жишээ нь D2-ийг нэгтгэсэн fp16 жин) солино; revision-ийг зөвхөн HF суурьт
    хэрэглэнэ. Tokenizer нь `hf_id`-ийнх (build-ийн prompt-той ижил).

  R2-A-ийн жорын жишээ (нэмээгүй — Kaggle-ийн замаар тохируулна):
  ```yaml
  r2a: {kind: sft, data: [synth, human], prompt: h4s, sample_prompt: h4s, drop_truncated: true, eval_share: 0.1,
        early_stopping_patience: 2, eval_steps: 10, save_steps: 10, lora_r: 16, lora_alpha: 32, learning_rate: 5.0e-5,
        epochs: 1, max_length: 9216, per_device_batch_size: 1, gradient_accumulation: 8, quantize_4bit: true,
        fp16: true, bf16: false, gradient_checkpointing: true, completion_logits_only: true}
  ```
  ```bash
  t2s_train sample --model arctic-r1-7b --source own_synth_clean.jsonl --prompt h4s --max-keep 2 --max-keep-all 1
  t2s_train build --recipe r2a --model arctic-r1-7b
  torchrun --standalone --nproc_per_node 2 -m mn_text2sql.training sft --recipe r2a --model arctic-r1-7b \
      --base /kaggle/input/<d2-merged16> --output-dir /kaggle/working/r2a
  ```
  Validation-ийн family-г `data/train/{bird_mn,own_synth_clean,human}.jsonl`-ээс (`load_item_index`) авна.
- **B10 — `t2s_meta.json`.** SFT: `code` = {git `commit`, `dirty`, `tree_sha1` (src/*.py + config + knowledge, git-гүй
  Kaggle-д ч)}, `libs` (torch, transformers, trl, peft, datasets, accelerate, bitsandbytes, vllm, …, python, GPU),
  `data_sha256` = {train, eval}, `base`, `batch` = {per_device, grad_acc, n_gpu, world_size, effective}, `eval`
  (best_metric, best_checkpoint, early_stopped). GRPO: `init_source`, `prompt`, `dialect`, `dataset_sha256`, `code`,
  `libs`. Модуль: `training/provenance.py`.
- **B7 — MADLAD M1 (баримт).** `scripts/mt/train_mt.py --backend seq2seq`-ийг 2×T4 дээр torchrun-гүй ажиллуулсан тул
  Trainer DataParallel ашигласан. Алхмын бодит batch = 4 × 2 GPU × GA 8 = **64**, 32 биш. Warmup нь 32-оор тооцсон
  алхмын 3% байсан тул бодит алхмын ~6% болсон. Одоо meta-д `n_gpu`, `world_size`, `effective_batch`, `warmup` бичигдэж,
  DataParallel үед анхааруулга гарна. `--warmup-ratio R` өгвөл warmup-ийг бодит алхмын тооноос бодно
  (`warmup_ratio`, transformers ≥ 5-д `warmup_steps < 1`). Анхдагч нь хуучин томьёо. M1-ийн өгөгдөл, adapter хэвээр.

## 2026-10-31 — хувилбарын түгжээ ба resume-ийн хувилбар (review F6/F7)

**Ажиглагдсан хувилбар (эх сурвалж).** Kaggle-д бодитоор суулгасан нь баримтжсан цорын ганц багц бол D3-ийн түгжээ
`requirements-d3.txt` (`scripts/server/run_plan_l4.sh` STAGE=train_d3, `D3_PINS=1` анхдагч; sft.py-г эдгээрийн эх кодоор
шалгасан — `docs/IMPROVE_80_PLAN.md`, WORKLOG 2026-10-18): **vllm 0.32.0, transformers 5.19.0, trl 1.16.0, peft 0.21.2,
accelerate 1.15.0, bitsandbytes 0.50.2** (vLLM 0.32.0 нь transformers >=5.16.1,<5.20.0 шаарддаг). torch-ийн хувилбар
нь vLLM-ийн хамааралаар тодорхойлогдсон, тэмдэглэгдээгүй. Үнэлгээний сессүүд (bootstrap.sh) `requirements-gpu.txt`-ийг
**түгжээгүй** суулгасан (сессийн үеийн хамгийн сүүлийн vllm/transformers); локал `results/runs/**.meta.json`-д
`serving.vllm_version` байхгүй (тэр талбар R7 #1-ээс хойш нэмэгдсэн) — бодит хувилбарыг шинэ run-ий meta-гаас (`serving`)
ба сургалтын `t2s_meta.json`-ийн `libs`-ээс авна.

**F6 — сонголттой түгжээ (анхдагч зан төлөв хэвээр).** `PIN_VERSIONS=1 bash scripts/notebook/bootstrap.sh` бол
`PIN_FILE`-ийг (анхдагч `requirements-d3.txt`) pip-ийн constraints файл болгож өгнө:
`pip install -r requirements-gpu.txt -c $PIN_FILE` — нэг удаа шийдэж нэг удаа суулгана (хоёр дахь суулгалт биш); `PIN_FILE`-д байхгүй багц (torch,
sentence-transformers, datasets …) requirements-gpu.txt-ээр хэвээр суулгагдана. Суусан хувилбарыг `build/pip_versions.txt`-д
бичнэ. `PIN_FILE` алга бол анхааруулаад түгжээгүй үргэлжилнэ. Тохируулаагүй бол суулгалт өмнөхтэй яг ижил.
Kaggle-д (notebook-ийн нүдийг засах боломжгүй үед) `config/kaggle_overrides.env`-д `PIN_VERSIONS=1` (ба хэрэгтэй бол
`PIN_FILE=…`) бичиж болно: bootstrap.sh нь run_plan-аас өмнө ажилладаг тул файлыг source хийхгүй, зөвхөн эдгээр 2 түлхүүрийг
уншина; `KO_UNTIL` (UTC) өнгөрсөн бол тэдгээрийг тоохгүй (run_plan-тай ижил).

**F7 — resume-ийн prompt/кодын хувилбар.** `options_hash` (файлын нэр, `opts_hash`) **өөрчлөгдөөгүй** — хуучин run
хэвээр үргэлжилнэ. Нэмэлт: meta-д `code_digest` (llm/pipeline/retrieval/security/text/knowledge/db/eval-ийн *.py +
config.py + knowledge/*.yaml-ийн sha1, CRLF-ийг LF болгож), бичлэг бүрт `code_digest`. Resume үед өмнөх бичлэгүүдийн
`prompt_version` (prompts.py-ийн hash, бүх бичлэгт аль хэдийн байдаг) ба `code_digest` (шинэ бичлэгт л) одоогийнхоос
өөр бол анхааруулга, meta-д `resume_version_mismatch`; `T2S_RESUME_STRICT=1` бол зогсооно (`--overwrite`/`--tag`).
Модуль: `eval/runner.py` (`code_digest`, `version_mismatch`, `strict_resume`), тест `tests/test_resume_version.py`.

## 2026-10-31 засвар (сургалт ба BIRD-ийн review: L1, L2, L7, L9, L10, H3)

Одоо байгаа өгөгдөл, adapter хөндөгдөөгүй — **дараагийн** ажиллуулалтад нөлөөлнө. Тест: `tests/test_training_review_fixes.py`.

- **Шинэ сонголт.** `cot --tool` / `--pivot` (L7) нь `sample`-тай ижил: tool-той sampling-ийн stats ба гаргалтын нэр `__tool`
  (`<model>__rag__tool__<source>__cot.jsonl` → `formats.collect_samples(tool=True)` цуглуулна) — `sample --tool` хийсэн бол
  `cot --tool`. `synth --no-embed` (L1) — загварын давхардлын шүүлтийг embedding-гүй (`dedup --no-embed`-тэй ижил).
- **L1 — C3-ийн загвар.** `synth` нь `dedup`-ийн human.jsonl-ээс хасах жишээг (human.jsonl = `dedup`-ийн дараах
  `knowledge/examples.jsonl`; `dedup_against_eval`, ижил босго ба embedding-ийн сонголт) загвар болгохгүй (stats-д
  `templates_excluded`); бусад загварын хувилбар ба эрэмбэ өмнөхтэй яг ижил. Локалд (embedding-гүй, тэмдэгтийн 3-gram)
  human-CX15 нь dev D038-тай ойролцоо давхардал (0.814 ≥ 0.8) гэж тэмдэглэгдсэн.
- **L1 — индекс.** Retrieval-тэй prompt-ын (rag/h4s) sample/cot/GRPO нь `meta.json`-д `include_dev: true` эсвэл
  `examples.json`-д dev/test-ийн id агуулсан индексийг татгалзана (`sampling.check_training_index`, ValueError; жишээ нь
  `build/index_plus_dev`). Dev-гүй индекс өгнө (`build/index`, `build/index_plus`; `--index-dir` / жорын `index_dir`).
  plain (A-шилдэг) prompt индекс уншдаггүй тул шалгахгүй.
- **L2 — давтагдах чадвар.** Хүсэлт бүрийн seed детерминист: sha256(item_id|variant|free/hint|дуудлагын дугаар)-ийн 31 бит
  (PYTHONHASHSEED, thread-ийн эрэмбээс үл хамаарна; sqrl — траектор бүрт seed + k); sample-ийн бичлэг бүрт `seed`
  хадгалагдана. GRPO stats файлуудыг эрэмбэлсэн дарааллаар уншина. `t2s_meta.json`-д `model_revision` (HF commit; SFT ба
  GRPO), SFT-д мөн `sampling` (training.yaml-ийн sampling ба cot тохиргоо + seed-ийн дүрэм).
- **L9 — GRPO-ийн жор.** `grpo_params`: `grpo_defaults`-ийн дээр жорын түвшний утгыг дарна (зөвхөн grpo_defaults-д байгаа
  түлхүүр; reward шиг dict нэг түвшинд нийлнэ). Өмнө жорын утга чимээгүй үл тоомсорлогддог байв; одоогийн c6/c7/d4/f4-д
  ийм түлхүүр алга — үр дүн өөрчлөгдөхгүй.
- **L10 — зөвийн шалгалт.** `sampling.pg_correct` (C1/C2-ийн шүүлт, GRPO-ийн reward) үнэлгээний `_match`-тай ижил харьцуулна:
  мөрийн `order_matters` (`TrainItem.order_matters` = `extra.order_matters`: жишээний сан, түүний C3 хувилбар, synth_own;
  өмнө үргэлж дараалалгүй), код↔нэрийн map (`compare.build_code_maps`), cfg-ийн хүлцэл (`float_tolerance`,
  `relative_tolerance`).
- **H3 — BIRD-ийн литерал маск.** `bird.data._protect` нь нэг удаагийн regex солилт, зөвхөн бүтэн токен (үгийн хил; 1
  тэмдэгт ба 1–2 оронтой тоо — зөвхөн бие даасан токен бол), дугаар нь текст дэх анхны байрлалаар (PYTHONHASHSEED-ээс үл
  хамаарна). Өмнө нь богино литерал өөр үгийн дотор ('F' → "Find" → "[V2]ind") болон өмнөх placeholder-ийн дотор ('1' →
  "[V1]" → "[V[V2]]") солигддог байв. `_restore` нь бүх placeholder сэргээгдэж, танигдаагүй placeholder үлдээгүй үед л ok.
  Сургалтын `translate` мөр бүрт `placeholders_ok` бичнэ; `sample` нь `placeholders_ok=False` мөрийг хасаж тоолно (лог,
  үр дүнгийн `dropped_placeholders`), `cot` ч хасна. F1-ийн `load_bird_mn` хянагдаагүй ийм мөрийг хасаж, тоог `meta.json`-ийн
  `eval_set.dropped_placeholders`-д бичнэ; `bird_mn_review.csv`-д `placeholders_ok` багана («0» — эхэлж засах мөр).
  **Хуучин маскаар үүсгэсэн `data/train/bird_mn.jsonl`**-д энэ талбар алга (сайн гэж тооцогдоно) бөгөөд эвдэрсэн мөр нь
  илрэхгүй байж болно — дараагийн C бүлгийн build-ээс өмнө дахин орчуулна (`translate` нь байгаа мөрийг алгасдаг тул хуучин
  файлыг хойш тавьж).
