# Туршилт бүрийн гарын авлага (A1–F10)

> **2026-11-23-ны байдлаар одоогийн.** Эцсийн тоо — `docs/RESULTS_FINAL.md` (зөрвөл тэр баримт ба `docs/WORKLOG.md` зөв).

Бүх ID нь `config/experiments.yaml`-д тодорхойлогдсон. Команд нь
`t2s eval --run <ID> --model <arctic-r1-7b|sqrl-9b> [--variants mn,latin,en] [--split dev|test|fresh]`. vLLM тухайн загвараар
асаалттай байна (`scripts/server/serve_model.sh`). `results/REPORT.md` нь ID бүрийг `base`-тай нь McNemar-аар
харьцуулна.

Нэмэлтээр `--set key=value` (RunOptions-ийн талбар; давтагдана) ба `--var name=value` (experiments.yaml-ийн `vars`, жишээ нь
`best_a=A7`). 2026-10-31-ээс `resolve_run` нь үл мэдэгдэх `--set` түлхүүр (мөн experiments.yaml/flows.yaml-ийн), үл мэдэгдэх
`--var` нэр, enum-ийн зөвшөөрөгдөөгүй утга, bool сонголтын true/false биш утга (жишээ нь `--set intent_check=1`)-д **алдаа**
(ValueError) өгч зогсооно; `=`-гүй `--set`/`--var` ч алдаа. Өмнө нь чимээгүй алгасагддаг байв — үсгийн алдаатай `--set` нь
суурь run-ийн файлыг (ижил hash) үргэлжлүүлж, хувилбар гэж мэдээлэгдэж болзошгүй байсан.

## A — суурь загвар, шууд

| ID | Тохиргоо | Тэмдэглэл |
|---|---|---|
| A1 | Кирилл асуулт, тайлбаргүй түүхий DDL, загварын өөрийн протокол (SQLite гэж хэлнэ), гүйцэтгэл PostgreSQL дээр | `--variants mn,latin,en,mixed` гэвэл A2 (en), A3 (latin) нь A1-ийн хувилбарууд болж тайланд автоматаар орно |
| A2 / A3 | Англи / латин хувилбар | Хэлний зөрүү = A2 − A1; галигийн зөрүү = A1 − A3 |
| A4 | Асуултыг англи руу орчуулах, утгыг placeholder-оор хамгаалах | Урьдчилан: `t2s translate --split all` (qwen3.5-9b асаалттай) |
| A5 | sqrl, DB судлах алхамгүй (max_steps = 0) | Зөвхөн sqrl |
| A6 | Зорилтот dialect-ийг (PostgreSQL) prompt-д заана | |
| A7 | SQLite-аар үүсгээд sqlglot-оор хөрвүүлнэ | SQLite-ийн огнооны функц (date('now', …), julianday)-ыг нэмэлт дүрмээр хөрвүүлнэ |

A бүлгийн дараа A1/A6/A7-ийн шилдгийг `vars.best_a`-д бичнэ. B, C, F5, F7 нь түүн дээр суурилна.

## B — RAG ба few-shot

| ID | Нэмэлт |
|---|---|
| B1 | Монгол/англи тайлбар, синоним, enum утга (Arctic-д DDL comment, sqrl-д `<schema>`), мөн мэдлэгийн тэмдэглэл (өнөөдрийн огноо, валютын дүрэм). Токен төсөв 13k. B6 нь хоёуланг хасна |
| B2 | Утгын хайлт (кирилл ба галиг түлхүүр, fuzzy), нийт ≤ 16 утга, evidence-д |
| B3 | Бизнесийн нэр томьёо (glossary, каноник SQL), evidence-д |
| B4 | DAIL маягийн 4 few-shot жишээ: утгыг mask хийсэн асуултын төстэй байдлаар (DAIL-ийн урьдчилсан SQL-ийн skeleton алхмыг хийхгүй — нэмэлт LLM дуудлага шаардана; хазайлт) |
| B5 | B1–B4 бүгд |
| B6–B9 | B5-аас нэгийг хасна (тайлбар, утга, нэр томьёо, few-shot) |
| B10 | B5 + schema linking (top-6 хүснэгт + FK хөрш, хүснэгт бүрт ≤ 14 багана) |

