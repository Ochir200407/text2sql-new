# Баримт бичгийн жагсаалт (docs/)

Төслийн бүх баримтыг зориулалтаар нь бүлэглэв. **Төлөв** багана: «одоогийн» = 2026-12-04-ний байдлыг тусгасан;
«түүхэн» = тухайн өдрийн шийдвэр, төлөвлөгөө, дүнгийн бүртгэл (тоо нь хуучирсан байж болно, засахгүй).

Тоо зөрвөл **`RESULTS_FINAL.md`** ба **`WORKLOG.md`** зөв.

## 1. Эхлээд унших

| Баримт | Агуулга | Төлөв |
|---|---|---|
| [RESULTS_FINAL.md](RESULTS_FINAL.md) | Эцсийн тоонуудын нэгтгэл: үнэлгээний сангууд, бие даасан дүн (fresh2 56.6%, fresh3 57.6%), хөгжүүлэлтийн дүн, сургасан загварууд, орчуулагч M2, харьцуулах загвар sqrl-9b, юу ажилласан/ажиллаагүй | одоогийн |
| [SYSTEM_JOURNEY.md](SYSTEM_JOURNEY.md) | Системийн хөгжлийн түүх алхам алхмаар: суурь 2.3% → эцсийн систем | одоогийн |
| [WORKLOG.md](WORKLOG.md) | Он цагийн дараалсан ажлын бүртгэл (бүх шийдвэр, Kaggle-ийн хувилбар, тоо) | одоогийн |
| `../report_diplom/Text2SQL_diplom_tailan.pdf` | Дипломын тайлан (93 хуудас, 2026-12-04; `report_diplom/build.sh`-ээр `out/main.pdf` болгон угсарч хуулна) | одоогийн |
| `../report_diplom/Text2SQL_hamgaalalt_v5.pptx` | Хамгаалалтын слайд (`build_pptx_v5.py`-оор v4-өөс угсардаг; тайлантай нийцүүлсэн 2026-11-30; sqrl-9b-ийн дүн ороогүй). v4 ба түүнээс өмнөх нь хуучирсан | одоогийн |

## 2. Хамгаалалтын бэлтгэл

| Баримт | Агуулга | Төлөв |
|---|---|---|
| [review/09-defense.md](review/09-defense.md) | Комиссын асуух магадлалтай 16 асуулт ба хариулт; тоо бүр тооны дэвтэртэй тулгагдсан; §4 — өмнөх тэмдэглэлд хэлж болохгүй болсон тоо | одоогийн |
| [review/07-demo.md](review/07-demo.md) | Демогийн скрипт, асуултын дараалал, нөөц бичлэг, давтлага | одоогийн |
| [QA_DEFENSE_2.md](QA_DEFENSE_2.md) | Асуулт-хариулт (2026-11-23). Зарим тоо хуучирсан — `review/09-defense.md` §4-ийг үз | хэсэгчлэн хуучирсан |
| [TALK_NOTES_2.md](TALK_NOTES_2.md) | Илтгэлийн текст (слайд v4). Зарим тоо хуучирсан — `review/09-defense.md` §4 | хэсэгчлэн хуучирсан |
| [QA_DEFENSE_1.md](QA_DEFENSE_1.md), [TALK_NOTES_1.md](TALK_NOTES_1.md) | Өмнөх хувилбар (2026-11-01-ний байдал) | хуучирсан |

## 3. Систем ба ашиглалт (гарын авлага)

