# Баримт бичгийн жагсаалт (docs/)

Төслийн бүх баримтыг зориулалтаар нь бүлэглэв. **Төлөв** багана: «одоогийн» = 2026-11-23-ны эцсийн байдлыг тусгасан;
«түүхэн» = тухайн өдрийн шийдвэр, төлөвлөгөө, дүнгийн бүртгэл (тоо нь хуучирсан байж болно, засахгүй).

Тоо зөрвөл **`RESULTS_FINAL.md`** ба **`WORKLOG.md`** зөв.

## 1. Эхлээд унших

| Баримт | Агуулга | Төлөв |
|---|---|---|
| [RESULTS_FINAL.md](RESULTS_FINAL.md) | Эцсийн тоонуудын нэгтгэл: үнэлгээний сангууд, бие даасан дүн (fresh2 56.6%, fresh3 57.6%), хөгжүүлэлтийн дүн, сургасан загварууд, юу ажилласан/ажиллаагүй | одоогийн |
| [SYSTEM_JOURNEY.md](SYSTEM_JOURNEY.md) | Системийн хөгжлийн түүх алхам алхмаар: суурь 2.3% → эцсийн систем | одоогийн |
| [WORKLOG.md](WORKLOG.md) | Он цагийн дараалсан ажлын бүртгэл (бүх шийдвэр, Kaggle-ийн хувилбар, тоо) | одоогийн |
| `../report_diplom/Text2SQL_diplom_tailan.pdf` | Дипломын тайлан (84 хуудас) | одоогийн |
| `../report_diplom/Text2SQL_hamgaalalt_v4.pptx` | Хамгаалалтын слайд (26 слайд; `build_pptx_v4.py`-оор v3-аас угсардаг) | одоогийн |

## 2. Хамгаалалтын бэлтгэл

| Баримт | Агуулга | Төлөв |
|---|---|---|
| [QA_DEFENSE_2.md](QA_DEFENSE_2.md) | Багш нараас асууж магадгүй асуулт ба хариулт (finetune-ий шалгуур, 68%-ийн зорилт, эцсийн тоонууд) | одоогийн |
| [TALK_NOTES_2.md](TALK_NOTES_2.md) | Илтгэлийн текст: 60 секундын хураангуй, слайд бүрийн яриа (слайд v4) | одоогийн |
| [QA_DEFENSE_1.md](QA_DEFENSE_1.md), [TALK_NOTES_1.md](TALK_NOTES_1.md) | Өмнөх хувилбар (2026-11-01-ний байдал) | хуучирсан |

## 3. Систем ба ашиглалт (гарын авлага)

| Баримт | Агуулга | Төлөв |
|---|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Архитектур: давхарга, урсгал | одоогийн |
| [SERVER.md](SERVER.md) | Сервер дээр суулгах ба ажиллуулах | одоогийн |
| [CLOUD.md](CLOUD.md) | Cloud дээр ажиллуулах: тест — Kaggle/Colab, сургалт — Modal | одоогийн |
| [INGEST.md](INGEST.md) | Kaggle-ийн гаралтыг локал руу оруулах | одоогийн |
| [EVAL.md](EVAL.md) | Үнэлгээ: eval set, хэмжүүр, JSONL талбар, хүлээн авах дүрэм | одоогийн |
| [FRESH_EVAL.md](FRESH_EVAL.md) | fresh, fresh2, fresh3 сангийн бүтэц, битүүмжлэх журам, нэг удаагийн хэмжилт | одоогийн |
| [EXPERIMENTS.md](EXPERIMENTS.md) | Туршилт бүрийн гарын авлага (A1–F10, дараа нэмэгдсэн H, I, M, M1s… бүлгүүд) | одоогийн |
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
| [MT_M2_PLAN.md](MT_M2_PLAN.md) | Орчуулагч M2: M1-ийн алдааны шалгалт (900 асуулт, 7.7% утга солигдсон), MT v3 өгөгдөл, урьдчилан бүртгэсэн шийдвэрийн дүрэм | 11-24 |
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

| Баримт | Агуулга |
|---|---|
| [review/FULL_REVIEW_2026-11-12.md](review/FULL_REVIEW_2026-11-12.md) | Хамгийн сүүлийн бүрэн шалгалт: код, скрипт, сургалтын өгөгдөл, диплом, слайд |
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