## C — зөвхөн fine-tune (docs/TRAINING.md)

| ID | Сургалтын жор |
|---|---|
| C1 | `c1`: rejection sampling SFT |
| C2 | `c2`: + gold-guided CoT |
| C3 | `c3`: + өөрийн DB синтетик + хүний жишээ |
| C4 / C4b | `c4_en30` / `c4_en50`: англи өгөгдөл 30% / 50% |
| C5 | `c5_r64`: LoRA rank 64 |
| C6 | `c6`: C-шилдэг + GRPO |
| C7 | `c7`: + англи replay |

Үнэлгээг A-шилдэг prompt-оор (RAG-гүй) хийнэ. SFT-ийн LoRA нь `--lora-modules`-оор, GRPO-ийн нэгтгэсэн жин нь тусдаа
served-model-name-ээр ажиллана (`scripts/server/eval_adapters.sh`).

## D — fine-tune + RAG

| ID | Тохиргоо |
|---|---|
| D1 | C-шилдэг adapter (`vars.best_sft_adapter`) + B5-ийн RAG |
| D2 | `d2`: B5-ийн RAG-тай prompt-оор сургасан (C-ийн гаргалтыг дахин ашиглана) |
| D3 | D2 − few-shot |
| D4 | `d4`: D2 + GRPO |

## E — найдвартай байдал (`vars.best_config` дээр)

| ID | Тохиргоо |
|---|---|
| E1 | Алдааны мессежээр 2 удаа засна (хоосон үр дүнд нэг удаа дахин бодуулна) |
| E2 | 8 хувилбар (загварын sampling: Arctic T = 0.8, sqrl T = 0.7 top_p = 0.95), үр дүнгийн hash-аар санал хураана. Seed 1, 2, 3 (төлөвлөгөө; бодитоор E2–E5-д зөвхөн seed 1 ажилласан) |
| E3 | Санал нэгдлийн босгоор татгалзана. Шинээр ажиллуулахгүй: E2-ийн бичлэгээс гаргана — `t2s derive-abstain --from E2 --to E3 --threshold <t>`. Босгыг dev дээрх E2-ийн муруйгаас (тайлангийн «Санал хураалт» хэсэг) сонгоно |

## F — шинэлэг санаа

| ID | Хэрхэн |
|---|---|
| F1 / F1b | `t2s bird-prepare` → (qwen3.5-9b асаалттай) `t2s bird-translate` → хүн шалгах (`bird-review-export/import`). Дараа нь `eval --run F1,F1b --variants mn,latin,en`. Үнэлгээ SQLite дээр, BIRD-ийн set тэнцүү байдлаар. Үүсмэл dataset-ийн лиценз CC BY-SA 4.0 |
| F2 | B5 + дүрмийн утга тааруулалт (дагавар хасах, галиг → кирилл) — `value_mode: rule` |
| F3 | Сургасан галиг хувиргагч (`value_mode: learned`). Query log хуримтлагдсаны дараа: service-ийг shadow/pilot горимд ажиллуулж feedback цуглуулна → `t2s translit-learn` (audit + feedback-ээс галиг үг ↔ зөвшөөрсөн SQL-ийн кирилл утгын хос → `build/translit_pairs.jsonl`). Хосуудыг Transliterator-т өндөр жинтэй нэмж, тэмдэгтийн n-gram засварын хүснэгтийг шинэ галиг үгэнд хэрэглэнэ. Хосгүй үед F3 нь F2-той ижил |
| F4 | `f4`: C6 + 3 хувилбарын (кирилл, латин, англи) ижил үр дүнд нэмэлт reward. Галигийн зөрүү (A1 − A3) буурсан эсэхийг харна |
| F5 | A-шилдэг + «Restated: …» англи нэг өгүүлбэр (prompt-оор) |
| F6 | `f6`: сургалтын мөрөнд «Restated: …» (C-ийн жор) |
| F7 | `t2s intent --split all` (gemma-4-e4b) → intent JSON-ийг evidence болгоно. A4-тэй харьцуулна (`compare_to: A4`) |
| F8 | `t2s route --split all` (qwen3.5-9b) → KPI-г `knowledge/metrics.yaml`-аар compile хийнэ, бусад нь LLM рүү. Тайланд `routed` бичлэгийн хувь (хамрах хувь) гарна |
| F9a / F9b | Шошгогүй асуултын сан (shadow лог эсвэл синтетик) дээр E2 маягийн run хийнэ → `t2s select-annotations --pool-run <run.jsonl>` → шинжээч gold бичнэ → `t2s index-build --extra-examples build/annotations/f9_disagreement.jsonl --out build/index_f9a` (f9b мөн адил) → `eval --run F9a,F9b`. «100 тэмдэглэгээ тутмын өсөлт» = F9a − B5, F9b − B5 |
| F10 | `f10` adapter (sqrl, search_values tool-той траектор) + `search_values_tool` |