| Баримт | Агуулга | Төлөв |
|---|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Архитектур: давхарга, урсгал | одоогийн |
| [SERVER.md](SERVER.md) | Сервер дээр суулгах ба ажиллуулах | одоогийн |
| [CLOUD.md](CLOUD.md) | Cloud дээр ажиллуулах: тест — Kaggle/Colab, сургалт — Modal; гараар турших вэб ба sqrl-ийн хэмжилт (Modal, 2026-12) | одоогийн |
| [INGEST.md](INGEST.md) | Kaggle-ийн гаралтыг локал руу оруулах | одоогийн |
| [EVAL.md](EVAL.md) | Үнэлгээ: eval set, хэмжүүр, JSONL талбар, хүлээн авах дүрэм | одоогийн |
| [FRESH_EVAL.md](FRESH_EVAL.md) | fresh, fresh2, fresh3, fresh4 сангийн бүтэц, битүүмжлэх журам, нэг удаагийн хэмжилт | одоогийн |
| [EXPERIMENTS.md](EXPERIMENTS.md) | Туршилт бүрийн гарын авлага (A1–F10, дараа нэмэгдсэн H, I, M, M1s…, M2s8e, S1s8e бүлгүүд) | одоогийн |
| [TRAINING.md](TRAINING.md) | Сургалт: өгөгдөл, rejection sampling, LoRA/QLoRA, d5 → d8, орчуулагч | одоогийн |
| [SYNTH_OWN.md](SYNTH_OWN.md) | Өөрийн схемд онилсон синтетик өгөгдөл үүсгэгч | одоогийн |
| [SECURITY.md](SECURITY.md) | Аюулгүй байдал: SQL guard, read-only role, RLS, audit | одоогийн |
| [AGENT.md](AGENT.md) | Agentic урсгал (G бүлэг) | одоогийн |
| [STUDIO_FEATURES.md](STUDIO_FEATURES.md) | Text2SQL Studio ба асуулт-хариултын хуудасны боломжууд | одоогийн |
| [THESIS_BENCH.md](THESIS_BENCH.md) | Өмнөх систем (text2sql-thesis)-тэй 150 кейс дээр харьцуулах | одоогийн |

## 4. Үр дүн ба шинжилгээ (тухайн үеийн)

| Баримт | Агуулга | Огноо |
|---|---|---|
| [RESULTS_V26.md](RESULTS_V26.md) | Урьдчилан зарласан эцсийн test (M1ens 55.0%) | 10-31 |
| [RESULTS_V26_ingest.md](RESULTS_V26_ingest.md), [RESULTS_V27.md](RESULTS_V27.md), [RESULTS_V28.md](RESULTS_V28.md), [RESULTS_V28_test.md](RESULTS_V28_test.md), [RESULTS_V29.md](RESULTS_V29.md), [RESULTS_V30.md](RESULTS_V30.md) | Kaggle-ийн хувилбар бүрийн автоматаар үүсгэсэн дүнгийн хүснэгт | 11-01 – 11-02 |
| [TEST_ERROR_ANALYSIS.md](TEST_ERROR_ANALYSIS.md) | Test-ийн алдааны шинжилгээ (M1ens) | 11-02 |
| [RESULTS_FRESH.md](RESULTS_FRESH.md) | fresh 400 дээрх анхны дүн (45.8%) | 11-04 |
| [FRESH_ERROR_ANALYSIS.md](FRESH_ERROR_ANALYSIS.md) | fresh дээр яагаад унасан — алдааны ангилал | 11-03 |
| [D8_ERROR_ANALYSIS.md](D8_ERROR_ANALYSIS.md) | d8: зөв хувилбар огт үүсээгүй 100 асуултын шалтгаан (орчуулга 36, сургалтаар засагдах 61) ба цаашдын хөшүүрэг | 11-24 |
| [MT_M2_PLAN.md](MT_M2_PLAN.md) | Орчуулагч M2: M1-ийн алдааны шалгалт (900 асуулт, 7.7% утга солигдсон), MT v3 өгөгдөл, урьдчилан бүртгэсэн дүрэм; D1, D2 биелсэн (430/600, p = 0.61), fresh4-ийн дүн хүлээгдэж байна | 11-24 – 11-26 |
| [RESULTS_ADJUDICATED.md](RESULTS_ADJUDICATED.md) | Тестийн буруу хариултын дахин шүүлт | 11-06 |
| [TRAIN_FAIL_ANALYSIS.md](TRAIN_FAIL_ANALYSIS.md) | Sampling-д нэг ч зөв хувилбаргүй сургалтын асуултын шинжилгээ | 11-06 |
| [SQL_QUALITY_AND_GAP.md](SQL_QUALITY_AND_GAP.md) | SQL-ийн чанарын харьцуулалт, 70%-ийн тооцоо | 10-29 |
| [ADAPTIVE_SAMPLING.md](ADAPTIVE_SAMPLING.md) | Эрт зогсох self-consistency-ийн офлайн симуляци | 10-31 |