## G — agentic систем (төлөвлөгөөнөөс гадуурх нэмэлт; docs/AGENT.md)

text2sql-thesis-ийн Planner → Writer → Critic санаа. Детерминист tool (гүйцэтгэл, литерал шалгалт) + LLM critic +
засвар (≤ 2). `STAGE=G BEST_A=… BEST_CONFIG=… bash scripts/server/run_plan_l4.sh` (E-ийн дараа).

| ID | Тохиргоо |
|---|---|
| G1 | `best_config` + `agent: true` (tool + critic, `agent_rounds: 2`) |
| G2 | G1 − critic (`agent_critic: false`) |
| G3 | G1 + planner (`agent_plan: true`) |
| G4 | `best_a` + agent (RAG-гүй) |

## Thesis benchmark (docs/THESIS_BENCH.md)

text2sql-thesis-ийн кейс (цахим худалдааны DB) дээр ижил ID-уудыг `--config config/thesis.yaml`-аар ажиллуулж, thesis-ийн
agent системтэй (ижил vLLM дээр дахин ажиллуулсан) ижил шалгуураар харьцуулна:
`STAGE=thesis BEST_A=… BEST_CONFIG=… bash scripts/server/run_plan_l4.sh` → `results/thesis/COMPARE.md`.

## Дараа нэмэгдсэн бүлгүүд (H, I, M, S, J, K, T)

Тохиргоо, тайлбар нь `config/experiments.yaml`-д (`group:`, `desc`), үр дүн `report_diplom/Chapters/Ch6_Results.tex`-д.

| Бүлэг | ID | Агуулга | Дэлгэрэнгүй |
|---|---|---|---|
| E (нэмэлт) | E3c, E4, E4f, E4a, E4ra | E2-ийн хувилбараас GPU-гүй дахин сонголт (тодруулга, шүүлт + дүрэм, abstain v2) | docs/IMPROVE_80_PLAN.md |
| H | H1–H4 | D2 + засвар, татгалзал, орчуулга (H4 = `vars.best_config`) | docs/IMPROVE_40_PLAN.md |
| I | I1–I4, I1r–I3r, I3t, I3t2, I3tr, H4t, WEB | Жишээний сан, орчуулгын маскын засвар, вэб тохиргоо | docs/IMPROVE_80_PLAN.md |
| D (нэмэлт) | H4s, D3s, I3s3, I3s3t, M1s2, M1s3 | D3: богино prompt + өөрийн DB-ийн жишээгээр сургах | docs/IMPROVE_80_PLAN.md |
| D (өөрийн DB-ийн сургалт) | M1s5, M1s5q, M1s5h, M1s6, M1s7, M1s7e, M1s8, M1s8e, M1a5, M1rr5 | d5 → d8 adapter, M1s3-ын prompt; `e` = 8 хувилбар + засвар | доорх дэд хэсэг, docs/TRAINING.md |
| M | M0a, M1a, M1q, M1r, M1e2, M1e4, M1m, M1i4, M1mr, M1me2, M1me4, M1fk | Сургасан орчуулагчийн кэш (MADLAD M0/M1, Qwen) + хослол | docs/MT_INVARIANT_PLAN.md §5.6 |
| S | M1g8, M1ks(f), M1rr, M1ens…, M1cte, M1dec, M1th, M1ip, M1fs, M1alt1/8, M1tc, M1rt, M1vf | Нэр томьёо сонгох, чуулга, хос харьцуулалт, 2-р үүсгэгч, хайлтын засвар | docs/ACCURACY_PLAN.md |
| J | J1, J1r | Нэр томьёо англиар + glossary_plus | docs/IMPROVE_80_PLAN.md |
| K | K1–K3, WEBA | Agentic горим I3t2 / WEB дээр | docs/AGENT.md |
| T | T1, T1n | t2s_inv1 adapter (тогтмол мэдлэг) | docs/MT_INVARIANT_PLAN.md §6.4 |

### Өөрийн DB-ийн сургалтын run-ууд (M1s5 – M1s8e)

Бүгд `group: D`. Prompt нь M1s3-ынхтай ижил: H4s (H4 + schema linking) + жишээний сан `build/index_plus_dev` (I3s3) +
MADLAD M1 орчуулгын кэш (`translation_cache: m1_madlad_improved`). Run-ууд зөвхөн adapter-аар, `e` дагавартай нь мөн
хувилбарын тоо ба засвараар ялгаатай. Adapter-ыг суурьт нэгтгэсэн fp16 жинг vLLM-д `SERVED=d7`, `SERVED=d8` гэх мэт
нэрээр ажиллуулна. Сургалтын шатууд — docs/TRAINING.md «Өөрийн DB-ийн дараалсан сургалт (d5 → d6 → d7 → d8)».

| ID | Adapter | `base` | Хувилбар (`candidates`) | Засвар (`repair_rounds`) | Хэмжсэн | fresh 400 / test 200: нийт зөв (хариулах) |
|---|---|---|---|---|---|---|
| M1s2 | d2 (хяналт) | M1s3 | 1 | 0 | Modal | хариулах 115 / 90 |
| M1s5 | d5 | M1s3 | 1 | 0 | Modal L4 | 158 (134) / 118 (97) |
| M1s6 | d6 (checkpoint-100) | M1s5 | 1 | 0 | Kaggle V34 | 167 (144) / 129 (105) |
| M1s7 | d7 | M1s5 | 1 | 0 | Kaggle V38 | 182 (154) / 120 (100) |
| M1s7e | d7 | M1s7 | 8, `sampling: true` | 2, `repair_on_empty: true` | Kaggle V39 | 193 / 125 |
| M1s8 | d8 | M1s7 | 1 | 0 | — | тусдаа хэмжилт бүртгэгдээгүй |
| M1s8e | d8 | M1s8 | 8, `sampling: true` | 2, `repair_on_empty: true` | Kaggle V50 | 207 / 129 |

- Хүснэгтийн тоо нь run-ийн өөрийн гаралт (reselect-гүй: rules v3 ба хувилбарын шүүлт хэрэглээгүй). M1s7e, M1s8e нь 8
  хувилбараас гүйцэтгэлийн үр дүнгээр санал хурааж сонгодог (E2 / M1e2-той ижил тохиргоо); алдаатай SQL-ийг 2 удаа
  хүртэл засуулна.