## 5. Төлөвлөгөө ба судалгаа (түүхэн)

| Баримт | Агуулга | Огноо |
|---|---|---|
| [ACCURACY_PLAN.md](ACCURACY_PLAN.md) | Нарийвчлалыг өсгөх судалгаа, дараалал, урьдчилан бүртгэлүүд | 10-28 – 11-02 |
| [IMPROVE_40_PLAN.md](IMPROVE_40_PLAN.md), [IMPROVE_80_PLAN.md](IMPROVE_80_PLAN.md) | dev дээр 40%, 80% руу хүрэх төлөвлөгөө ба явц | 10-31 |
| [MT_INVARIANT_PLAN.md](MT_INVARIANT_PLAN.md) | Орчуулгын загвар ба «тогтмол мэдлэг»-ийн төлөвлөгөө | 10-31 |
| [PROBE_PLAN.md](PROBE_PLAN.md) | Hidden-state дээрх татгалзлын ангилагчийн төлөвлөгөө | 11-01 |
| [TRAIN_OWN.md](TRAIN_OWN.md) | Өөрийн DB-ийн өгөгдлөөр сургах (d5) төлөвлөгөө — биелсэн | 11-03 |
| [RESEARCH_NEXT.md](RESEARCH_NEXT.md), [RESEARCH_TECH_2.md](RESEARCH_TECH_2.md) | 60% → 70%, 50.5% → 70%: дараагийн алхмын судалгаа | 10-29 – 10-30 |
| [FINETUNE_LIT_REVIEW.md](FINETUNE_LIT_REVIEW.md) | Fine-tune-ийн 4 өгүүллийн уншлага | 10-31 |
| [STUDIO_NEXT.md](STUDIO_NEXT.md) | Studio-ийн дараагийн 7 боломж | 10-31 |
| [research/](research/) | R1–R8 сэдэвчилсэн судалгаа (орчуулга, Kaggle дээрх сургалт, үнэлгээ, аюулгүй байдал, schema linking, алдаа, inference, дараагийн хөшүүрэг) ба `SYNTHESIS.md` | 10-30 – 11-11 |
| `research_refs.bib` | Судалгааны эх сурвалжийн BibTeX | — |

## 6. Хяналтын тайлан (review/)

### 6.1 Урьдчилсан хамгаалалтын хяналт (2026-11-26 – 12-04, branch `review/predefense`)

Журам — төслийн үндсэн хавтасны `claude_check.md` (git-д ороогүй). Эхлэх цэг — `REPORT.md` §6 ба `TASKS.md`.

| Баримт | Агуулга |
|---|---|
| [review/REPORT.md](review/REPORT.md) | Нэгтгэсэн тайлан: 9 шалгалтын олдвор, бэлэн байдлын үнэлгээ; §6 — эцсийн төлөв |
| [review/PLAN.md](review/PLAN.md), [review/TASKS.md](review/TASKS.md), [review/DECISIONS.md](review/DECISIONS.md) | Засварын төлөвлөгөө (Task 0–21), даалгаврын жагсаалт (үлдсэн нь эзэмшигчийнх), эзэмшигчийн шийдвэр D1–D8 |
| [review/00-number-ledger.md](review/00-number-ledger.md) | Тайлангийн тоо бүрийг `results/runs`-тай тулгасан дэвтэр (634 мөр) |
| `review/01-consistency.md` … `review/06-security.md` | Шалгалтууд: тууштай байдал, өгүүлэмж, статистик, ишлэл, давтагдах байдал (05 — HF нөөцлөлийн командууд), аюулгүй байдал |
| [review/07-demo.md](review/07-demo.md), [review/09-defense.md](review/09-defense.md) | Демо ба хамгаалалтын асуулт-хариулт |
| `review/08-human-check.html`, `.md` | Хүний шалгалтын маягт (2 үнэлэгч бөглөнө, T16) |
| [review/10-style-guide.md](review/10-style-guide.md) | Тайлангийн хэв маягийн засварын заавар; §5 — эзэмшигч өөрийн үгээр засах 7 газар |
| [review/11-domain-knowledge.md](review/11-domain-knowledge.md) | ББСБ-ийн дүрмийг Arctic-д сургах сонголтын судалгаа (зөвлөмж: жинд оруулахгүй) |
| [review/12-sqrl-compare.md](review/12-sqrl-compare.md) | Харьцуулах загвар sqrl-9b: урьдчилсан бүртгэл, явц, дүн, зардал |
| `review/diffs/` | Тайланд оруулсан `.tex` засвар бүрийн diff (T03–T18, F1–F6) |
| `review/tools/` | Шалгагчид: `ledger_check.py` (тооны дэвтэр, хуучирсан томьёолол, run snapshot), `style_check.py` (хэв маягийн засварын хамгаалалт), `mcn.py` (exact McNemar), `overall_from_summary.py` (summary-аас «нийт зөв»), `agreement.py` (хүний шалгалт) |