- M1s5-ыг Kaggle T4 дээр давтахад fresh 161 (136) гарсан (L4-тэй зөрүү +5/−2, p = 0.45) — төхөөрөмжийн нөлөө бага.
- Туслах run: **M1s5q** (M1s5 + `sql_rules`; test-д +4/−11, p = 0.12 тул эцсийн тохиргоонд оруулаагүй), **M1s5h**
  (MADLAD-ын оронд хүний `question_en` — орчуулгын дээд хязгаарыг хэмжих туршилт, бүтээгдэхүүний тохиргоо биш: fresh
  хариулах 134 → 154, +38/−18, p = 0.010), **M1a5**, **M1rr5** (бүтэн схемтэй M1a / M1rr + d5 — чуулгын гишүүн).
- Ажиллуулах: `t2s eval --run M1s8e --model arctic-r1-7b --split fresh --variants mn --var best_a=A7`; Kaggle дээр
  `scripts/server/run_plan_l4.sh`-ийн `STAGE=d7` (`D7_RUN`) ба `STAGE=d8` (`D8_RUN`) — docs/TRAINING.md.
- Орчуулагч M2-той хувилбар **M2s8e** (M1s8e + `D8_MT=m2`) — docs/MT_M2_PLAN.md, `docs/RESULTS_FINAL.md` §5.3.

### Харьцуулах загвар: S1s8e (sqrl-9b, 2026-12-03)

**S1s8e** = M1s8e-ийн дамжлага (MADLAD M1 орчуулга, RAG, 8 хувилбар, засвар 2), зөвхөн загвар нь `sqrl-9b`, adapter-гүй
(`config/experiments.yaml`). Дараа нь M1s8e-тэй ижил reselect → **S1s8e_v3f**. Kaggle T4 дээр Qwen3.5 асаагүй тул Modal
H100 bf16 дээр `scripts/modal/t2s_cmp.py`-аар test, fresh, fresh2, fresh3-т нэг удаа хэмжсэн (docs/CLOUD.md). Урьдчилан
бүртгэсэн журам ба дүн — `docs/review/12-sqrl-compare.md`; нэгтгэл — `docs/RESULTS_FINAL.md` §6. Эцсийн системийн
тохиргоог үүгээр сонгоогүй.

### Дахин сонголтын дагавар: `_v3`, `_v3f`

`<run>_v3`, `<run>_v3f` нь `config/experiments.yaml`-д бичигдээгүй. Эдгээр нь хадгалсан run-ийн хувилбаруудаас GPU-гүйгээр
дахин сонгосон үр дүнгийн нэр: `t2s reselect --from <run> --to <нэр>` нь `results/runs/<split>/<нэр>/`-д бичнэ.

| Дагавар | Флаг | Агуулга |
|---|---|---|
| `_v3` | `--no-filter --refix afx --kpi-fix --trunc-date --rules v3` | afx refix, kpi_fix, trunc_date, rules v3; хувилбарын шүүлтгүй |
| `_v3f` | `--refix afx --kpi-fix --trunc-date --rules v3` | дээрх бүгд + хувилбарын шүүлт (E4-ийн журам) |

```bash
t2s reselect --from M1s7  --to M1s7_v3   --split fresh --no-filter --refix afx --kpi-fix --trunc-date --rules v3
t2s reselect --from M1s7e --to M1s7e_v3f --split fresh --refix afx --kpi-fix --trunc-date --rules v3
```

- `--refix afx` — хувилбарыг хадгалсан `raw_output`-оос M1afx-ийн 4 засвартай дахин гаргана. Нэг хувилбартай run-д л
  нөлөөлдөг: 8 хувилбартай M1s7e, M1s8e-д 0 өөрчлөлт.
- `--kpi-fix` — хадгалсан хувилбарт KPI / схемийн детерминист засвар (`kpi_fix`).
- `--trunc-date` — гаралтын `DATE_TRUNC`-ийг `DATE` болгож гүйцэтгэнэ.
- `--rules v3` — татгалзал / тодруулгын дүрэм: rules v2 (AUTHORING-ийн 5 ангилал, англи орчуулгыг харна) + босгогүй бүдэг
  үгтэй («өндөр», «их») асуултад тодруулга. Үгсийг fresh-ийн алдааг харж бичсэн тул fresh дээрх ашиг өөдрөг; rules
  v3-гүйгээр M1s7e_v3f 401/600 (66.8%). Битүүмжилсэн fresh3-т хоёрдмол 32 асуултын 3-т л тодруулга асуусан.
- Хувилбарын шүүлт (`--no-filter` өгөөгүй үед) — хоосон, 0, DB-д байхгүй утгатай хувилбарыг санал хураалтаас хасна (E4).
- `STAGE=d7` нь `_v3`-ыг, олон хувилбартай run-д мөн `_v3f`-ийг гаргана; `STAGE=d8` зөвхөн `_v3f`-ийг гаргана (M1s8e_v3
  үүсээгүй). **M1s7e_v3f**-ийг дүнг харахаас өмнө үндсэн хэмжүүр гэж тогтоосон (E4-ийн журам dev дээр тогтсон).

| Нэр | fresh 400 | test 200 | Нийт 600 |
|---|---|---|---|
| M1s5_v3 | 208 | 155 | 363 (60.5%) |
| M1s6_v3 | 218 | 161 | 379 (63.2%) |
| M1s7_v3 | 236 | 161 | 397 (66.2%) |
| M1s7e_v3 | 247 | 165 | 412 (68.7%) |
| **M1s7e_v3f** | 255 | 166 | 421 (70.2%) |
| **M1s8e_v3f** | 262 | 163 | 425 (70.8%) |

Эдгээр нь тааруулсан сан дээрх **өөдрөг** хөгжүүлэлтийн тоо. Бие даасан дүн доорх хэсэгт.

## Үнэлгээний сангууд ба хэмжилтийн дүрэм

| Сан | Хэмжээ | Хариулах / боломжгүй / хоёрдмол | Үүрэг | Төлөв |
|---|---|---|---|---|
| dev | 300 | 224 хариулах, бусад 76 | бүх шийдвэрийг гаргах | нээлттэй (тааруулсан) |
| test | 200 | 151 / 24 / 25 | 2026-11-01 хүртэл урьдчилан зарласан хэмжилт; дараа нь хөгжүүлэлтэд | тааруулсан |
| fresh | 400 | 304 / 48 / 48 | ерөнхийлөлтийн шалгалт; дараа нь хөгжүүлэлтэд | тааруулсан |
| fresh2 | 304 | 232 / 40 / 32 | бие даасан эцсийн хэмжилт №1 (d7, M1s7e_v3f) | **ашиглагдсан** (2026-11-16, нэг удаа) |
| fresh3 | 304 | 232 / 40 / 32 | бие даасан эцсийн хэмжилт №2 (d8, M1s8e_v3f) | **ашиглагдсан** (2026-11-23, нэг удаа) |

Дэлгэрэнгүй — `docs/RESULTS_FINAL.md` §2–3, `docs/FRESH_EVAL.md`.

**Дүрэм.**

1. **dev, test, fresh — хөгжүүлэлтийн сан.** Шийдвэрийг dev дээр гаргана. Test нь 2026-11-01-ээс хойш, fresh нь эхний
   хэмжилтийнхээ дараа алдааны шинжилгээ, засвар, сонголтод ашиглагдсан (rules v3-ын үг, d5 ба d7-ийн өгөгдлийн чиглэл).
   Иймд эдгээр дээрх тоо өөдрөг: fresh + test 70.2% (d7) / 70.8% (d8).
2. **fresh2, fresh3 — битүүмжилсэн, нэг удаагийн сан.** Асуултын текстийг хөгжүүлэлтийн явцад оркестратор уншаагүй,
   зөвхөн нэгтгэсэн тоо гаргасан. Тус бүрийг нэг удаа хэмжсэн: fresh2 дээр M1s7e_v3f 172/304 = **56.6%** (V42), fresh3
   дээр M1s8e_v3f 175/304 = **57.6%** (CI95 51.9–63.0; V51). 68%-ийн зорилтод хүрээгүй.