### 6.2 Өмнөх шалгалтууд

| Баримт | Агуулга |
|---|---|
| [review/FULL_REVIEW_2026-11-12.md](review/FULL_REVIEW_2026-11-12.md) | Бүрэн шалгалт (11-12): код, скрипт, сургалтын өгөгдөл, диплом, слайд |
| [review/REVIEW_2026-10-31.md](review/REVIEW_2026-10-31.md), [review/FULL_REVIEW_2026-10-30.md](review/FULL_REVIEW_2026-10-30.md) | Өмнөх бүрэн шалгалтууд |
| [review/PAPER_REVIEW_2026-10-16.md](review/PAPER_REVIEW_2026-10-16.md) | Тайлангийн бие даасан хяналт |
| `review/TESTER_REPORT_*.md`, `review/TESTER_FIXES*.md` | Tester агентын тайлан ба засварын бүртгэл (10-15, 10-16) |
| [review/evalset/REVIEW_LOG.md](review/evalset/REVIEW_LOG.md) | Eval set-ийн хоёр дахь бие даасан шалгалт |

## 7. Заавар ба өгөгдөл бичих brief

| Баримт | Агуулга |
|---|---|
| [guide/GUIDE.md](guide/GUIDE.md) | Бүтээх заавар (төслийн үндсэн шаардлага) |
| [guide/EXPERIMENT_PLAN.md](guide/EXPERIMENT_PLAN.md) | Туршилтын төлөвлөгөө (A1–F10) |
| [mt_authoring/](mt_authoring/) | Орчуулагчийн сургалтын өгөгдөл (санхүүгийн хэллэгийн хос) бичих ба хянах заавар; v3 (M2) — `BRIEF_V3.md`, `BRIEF_V3_REVIEW.md` |

## Мөрдөх дүрэм

- **Нэг эх сурвалж.** Эцсийн тоог зөвхөн `RESULTS_FINAL.md`-д шинэчилнэ; бусад баримт түүнийг заана.
- **Түүхэн баримтыг зөөхгүй, засахгүй.** Код, тест, скриптийн тайлбар тэдгээрийн замыг (`docs/ACCURACY_PLAN.md` г.м.) заадаг.
- **Шинэ ажил бүрийг `WORKLOG.md`-д** огноотой гарчгаар нэмнэ.
- **fresh2, fresh3 ашиглагдсан.** Дахин хэмжихгүй, асуултын текстийг нь нээхгүй; дараагийн сайжруулалтыг шинэ битүүмжилсэн сан дээр хэмжинэ.
  Цорын ганц үл хамаарах зүйл — харьцуулах загвар sqrl-9b (2026-12-03, эзэмшигчийн шийдвэр; `FRESH_EVAL.md`). fresh4-ийн текстийг ч нээхгүй.
- **Тайлангийн тоог өөрчилбөл** `review/tools/ledger_check.py`-г ажиллуулж, `review/00-number-ledger.md`-тэй тулгана.