3. **Хоёулаа одоо ашиглагдсан: дахин хэмжихгүй, тэдгээр дээр өөр тохиргоо туршихгүй.** Дараагийн сайжруулалтыг шинэ
   битүүмжилсэн сан дээр хэмжинэ.
4. **Сургалтын өгөгдөл.** Сургалтын асуулт бүрийг `eval.dataset.heldout_files()` (dev, test, fresh, fresh2, fresh3)-тай
   тулгаж давхардлыг хасна.
5. **Хэмжилтийн бүрэн бүтэн байдал.** Хэмжсэн сангийн sha1, загвар (`served_identity`), код (`code_digest`), prompt,
   DB-ийн хувилбар нь fresh / test-ийг хэмжсэн run-тай ижил эсэхийг эцсийн хэмжилтийн дараа тулгана.

**`scripts/server/run_plan_l4.sh`-ийн хамгаалалт.**

| Хамгаалалт | Stage | Зан төлөв |
|---|---|---|
| `ALLOW_FINAL=1` | d7 | `D7_SPLITS`-д fresh2 байхад заагаагүй бол exit 2. V42-ын дараа (2026-11-16) override-уудаас хассан |
| fresh3 | d7 | хэзээ ч хэмжихгүй (exit 2) |
| fresh2 | d8 | «ашиглагдсан (V42)» — үргэлж exit 2 |
| `F3_FINAL=1` + `D8_EVAL_ONLY=1` | d8 | `D8_SPLITS`-д fresh3 байхад хоёулаа шаардлагатай, эс бөгөөс exit 2 |
| `D8_ADAPTER_SHA256` | d8 | fresh3-т заавал; adapter-ийн sha256 таарахгүй бол exit 2 (`D8_FINAL_BASE=d7` үед `D7_ADAPTER_SHA256`) |
| Нэг удаагийн хамгаалалт (one-shot guard) | d8 | `results/runs/fresh3/`-д `D8_RUN`, `<D8_RUN>_v3f`-ээс өөр run-ийн үр дүн байвал exit 2 |
| `D8_FINAL_BASE=d7` | d8 | fresh3-ыг d7 + M1s7e-ээр хэмжих нөөц зам: `D8_EVAL_ONLY=1`, `D8_RUN=M1s7e`, `D8_SPLITS=fresh3` шаардана |
| Орчуулгын хамралт | d7, d8 | сангийн MADLAD орчуулга дутуу бол M1 adapter-аар орчуулна; тэгээд ч дутуу бол exit 2 |
| Бүрэн run | d7, d8 | дутуу run дээр reselect хийхгүй; eval / reselect-ийн алдаа exit 3 |
| `KO_UNTIL` | бүгд | override-ын хугацаа дууссан бол exit 2 |

- Нэг удаагийн хамгаалалт тасарсан ижил run-ийг үргэлжлүүлэхийг зөвшөөрнө. Зөвхөн сэргээсэн `t2s_results` архивыг хардаг
  тул өмнөх сессийн Output-ыг input-д үлдээнэ.
- Битүүмжилсэн санг орчуулах (`scripts/mt/m0_translate.py --split fresh3`) ба ангилах (`t2s triage`) командууд
  `--final-test`-гүйгээр ажиллахгүй. Лог асуултын текстийг хэвлэхгүй (зөвхөн тоо, id).
- Хэмжилтийн дараа: `config/kaggle_overrides.env`-д `F3_FINAL`, `D8_SPLITS`-ийг идэвхгүй болгосон (2026-11-23);
  `config/kaggle_overrides_d7f2.env`, `kaggle_overrides_f3final_d8.env`, `kaggle_overrides_f3final_d7.env` нь түүхэн
  бичлэг — дахин ажиллуулахгүй.

**Урьдчилан бүртгэсэн d7 ↔ d8 дүрэм** (2026-11-20, V50-ийн fresh/test-ийн дүн гарахаас өмнө `docs/WORKLOG.md`-д бүртгэсэн; тэр үед fresh-ийн эхний 100
асуултын түүхий тоо л харагдаж байсан — d8 63, d7 60).

- M1s8e_v3f ба M1s7e_v3f-ийн fresh (400) + test (200) нийт зөвийг харьцуулна. M1s8e_v3f ≥ 421/600 (M1s7e_v3f: 255 + 166)
  бол fresh3-ыг **d8 + M1s8e**-ээр, эс бөгөөс **d7 + M1s7e**-ээр нэг удаа хэмжинэ. Тэнцвэл d8.
- fresh3-ийн дүнг харсны дараа өөр зам, өөр тохиргоо хэмжихгүй.
- Дүн: M1s8e_v3f 425 ≥ 421 → fresh3-ыг d8-аар хэмжсэн (V51, `config/kaggle_overrides_f3final_d8.env`). d7-ийн нөөц зам
  (`kaggle_overrides_f3final_d7.env`) ашиглагдаагүй.
- Харьцуулалтын тэмдэглэл: M1s7e (V39) `WORKERS=4`, timeout 1200 с; M1s8e (V50) `WORKERS=8`, timeout 600 с. Timeout ба
  алдааны тоонд ялгаа гараагүй.

## Test (200)

Анхны дүрэм: бүлэг бүрийн эцэст шилдэг тохиргоог `--split test --variants mn,latin,en`-ээр нэг удаа ажиллуулна; шийдвэрийг
зөвхөн dev дээр гаргана. Энэ дүрэм урьдчилан зарласан M1ens-ийн хэмжилт (2026-11-01) хүртэл мөрдөгдсөн. Түүнээс хойш
test-ийн алдааг шинжилж засвар, сонголт хийсэн тул дараагийн тоо **өөдрөг**.

Эцсийн тоо (`docs/RESULTS_FINAL.md` §4.1) — нийт зөв (хариулах боломжтой EX):

| Тохиргоо | Тайлбар | Test | Тэмдэглэл |
|---|---|---|---|
| D2 | нэмэлт сургалттай суурь + RAG | 21.0% (24.5%) | |
| H4 | + орчуулга, засвар | 34.0% (31.8%) | |
| E4 | + 8 хувилбарын санал хураалт, дүрэм | 45.0% (42.4%) | |
| M1a | + сургасан орчуулагч (MADLAD M1) | 50.5% (53.6%) | орчуулагчийн өгөгдлийн leakage-ийн анхааруулга (docs/TRAINING.md) |
| **M1ens** | 5 тохиргооны чуулга | **55.0% (59.6%)** | 2026-11-01-нд урьдчилан зарласан, нэг удаа хэмжсэн |
| M1ensfxv2lk | + dev / test-ийн алдаанаас гаргасан засварууд | 78.0% | **өөдрөг** |
| M1s7e_v3f | d7 + 8 хувилбар + шүүлт + rules v3 | 83.0% (78.8%) | **өөдрөг** |
| M1s8e_v3f | d8, бусад нь ижил | 81.5% (76.8%) | **өөдрөг** |

- Өөдрөг нь сүүлийн гурав: M1ensfxv2lk, M1s7e_v3f, M1s8e_v3f — test-ийн алдааг харсны дараах засвар, сонголтын дүн.
- Test дээр d5–d8 сургалтын ахиц ажиглагдаагүй (d7 → d8, `_v3f`: 166 → 163, +4/−7, p = 0.55).
- Эцсийн тохиргоонуудыг зөвхөн `--variants mn`-ээр хэмжсэн; латин (галиг) асуултыг эцсийн тохиргоонд тусад нь хэмжээгүй.
- Шинэ асуулт дээрх бие даасан нарийвчлал 57 орчим хувь (fresh2 56.6%, fresh3 57.6%); 68%-ийн зорилтод хүрээгүй.
