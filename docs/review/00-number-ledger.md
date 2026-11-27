# 0-р үе шат: Тооны дэвтэр (number ledger)

> **Огноо:** 2026-11-26 · **Branch:** `review/predefense`
> **Хамрах хүрээ:** `report_diplom/` — Хураангуй, Төлөвлөгөө, Оршил, 1–6-р бүлэг, Дүгнэлт, Хавсралт А–Г (текст, хүснэгт, зургийн координат)
> **Эх сурвалж:** `results/runs/` (dev, test, fresh, fresh2, fresh3 — 114 хавтас, 122 JSONL)
> **Мөрдсөн дүрэм:** туршилт, GPU, шинэ үнэлгээ ажиллуулаагүй; `.tex` файлд хүрээгүй; fresh2/fresh3-ийн асуултын текстийг уншаагүй, хэвлээгүй.

## 1. Товч дүн

| Хэсэг | Мөр | ✅ таарсан | ❌ зөрсөн | ⚠ локалд байхгүй | Бусад |
|---|---|---|---|---|---|
| A. Хураангуй, Төлөвлөгөө, Оршил, Дүгнэлт, 1-р бүлэг | 94 | 52 | 7 | 32 | 3 зорилт/босго |
| B. 2–4-р бүлэг | 110 | 47 | 6 | 57 | — |
| C. 6-р бүлэг, мөр 1–340 | 173 | 96 | 3 | 74 | — |
| D. 6-р бүлэг, мөр 341–672 | 141 | 89 | 4 | 48 | — |
| E. 5-р бүлэг, 6-р бүлэг 673–846, Хавсралт | 116 | 63 | 12 | 41 | — |
| **Нийт** | **634** | **347** | **32** | **252** | 3 |

Шалгасан тусдаа тоо ≈ 2 660 (хүснэгтийн нэг мөрийг дэвтрийн нэг мөрөөр бүртгэсэн).

- **Гол тоонууд бүгд давтагдсан.** fresh2 56.6% (172/304), fresh3 57.6% (175/304), урьдчилан бүртгэсэн test 55.0%
  (M1ens, 110/200), хөгжүүлэлтийн fresh+test 70.2% (421/600), test 83.0% (M1s7e_v3f, 166/200) — бүгд **нийт зөв**.
  Хариулах боломжтой EX нь fresh2 дээр 53.9% (125/232), fresh3 дээр 56.9% (132/232). Шалгах боломжтой бүх итгэх завсар
  тайланд бичсэнчлэн Wilson-ы аргаар зөв тооцоологдсон (summary.json дахь bootstrap CI биш).
- **❌ 32 мөр = 19 ялгаатай асуудал** (§3): өндөр ач холбогдолтой 4, дунд 11, бага 4. Ихэнх нь хуучирсан тоолол,
  бөөрөнхийлөлт, шошгоны алдаа; гол дүнг өөрчлөх зөрүү олдсонгүй.
- **⚠ 252 мөр** (§4): (а) Vast A100 үеийн run-ууд огт байхгүй, (б) эцсийн `t2s_results.zip`-д ороогүй Kaggle run-ууд,
  (в) хадгалагдаагүй GPU-гүй дахин сонголтууд, (г) `results/runs`-аас гадуурх гаралт (MT, сургалтын лог, шинжилгээний
  скрипт, DB-ийн тоо). C, D хэсгийн ⚠ мөрүүдийг дотоод уялдаагаар (тоо ↔ %, нийлбэр, +/− ↔ p) шалгахад зөрчил илрээгүй.
- **Таны урьдчилсан таамаглалын засвар:** M1 гэр бүлийн асуулт бүрийн JSONL ба M1a-ийн test гаралт локалд **бий**
  (dev/test-ийн M1a, M1ks, M1rr, M1g8, M1m, M1r, M1ens, M1ensr… бүтэн SQL-тэй). Тайлангийн Ch6:284–287 дахь «локал
  руу татаагүй» гэсэн өгүүлбэр хуучирсан. M1a-аас зөвхөн `fresh/M1a` дутуу (JSONL хоосон, 0 байт).

## 2. Арга зүй

- **Унших:** run бүрийн JSONL-ийг зөвхөн оноо/ангиллын талбараар (question_id, category, status, correct, difficulty,
  domain, latency_ms …) уншиж, асуулт, SQL, raw_output-ыг шууд хаясан. fresh2/fresh3 дээр `family` талбарыг ч хассан.
  Битүүмжилсэн сангийн нэгтгэлийг зөвхөн эдгээр скриптээр (recompute.py, mcn.py, D хэсгийн d_sealed.py), зөвхөн
  нэгтгэсэн тоо хэвлэж авсан.
- **Хэрэгсэл:** `duckdb-skills` энэ сесст суугаагүй, `duckdb` Python багц ч алга тул ижил ажлыг stdlib Python-оор хийв:
  - `docs/review/tools/recompute.py` — бүх run-ийн хэмжүүр (нийт зөв, хариулах EX, Wilson ба bootstrap CI, ангилал,
    хүндрэл/домэйн, хугацаа, meta).
  - `docs/review/tools/mcn.py` — хос асуулт дээрх exact McNemar (хариулах / нийт).
  - Дахин ажиллуулах: `python -I -X utf8 docs/review/tools/recompute.py results/runs <гаралтын_хавтас>`;
    `python -I -X utf8 docs/review/tools/mcn.py <A.jsonl> <B.jsonl>` (B = шинэ тохиргоо).
- **Хэрэгслийн баталгаа:** tab:dev-full ба tab:test-ийн 8 мөр, McNemar-ын 3 тэмдэглэл (жишээ нь M1a → M1afx
  +11/−0, p = 9.8·10⁻⁴) яг давтагдсан. JSONL-ийн `correct` талбар бүх 121 файлд «нийт зөв»-тэй тэнцүү,
  summary.json-ийн EX бүх файлд дахин тооцоолсонтой таарсан.
- **Тодорхойлолт:** хариулах боломжтой EX = зөв / хариулах боломжтой асуулт; нийт зөв = хариулах боломжтойн зөв +
  хариулах боломжгүйд татгалзсан/тодруулсан + хоёрдмолд тодруулга асуусан эсвэл зөв тайлбар; CI = Wilson 95%;
  McNemar = exact хоёр талт binomial, (question_id, variant)-аар хосолсон.
- **Төлөв:** ✅ — тайлангийн нарийвчлалаар бөөрөнхийлөхөд таарсан (тоолол яг; p 2 оронтой; Wilson ±0.1);
  ❌ — зөрсөн, эсвэл тайлан доторх зөрчил (хүснэгт ↔ текст); ⚠ — шаардлагатай гаралт локалд алга.
  📚 ном зүйн тоог энд шалгаагүй (4-р шалгалт, `04-citations.md`).
- **Ажлын хуваарь:** тайланг 5 хэсэгт хувааж subagent-ууд зэрэг шалгасан (superpowers:dispatching-parallel-agents).
  ❌ бүрийг зохицуулагч `.tex` ба run-ийн гаралттай дахин тулгаж баталгаажуулав. Нэгдсэн дүрмээр 5 мөрийн төлөвийг
  өөрчилсөн (C-73, C-101, C-171, D-27 → ❌; E-109 → ⚠); тэдгээр мөрөнд «Зохицуулагч» тэмдэглэл бий.

## 3. ❌ Зөрсөн мөрүүд: 19 асуудал (32 мөр)

| # | Ач холбогдол | Асуудал | Тайланд | Дахин тооцоолсон / нотолгоо | Мөр (байршил) |
|---|---|---|---|---|---|
| 1 | Өндөр | «Хамгийн сайн ганц тохиргоо M1a», «гишүүдийн аль нь ч M1a-аас илүү гараагүй» | M1a 101/200 = 50.5% | Тайлангийн өөрийн tab:test-д M1m 102 (51.0%); хариулах M1m, M1ks 82 > M1a 81; dev хариулах M1rr 131, M1ks 130, M1m 129 > 127. Зөвхөн «статистикийн хувьд ялгаагүй (бүх p ≥ 0.14)» гэвэл үнэн | D-27 (Ch6:383), E-62 (Ch6:830–831), A-60 (Дүгнэлт:31–32), A-80 (Дүгнэлт:68), A-84 (Дүгнэлт:80) |
| 2 | Өндөр | tab:bc-group, C3 мөр | 30 (10.0%), хариулах 26 | dev/C3: 29 (9.67%), хариулах 24 (10.7%); results/REPORT.md-д ч 10.7% | B-82 (Ch4:83) |
| 3 | Өндөр | tab:latency, E2 мөр («Kaggle T4×2») | ~175 с/асуулт, dev 300 ≈ 14.6 цаг | Хэмжсэн утга биш: dev/E2 (A100) 13.2 с, 1.1 цаг; T4 дээрх цорын ганц E2 (test) 183.2 с/асуулт | D-41 (Ch6:422) |
| 4 | Өндөр | tab:latency, M1a мөр | ~38 с/асуулт, dev 300 ≈ 3.2 цаг | dev/M1a 26.8 с (2.23 цаг), test/M1a 26.3 с | D-43 (Ch6:424) |
| 5 | Дунд | Нэрлэсэн тохиргооны тоо | 131 (Ch4, Ch5, Дүгнэлт); 118 (Хавсралт Б) | config/experiments.yaml: одоо 134; «131»-ийг бичсэн 7c1740c-д 133; «118»-ыг бичих үед 122. Хоёр тоо хоорондоо ч зөрнө | B-76 (Ch4:68), E-93 (Ch5:194), A-77 (Дүгнэлт:65), E-100 (ХавБ:15) |
| 6 | Дунд | Хураангуй: «28 хүснэгт бүхий PostgreSQL өгөгдлийн сан» | 28 хүснэгт | 28 нь text2sql давхаргын view; суурь DB 171 хүснэгт + 18 view = 189 (Ch3, Оршилд зөв «28 view») | A-1 (Хураангуй:29) |
| 7 | Дунд | tab:knowledge, нэр томьёо | 45 (+52 нэмэлт) | glossary.yaml 45; glossary_plus.yaml нийт 52 = 45 + 7 шинэ → «+7» | B-26 (Ch3:46) |
| 8 | Дунд | Тохируулсан I3tr (2 түлхүүр үггүй) | 90 → 86 | 88 (44.0%): I3tr-ийн санал шүүлт A053, K062-оос татгалзана (ижил result_hash-тай бусад I3t хариултаас I3tr 6/6 ба 1/1-ийг татгалзсан); зөвхөн X052, L057 оноо алдана. E4 86 ✅, M1ensr ≈117 ✅ | C-73 (Ch6:137–138), E-27 (Ch6:736) |
| 9 | Дунд | Тохируулсан M1r | 109–113; «M1a-ийн эдгээр 4 асуултын гаралт локалд алга» | test/M1a локалд бий; шүүлтийг хэрэглэвэл яг 112 (56.0%) — муж зөв, тайлбар хуучирсан | E-28 (Ch6:737), E-37 (Ch6:759–760) |
| 10 | Дунд | 13 «валютын сэжигтэй» gold SQL | «PostgreSQL дээр шалгаагүй (нээлттэй)» | results/g1_currency.json: шалгасан, 13/13 ижил; Ch6:781–782 өөрөө «13/13 ижил» гэдэг — бүлэг доторх зөрчил | E-13 (Ch6:697–700) |
| 11 | Дунд | Prompt-ийн өөрчлөлтөөр эргэх асуулт | хариулах боломжтойн 16–19% | M1ip 24/224 = 10.7%, M1fs 18.3%, M1vf 16.5% → «11–18%» | E-42 (Ch6:775–777) |
| 12 | Дунд | «Илүү JOIN» муж | 17–24% | Тайлангийн өөрийн tab:sql-structure: 13.9–21.0 (C1-гүйгээр 17.2–21.0); 24 гэсэн утга хүснэгтэд алга | C-171 (Ch6:338) |
| 13 | Дунд | fresh2 run-ийн хугацаа | 17 299 с | meta wall_seconds 14 328.6 с (17 299 = notebook V42-ийн нийт хугацаа); fresh3-т run-ийн хугацааг (12 766 с) ашигласан | D-113 (Ch6:587) |
| 14 | Дунд | Тестийн тоо | 509 тест, PostgreSQL-гүй 482 давдаг, 27 нь DB шаарддаг | Статик тоолол: 646 `test_` функц (parametrize-ийг задлахад ≈967), DB тэмдэгтэй 27 ✅ → 509/482 хуучирсан; 5-р шалгалтад pytest-ээр баталгаажуулна | E-75 (Ch5:19) |
| 15 | Дунд | Модулийн тоо | 98 модуль | src/mn_text2sql-д 102 .py (тоог бичих үед, af8066c-д 100); ~24 700 мөр ✅ | E-74 (Ch5:15), E-99 (ХавБ:10) |
| 16 | Бага | RAG prompt-оор нэмж сургасны ахиц (B5 → D2) | +1.4 хувь | Тайлангийн өөрийн тоогоор 43 → 47 / 300 = +1.33 → «+1.3» (1.4 = бөөрөнхийлсөн хувиудын зөрүү) | B-85 (Ch4:103), B-109 (Ch4:165), A-39 (Ch1:194), A-47 (Дүгнэлт:19) |
| 17 | Бага | tab:bc-group, C1/C3-ийн GPU багана | A100 | dev үнэлгээ 2×T4 дээр явсан (build/logs/vllm_arctic-r1-7b_20261017_100647.log, fp16, c1–c3 LoRA). Багана B мөрөнд үнэлгээний, C/D мөрөнд сургалтын GPU-г харуулж байх магадлалтай | B-81 (Ch4:82) |
| 18 | Бага | test M1a → M1ens, нийт p | 0.023 | exact 0.02246 → 0.022 | C-101 (Ch6:190) |
| 19 | Бага | A020 жишээний холбосон хүснэгт | 6 | run-ий linked_tables 9 (дээд 6 + FK-ийн 3 төв хүснэгт) — тодорхойлолтын асуудал | E-81 (Ch5:92) |

## 4. ⚠ Локалд байхгүй гаралт ба сэргээх санал

### 4.1 Бүлэглэл

**(а) Vast A100 үеийн run — локалд огт байхгүй.**
dev: D2, D2 fix, D2 tr, B5 tr, H1, H4, E1, E3c, E4, E5h_w3; test: D2, H4 (200 асуулттай A100 run; локалд зөвхөн
180 асуулттай, meta-гүй `__t4` дахин run бий). Эдгээр нь Kaggle-ийн `t2s_results.zip` гинжинд ороогүй.
→ Vast-ийн диск түр зуурынх тул хувийн нөөц (Drive, хуучин компьютер) байвал хуулна. Олдохгүй бол Хавсралт А-д «A100
үеийн асуулт бүрийн гаралт архивлагдаагүй, зөвхөн нэгтгэсэн тоо бий» гэж тэмдэглэхийг санал болгоно.

**(б) Эцсийн `t2s_results.zip`-д (Kaggle V55, 2026-11-25) ороогүй Kaggle T4 run.**
dev: B1, B2, B4, B5, M0a; fresh: M1a (JSONL хоосон, 0 байт, summary/meta-гүй), M1s2, M1ensfxv2lk, M1s5-ийн англи
хувилбар; test: M1s2, M1s5. `C:\Users\user\Downloads\t2s_results.zip` нь локал `results/runs`-тэй яг ижил 114 хавтас
тул нэмэлт run өгөхгүй.
→ Kaggle notebook-ийн хувилбар бүрийн Output-д тухайн үеийн `t2s_results.zip` хадгалагддаг (§4.2).

**(в) Хадгалагдаагүй GPU-гүй дахин сонголт (`t2s reselect`).**
M1s5_v3, M1s6_v3, M1ensv2, M1ensv3, M1ens7 (fresh, test); 8 гишүүнтэй M1ensx (`dev/M1ensx` хавтсыг 9 гишүүнтэй
M1ensx2-ийн гаралт дарж бичсэн); rules v3-гүй M1s7e_v3f.
→ Эх run-ууд нь локалд байвал детерминист байдлаар дахин үүсгэж болох ч test/fresh дээр шинэ гаралт үүсгэх тул **таны
тодорхой зөвшөөрөл хэрэгтэй** (Төмөр дүрэм 1). Зарим эх run (fresh дээрх M1rr, M1ks г.м.) ч локалд алга.

**(г) `results/runs`-аас гадуурх гаралт.**
- MT: `data/mt/v2` (2 828 хос, 8 601 мөр), MADLAD M1-ийн `t2s_meta.json`, `val_report.json`, chrF++ 53.5/74.8/58.0,
  нэр томьёо ба утга хадгалалтын нарийвчлал, Qwen3.5-9B орчуулгын кэш.
- Сургалт: c1, d2 (344 мөр хассан), d3 (112/116 алхам), d5 (5 010 мөр), d6, d7 (797 мөр)-ийн build тайлан ба trainer
  лог (d7, d8-ийн нэг хэсэг `build/`-д байгаа тул шалгасан).
- Шинжилгээ: sqlglot-ийн бүтэц/алдааны шалтгааны скрипт ба гаралт, E2-ийн алдааны шошго (tab:errors), орчуулгад
  тэмдэглэсэн 52 асуулт, орчуулгын 47 алдаа («38%»), few-shot загварын төсөө («6 асуулт»), abstain-v2 ба M1ensE2-ийн
  CV, 178 асуултын gold дахин шалгалт, латин → кирилл нарийвчлал, reranker recall 77.2 → 79.3%.
- DB: 648 205 мөр, 212 566 гүйлгээ, 158 ажилтан (зөвхөн docs-д).
- Систем: security-test ба pytest-ийн гаралт (5, 6-р шалгалтад ажиллуулна).

### 4.2 Kaggle-аас татах санал (та өөрөө ажиллуулна; `~/.kaggle/kaggle.json` хэрэгтэй)

1. **Хувилбараа олох.** `docs/WORKLOG.md`-д run бүрийн Kaggle хувилбар бичигдсэн (жишээ нь V25/V26 — M1 гэр бүлийн test,
   10-31; V42 — fresh2; V48–V49 — d8; V53; V55). Дутуу run-ий огноог WORKLOG-тэй тулгаж хувилбараа сонгоно.
2. **Татах.**
   ```bash
   pip install kaggle
   # Notebook-ийн хамгийн сүүлийн хувилбарын Output (CLI анхдагчаар сүүлийн хувилбарыг татна):
   kaggle kernels output <kaggle-хэрэглэгч>/<notebook-slug> -p kaggle_dl/latest
   # Өмнөх хувилбарын Output: kaggle.com → Notebook → Version history → V## → Output → Download
   # Dataset (MT өгөгдөл, хуучин t2s_results.zip; жишээ нь t2s-v8-output — mt/ 396.7 MB):
   kaggle datasets download <kaggle-хэрэглэгч>/t2s-v8-output -p kaggle_dl/t2s-v8-output --unzip
   ```
3. **Аюулгүй задлах.** Архив бүрийг тусдаа хоосон хавтсанд задалж, zip-slip-ийг шалгана; `results/runs/<split>/<config>`-оос
   **зөвхөн локалд байхгүй** хавтсыг хуулна (байгааг дарж бичихгүй). Архив доторх fresh2/fresh3/fresh4-ийн JSONL-ийг
   нээхгүй.
4. **Шинэчлэх.** `recompute.py`-г дахин ажиллуулж ⚠ мөрүүдийг шинэчилнэ.

## 5. Локалд байгаа ч тайланд ороогүй run

- **M2s8e, M2s8e_v3f** (fresh, test; 2026-11-25-нд дууссан; MT M2 орчуулагч `m2_madlad_improved`, d8 adapter) — тайланд
  огт дурдагдаагүй. Нийт зөв / хариулах EX: test M2s8e_v3f 173/200 (86.5%) / 126/151 (83.4%); fresh M2s8e_v3f
  257/400 (64.25%) / 186/304 (61.2%). Тайланд оруулах эсэхийг та шийднэ (туршилт хөлдөөсөн).
- Тайланд нэрээр нь дурдагдаагүй туслах run (dev 23, test 19): I3r2, I3tr2, M1a_fx, M1a_rs, M1a_tzn, M1ensE2r,
  M1ensE2r_r7, M1ensE2rfx_r7, M1ens_r7, M1ens_rs, M1ens_tzn, M1ensfx, M1ensfxl, M1ensfxr, M1ensfxv2, M1ensfxv2l,
  M1ensr_rs (dev ба test); зөвхөн dev-д: M1ensp, M1ensra, M1ensx0, M1ensxr, M1ensxr0, M1mr.

## 6. Нэмэлт ажиглалт (тоон бус — 1-р үе шатанд дамжуулна)

1. **68%-ийн зорилго** Оршилын «Зорилго»-д тодорхойлогдоогүй; зөвхөн tab:fresh-steps-ийн гарчигт «fresh+test (600
   асуулт) нийт зөв» гэж байна. Энэ хэмжүүрээр 70.2% нь 68%-д хүрсэн, харин битүүмжилсэн fresh2/fresh3 (56.6/57.6%) хүрээгүй.
   Өгүүлэмжид аль хэмжүүрээр хэлж байгааг тодорхой болгох шаардлагатай (1-р шалгалтын эхний асуудал).
2. **«11-01-нд урьдчилан зарласан»** M1ens: гишүүдийн test run-ууд 2026-10-31 11:39–18:18 UTC-д ажилласан (meta).
   Зарлалт нь test-ийн дүнг харахаас өмнө байсан эсэхийг тодорхой бичих хэрэгтэй.
3. **Хуучирсан өгүүлбэр:** Ch6:284–287 (M1-ийн JSONL локалд байхгүй) — бий; tab:validity ба Ch6:760 (M1a-ийн гаралт
   локалд алга) — бий.
4. **Commit-ийн лавлагаа** 74bfe96, 69e3084 (Ch6:70–71), eef96a4 (ХавГ:8) энэ repo-д ч, `../text2sql`-д ч алга
   (repo 2026-10-27-нд шинээр эхэлсэн).
5. **«Нэг GPU»** гэсэн мэдэгдэл: serving бүртгэлтэй 48 run бүгд 2×T4 (tensor-parallel 2). Хуучин meta-ийн `vllm_args`
   нь models.yaml-ийн анхдагч (bfloat16)-ийг хадгалдаг, T4-ийн fp16-г тусгадаггүй (5-р шалгалт: meta-ийн бүрэн байдал).
6. **Хоёр өөр «суурь»:** Хураангуйд 2.3% (A7), §6.6-д 1.3% (A1).
7. **tab:evalset**-ийн хүндрэлийн багана (57/121/46, 38/82/31) зөвхөн хариулах боломжтой асуултаар тоологдсон, толгойд нь
   заагаагүй (бүх асуултаар 89/165/46, 59/110/31).
8. **E2-ийн сул домэйн:** текстэд cross, payments, gl_trends гэсэн боловч collection (8/28) нь payments, gl_trends-ээс доогуур (Ch6:252).
9. **Шошго:** Дүгнэлт:79 «нийт EX» → «нийт зөв». «Rules v3 22 хоёрдмол асуултыг зөв болгосон» — цэвэр нөлөө 20
   (66.8% = 401/600 давтагдсан).
10. **p-утгын нарийвчлал** нэг стандартгүй (0.007, 0.001 гэх мэт 1 оронтой).
11. **Ch1:190** «Test-suite-ээр шалгадаг» — TS-EX зөвхөн эхний 10 run-д; гол дүн нь ганц DB дээрх EX.
12. **Дүгнэлт:86–87** 4 тохиргооны нэгдлийг (146) 5 гишүүнтэй чуулгатай харьцуулсан; 5 гишүүний нэгдэл 155/224.

## 7. Дэлгэрэнгүй дэвтэр (A–E)

Хэсэг бүр өөрийн «Локалд байхгүй гаралт», «📚 Ном зүйн тоо» (4-р шалгалтад), «Тоолол» дэд хэсэгтэй. Хэсэг доторх
«Тоолол» нь subagent-ийн анхны тоо; зохицуулагчийн 5 өөрчлөлтийн дараах эцсийн тоо §1-д. Хэсэг бүрийн туслах скрипт
scratchpad-д үлдсэн (давтах шаардлагатай бол `docs/review/tools/`-ийн хоёр скрипт хангалттай).

### A — Хураангуй, Төлөвлөгөө, Оршил, Бүлэг 1 (зөвхөн өөрийн тоо), Дүгнэлт

Арга: тоо бүрийг `runs_metrics.md/json`, `*.summary.json`, `*.meta.json` болон dev/test/fresh-ийн JSONL-ээс (зөвхөн оноо/ангиллын талбар) дахин тооцов; McNemar-ыг (question_id, variant)-аар хосолж exact хоёр талт binomial-аар (`mcn.py`-тэй ижил томьёо) тооцов. fresh2/fresh3-ийн JSONL-ийг уншаагүй (зөвхөн runs_metrics.json, summary.json). Ch6-ийн тоог эх гэж үзээгүй — зөвхөн хаанаас ирснийг олоход ашигласан.

| # | Байршил (файл:мөр) | Тайлан дахь тоо | Дахин тооцоолсон | Эх файл | Төлөв | Тайлбар |
|---|---|---|---|---|---|---|
| A-1 | FrontBackMatter/Abstract.tex:29 | «28 хүснэгт бүхий PostgreSQL өгөгдлийн сан» | t2s давхаргад 28 view; суурь DB-д 171 CREATE TABLE (+18 view = 189) | db_t2s/100_t2s_views.sql; knowledge/semantic_model.yaml; db/migrations/*.sql | ❌ | 28 нь хүснэгт биш view-ийн тоо (Ch3:16, 25 «189 хүснэгт ба view», «28 view бүхий t2s схем»; Оршил:38, 78 «28 view»). «648 205 мөр» нь суурь хүснэгтүүдийн мөр тул «28 хүснэгт»-тэй хослуулбал DB 28 хүснэгттэй мэт ойлгогдоно. Шошгын алдаа (минор): «28 view бүхий text2sql давхаргатай» гэж засах. results/runs-аас гадуурх эх. |
| A-2 | FrontBackMatter/Abstract.tex:29-30 | 648 205 мөр синтетик өгөгдөл | — | — | ⚠ | Мөрийн тоог агуулсан машин гаралт (t2s db-build log эсвэл хүснэгт бүрийн count) локалд алга; зөвхөн docs/WORKLOG.md:626 (баталгаажуулах эх биш). Run meta-гийн db_snapshot-д зөвхөн loans=2666, seed=42. |
| A-3 | FrontBackMatter/Abstract.tex:31-32 | dev 300, test 200 асуулт (хариулах боломжгүй, хоёрдмолтой), гэр бүлээр давхцалгүй | dev 300 = 224/38/38; test 200 = 151/24/25; family: dev 271, test 177, давхцал 0 | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl; results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| A-4 | FrontBackMatter/Abstract.tex:34; Chapters/Ch1_Related.tex:205 | 8 хувилбараас санал хураах | meta options.candidates = 8, sampling = true (dev/test E2, E4; fresh, test, fresh2 M1s7e*; fresh3 M1s8e*) | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.meta.json; results/runs/fresh/M1s7e/arctic-r1-7b__mn__s0.meta.json | ✅ | Анхаар: 11-01-ний гол систем M1ens-ийн гишүүд candidates = 1 (5 тохиргооны чуулга). |
| A-5 | FrontBackMatter/Abstract.tex:37 | үргэлж тодруулдаг систем test-д 24.5% | (24 боломжгүй + 25 хоёрдмол)/200 = 49/200 = 24.50% | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl (ангиллын тоо) | ✅ | Нийт зөвийн тодорхойлолтоор (clarify нь боломжгүй ба хоёрдмолд зөв, хариулах боломжтойд буруу). |
| A-6 | FrontBackMatter/Abstract.tex:38 | Dev нийт зөв: суурь загвар (RAG-гүй) 2.3% → M1a 53.3% | A7 mn 7/300 = 2.33%; M1a 160/300 = 53.33% | results/runs/dev/A7/arctic-r1-7b__mn__s0.jsonl; results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | «Суурь загвар» = A7 (describe=false, RAG-гүй; fig:ladder-тэй ижил). Ch6:813-д «суурь загвар кирилл 1.3%» = A1 (4/300) — ижил нэрээр хоёр өөр тоо; нэгтгэж тодруулах. |
| A-7 | FrontBackMatter/Abstract.tex:39 | test D2: нийт 21.0% (хариулах 24.5%) | — | — | ⚠ | results/runs/test/D2 локалд алга. Ch6 tab:test-ийн 42/200, 37/151-тэй арифметикаар нийцтэй (21.0; 24.50). |
| A-8 | FrontBackMatter/Abstract.tex:40 | test H4: 34.0% (31.8%) | Лавлагаа: test/H4 __t4 = 65/180 (36.11%), 50/138 (36.23%) — өөр run | results/runs/test/H4/arctic-r1-7b__mn__s0__t4.jsonl | ⚠ | 200 асуултын A100 H4 гаралт локалд алга; __t4 файл 180 асуулттай, summary/meta-гүй, өөр дүнтэй тул ашиглах боломжгүй. Ch6-ийн 68/200, 48/151-тэй арифметикаар нийцтэй. |
| A-9 | FrontBackMatter/Abstract.tex:40 | test E4: 45.0% (42.4%) | 90/200 = 45.00%; 64/151 = 42.38% | results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| A-10 | FrontBackMatter/Abstract.tex:41 | test M1a: 50.5% (53.6%) | 101/200 = 50.50%; 81/151 = 53.64% | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| A-11 | FrontBackMatter/Abstract.tex:41 | test M1ens: 55.0% (59.6%) | 110/200 = 55.00%; 90/151 = 59.60% | results/runs/test/M1ens/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| A-12 | FrontBackMatter/Abstract.tex:41; Chapters/Conclusion.tex:28, 32, 79 | «11-01-нд урьдчилан зарласан» M1ens (огноо) | meta: гишүүдийн test run 2026-10-31 11:39–18:18 UTC (M1ks, M1rr = M1ens-ийн суурь, M1g8, M1m); M1a test 2026-10-27 | results/runs/test/M1ens/arctic-r1-7b__mn__s0.meta.json; results/runs/test/M1m/arctic-r1-7b__mn__s0.meta.json | ⚠ | Урьдчилан зарласан бичлэг results/runs-д байхгүй. Гишүүдийн test гаралт 10-31-нд (UB цагаар 11-01 02:18 хүртэл) бэлэн болсон тул «11-01-нд зарласан» нь гишүүдийн test гаралтаас хойш байж болзошгүй — зарласан ба хэмжсэн огноог тодруулах. Ch6:135 «Kaggle, 2026-10-31»-тэй нийцтэй. |
| A-13 | FrontBackMatter/Abstract.tex:41-42 | Dev: мэдлэг хайх +12.0 хувь; орчуулга (ижил код) +7.7 | A7 = 7/300 ✅; B5 (43), D2 fix (58), D2 tr (81) локалд алга; тайлангийн тоогоор 36/300 = 12.00, 23/300 = 7.67 | results/runs/dev/A7/arctic-r1-7b__mn__s0.jsonl | ⚠ | dev B5, D2 fix, D2 tr гаралт алга; арифметик дотооддоо нийцтэй. |
| A-14 | FrontBackMatter/Abstract.tex:42 | E2-ийн алдааны 38% орчуулгаас | E2 dev хариулах буруу = 224 − 100 = 124 ✅; 47/124 = 37.9% | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ⚠ | 124 таарсан; «орчуулгын» 47 нь гар/agent ангилал — машин гаралт локалд алга (docs-д л). Хуваарь нь хариулах асуултын 124 алдаа (нийт 177 алдаа биш) — Хураангуйд «хариулах боломжтой асуултын алдааны» гэж тодруулах. |
| A-15 | FrontBackMatter/Abstract.tex:42 | 2 828 хос санхүүгийн орчуулгын өгөгдөл | — | — | ⚠ | MT сургалтын өгөгдөл локалд алга (Kaggle /kaggle/working/mt/… эсвэл data/mt). |
| A-16 | FrontBackMatter/Abstract.tex:43 | test хариулах I3t → M1a +32/−13, p = 0.0066 | +32/−13, p = 0.00661 (62 → 81) | results/runs/test/I3t/arctic-r1-7b__mn__s0.jsonl → results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| A-17 | FrontBackMatter/Abstract.tex:43-44 | 13 асуултгүй p = 0.047; загвар төстэй 6-г ч хасвал p = 0.16 | 13 хассан: +25/−12, p = 0.0470; 13 + 6 хассан: +21/−12, p = 0.163 | дээрхтэй ижил (ID жагсаалт Ch6:764-767) | ✅ | |
| A-18 | FrontBackMatter/Abstract.tex:44-45 | M1a + 4 хувилбарын чуулга M1ens; M1a → M1ens +10/−1 (p = 0.012); 19 асуултгүй p = 0.039 | summary: derived_from = M1rr, extra = [M1ks, M1a, M1g8, M1m]; +10/−1, p = 0.0117; 19-гүй +8/−1, p = 0.0391 | results/runs/test/M1ens/arctic-r1-7b__mn__s0.summary.json; test/M1a → test/M1ens (…__mn__s0.jsonl) | ✅ | |
| A-19 | FrontBackMatter/Abstract.tex:45-46 | Харагдаагүй 400 асуултын fresh: эхний дүн 45.8% | n = 400 ✅; 45.8% (M1ensfxv2lk, 183/400) — | results/runs/fresh/M1s7e_v3f/arctic-r1-7b__mn__s0.jsonl (n) | ⚠ | results/runs/fresh/M1ensfxv2lk локалд алга. |
| A-20 | FrontBackMatter/Abstract.tex:46-47 | 3 шат сургаж … fresh 63.8%, test 83.0%, нийлбэр 70.2% | adapter d5 → d6 → d7 (fresh M1s5/M1s6/M1s7 meta); M1s7e_v3f: fresh 255/400 = 63.75%; test 166/200 = 83.00%; 421/600 = 70.17% | results/runs/fresh/M1s7e_v3f/arctic-r1-7b__mn__s0.jsonl; results/runs/test/M1s7e_v3f/arctic-r1-7b__mn__s0.jsonl | ✅ | 63.75 → 63.8 (.x5 хил, дээш бөөрөнхийлсөн — зөвшөөрнө). |
| A-21 | FrontBackMatter/Abstract.tex:47 | fresh-ийг харж бичсэн дүрэмгүй 66.8% | — (rules v3-гүй M1s7e_v3f хадгалагдаагүй). JSONL: fresh v3f-д 24 хоёрдмол асуултад тодруулга; тэдгээрийн 2 нь дүрэмгүй M1s7e-д аль хэдийн зөв | results/runs/fresh/M1s7e_v3f, M1s7e, M1s7e_v3 (…__mn__s0.jsonl) | ⚠ | 66.8% = 401/600 (Ch6:579). 24 тодруулгыг бүгдийг хасвал 255 − 24 + 2 = 233 → 399/600 = 66.5%; v3 зөвхөн 22-т (2 нь аль хэдийн зөв) ажилласан бол 235 → 401 = 66.8%. Counterfactual run локалд алга. A-68-ыг харна. |
| A-22 | FrontBackMatter/Abstract.tex:47-48 | битүүмжилсэн 304 асуултын fresh2: 56.6% (хариулах 53.9%) | 172/304 = 56.58%; 125/232 = 53.88% | results/runs/fresh2/M1s7e_v3f/arctic-r1-7b__mn__s0.summary.json; runs_metrics.json | ✅ | |
| A-23 | FrontBackMatter/Abstract.tex:48-49 | дөрөв дэх шат (d8) → fresh3 57.6% (56.9%) | adapter d8 (meta); 175/304 = 57.57%; 132/232 = 56.90% | results/runs/fresh3/M1s8e_v3f/arctic-r1-7b__mn__s0.summary.json, .meta.json; runs_metrics.json | ✅ | |
| A-24 | FrontBackMatter/Abstract.tex:50 | зөв хувилбартай ч сонгогдоогүй 30 ба 24 асуулт | fresh2: oracle 67.1% × 231 = 155 → 155 − 125 = 30; fresh3: 68.42% × 228 = 156 → 156 − 132 = 24 | runs_metrics.json (voting); results/runs/fresh2/M1s7e_v3f/arctic-r1-7b__mn__s0.summary.json | ✅ | Зөв сонгогдсон бүх асуултад зөв хувилбар байгаа гэж үзсэн (n_multi 231/228; fresh2-т 1, fresh3-т 4 хариулах асуулт олон хувилбаргүй). Битүүмжилсэн JSONL-ийг шууд уншаагүй. |
| A-25 | FrontBackMatter/Abstract.tex:27, 51-52; Chapters/Intro.tex:23, 80; Chapters/Conclusion.tex:10, 123; Chapters/Ch1_Related.tex:136, 184, 200 | «нэг GPU-д багтах/ажиллах» систем | serving талбартай 48 meta бүгд: 2× Tesla T4, --tensor-parallel-size 2; бусад 71 meta-д GPU талбар алга | results/runs/fresh/M1s7e/arctic-r1-7b__mn__s0.meta.json (serving.gpu) г.м. | ⚠ | Эцсийн бүх хэмжилт (M1ens гишүүд, M1s7e_v3f, fresh2/3, d8) 2 GPU дээр TP=2-оор хийгдсэн; нэг GPU (A100) дээр ажилласныг хуучин meta нотлохгүй (vllm_args нь статик утга — T4 run-д ч «--dtype bfloat16» гэж бичигдсэн). Чадварын мэдэгдэл тул ❌ биш; «нэг GPU-д багтана (A100), хэмжилт 2×T4 дээр» гэж тодруулах. |
| A-26 | FrontBackMatter/Plan-Review.tex:18-26 | Бүлгийн эзлэх хувь 5+12+12+10+15+12+16+8+10 | нийлбэр = 100% | (дотоод) | ✅ | Захиргааны тоо, results/runs-тай холбоогүй. Огноо (2026-09-30 … 2026-12-23), «5 оноо» — хуваарь/маягт тул тоололд оруулаагүй. Төлөвлөгөөнд «8 Ёс зүйн асуудал» тусдаа бүлэг (нийт 9), бодит бүтэцд ёс зүй Ch6-ийн нэг хэсэг (Оршил:113-114) — бүтцийн зөрүү (тоон биш). |
| A-27 | Chapters/Intro.tex:38, 78 | 28 view, 425 багана | 28 CREATE VIEW; semantic_model.yaml: 28 хүснэгт, 425 багана | db_t2s/100_t2s_views.sql; knowledge/semantic_model.yaml | ✅ | results/runs-аас гадуурх эх (схем/мэдлэгийн файл). |
| A-28 | Chapters/Intro.tex:38 | бүтэн схемтэй prompt 13–20 мянган токен | dev prompt_tokens: A1/A7 (тайлбаргүй бүтэн схем, RAG-гүй) p50 3 714 (3 676–3 908); I3t/M1a (тайлбартай схем + RAG) p50 ≈ 20 100 (19 490–20 927) | results/runs/dev/A7/arctic-r1-7b__mn__s0.jsonl; results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl | ⚠ | 13k-ийн эх болох B бүлгийн run локалд алга. Тайлбаргүй бүтэн схем ердөө ≈3.7k тул «схемийг бүтнээр өгөхөд 13–20k» нь зөвхөн тайлбартай (semantic model + RAG) prompt-д үнэн; дээд хязгаар (≈20k) таарна. |
| A-29 | Chapters/Intro.tex:47 | H1: мэдлэг хайлт нийт зөвийг 10-аас дээш хувиар өсгөнө (> 10) | — | — | — (зорилт/босго) | Харьцуулах хэмжилт A7 → B5 +12.0 (Ch6 tab:hyp-check) — B5 локалд алга (A-13). A7 = 7/300 таарсан. |
| A-30 | Chapters/Intro.tex:49-50 | H2: p < 0.05 | — | — | — (зорилт/босго) | Харьцуулах хэмжилт D2 fix → D2 tr p = 0.013 (dev) — локалд алга. Test-ийн M1 орчуулагч I3t → M1a p = 0.0066 таарсан (A-16), 13 + 6-гүй p = 0.16 (A-17). |
| A-31 | FrontBackMatter/Abstract.tex:30, 43; Chapters/Intro.tex:19, 80; Chapters/Conclusion.tex:10; Chapters/Ch1_Related.tex:172-173, 201-202 | 7B SQL загвар (Arctic-Text2SQL-R1-7B), BGE-M3 embedding, 3B орчуулагч (MADLAD-400-3B) | meta model_revision.hf_id = Snowflake/Arctic-Text2SQL-R1-7B (119/119); index embedding_model = BAAI/bge-m3 (index-тэй 105/105); орчуулгын кэшийн model = google/madlad400-3b-mt | results/runs/*/*/*.meta.json; build/translations/m1_madlad_improved.meta.json | ✅ | |
| A-32 | Chapters/Intro.tex:85 | детерминист синтетик өгөгдөл seed 42, 2026-06-30-ны байдлаар | db_snapshot: seed 42, business_date 2026-06-30, fingerprint bb77ad6a41 (119/119 meta) | results/runs/*/*/*.meta.json | ✅ | |
| A-33 | Chapters/Intro.tex:86 | үнэлгээ голчлон Kaggle T4×2 дээр | serving.gpu = 2× «Tesla T4, 15360 MiB» (48 meta, TP = 2) | results/runs/test/M1ks/arctic-r1-7b__mn__s0.meta.json г.м. | ✅ | «Долоо хоногт 30 цаг» — Kaggle-ийн квот (гадаад бүтээгдэхүүн) → 📚. |
| A-34 | Chapters/Intro.tex:86-89 | C, D2, H бүлэг ба E1, E2-ийн dev, D2/H4-ийн test — Vast.ai A100; сургалт Modal/Vast A100 (C1–C3, D2), Kaggle T4 (D3, MADLAD) | Хуучин meta-д GPU талбар алга. Шууд бус: dev E2 index dir /workspace/… (Vast маягийн), 13.2 с/асуулт; test E2 /tmp/… (Kaggle маягийн), 183.2 с/асуулт; MADLAD adapter /kaggle/working/mt/madlad_m1 | results/runs/dev/E2/…meta.json; results/runs/test/E2/…meta.json; build/translations/*.meta.json | ⚠ | Шууд нотолгоо алга, шууд бус нотолгоо нийцтэй. D2, H, E1 run ба сургалтын log локалд алга. |
| A-35 | Chapters/Intro.tex:97-98 | 500 асуулт (dev, test; кирилл, латин, англи хувилбартай), 400 (fresh), 304 + 304 (fresh2, fresh3) | 300 + 200 = 500; evalset dev/test-д question_mn/latin/en бүгд (300/300/300, 200/200/200; mixed 56/38); fresh n = 400; fresh2, fresh3 n = 304 | evalset/dev.jsonl, evalset/test.jsonl; results/runs/fresh/*/…jsonl; results/runs/fresh2, fresh3 *.summary.json | ✅ | |
| A-36 | Chapters/Intro.tex:102 | орчуулгын өгөгдөл 2 828 хос | — | — | ⚠ | A-15-тай ижил. |
| A-37 | Chapters/Ch1_Related.tex:189-190 | кирилл, латин, англи 3 хувилбартай, test-suite-ээр шалгадаг 500 асуултын сан | 500 ✅; 3 хувилбар ✅; build/testsuite.json — 8 DB хувилбар; гэвч ts_ex зөвхөн 10 эхний run-д (dev A1, A6, A7, C1–C3) | evalset/dev.jsonl, test.jsonl; build/testsuite.json; results/runs/*/*/*.summary.json (ts_ex) | ✅ | Гол тоонууд (D2…M1ens, fresh*) test-suite EX биш, нэг DB-ийн EX (ts_ex = null) — «test-suite-ийг дэмждэг» гэж тодруулах. |
| A-38 | Chapters/Ch1_Related.tex:193-194 | RAG dev +12.0 хувь; орчуулга (ижил код) +7.7 хувь | A-13-тай ижил | results/runs/dev/A7/arctic-r1-7b__mn__s0.jsonl | ⚠ | B5, D2 fix, D2 tr локалд алга. |
| A-39 | Chapters/Ch1_Related.tex:194 | RAG prompt-оор нэмж сургах +1.4 хувь | Тайлангийн тоогоор B5 43/300 → D2 47/300: 4/300 = 1.33 хувь → «+1.3» | — (dev B5, D2 локалд алга) | ❌ | Дотоод зөрүү: 1.4 = бөөрөнхийлсөн хувиудын зөрүү (15.7 − 14.3); бүхэл тоогоор 1.33 (224-өөр ч 3/224 = 1.34). Мөн Conclusion:19, Ch6 tab:hyp-check. |
| A-40 | Chapters/Ch1_Related.tex:199 | сургасан MADLAD I3t-ээс dev дээр 22 асуултаар илүү | хариулах: 127 − 105 = 22 ✅ (нийтээр 160 − 132 = 28) | results/runs/dev/I3t/arctic-r1-7b__mn__s0.jsonl; results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | Шошгогүй — «хариулах боломжтой асуултад» гэж нэмэх (нийтээр 28). |
| A-41 | Chapters/Conclusion.tex:14-15 | test D2: 21.0% (24.5%) | — | — | ⚠ | A-7-той ижил. |
| A-42 | Chapters/Conclusion.tex:15 | test H4: 34.0% (31.8%) | — | results/runs/test/H4/arctic-r1-7b__mn__s0__t4.jsonl (өөр run) | ⚠ | A-8-тай ижил. |
| A-43 | Chapters/Conclusion.tex:15-16 | test E4: 45.0% (42.4%) | 90/200 = 45.00%; 64/151 = 42.38% | results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| A-44 | Chapters/Conclusion.tex:16 | E4 dev-д дэмжлэгтэй түлхүүр үгээр нийт 43.0% | A053, K062, X052, L057: E4-д refused (зөв), E2-д answered (буруу) → 90 − 4 = 86/200 = 43.0%; «таамаг», «өрсөлдөгч» dev-ийн асуултын текстэд 0 | results/runs/test/E4/…__s1__h_H4.jsonl; results/runs/test/E2/…__s1__h_H4.jsonl; evalset/dev.jsonl, test.jsonl | ✅ | Түлхүүр үггүй үед эдгээр 4 нь E2-ийн гаралттай ижил болно гэсэн таамаглалтай (E4 = E2 + шүүлт + дүрэм). |
| A-45 | Chapters/Conclusion.tex:16-17 | test D2 → H4: нийт p = 8.6×10⁻⁴; хариулах +26/−15, p = 0.12 | Тайлангийн тоогоор +42/−16 → p = 8.6×10⁻⁴; +26/−15 → p = 0.117 (дотооддоо нийцтэй) | — | ⚠ | test D2 ба 200 асуултын H4 локалд алга. |
| A-46 | Chapters/Conclusion.tex:18 | Dev: мэдлэг хайлт +12.0 хувь; ижил кодоор орчуулга +7.7 | A-13-тай ижил | results/runs/dev/A7/arctic-r1-7b__mn__s0.jsonl | ⚠ | |
| A-47 | Chapters/Conclusion.tex:19 | өөрийн DB-ийн жишээгүй нэмэлт сургалт +1.4 | 4/300 = 1.33 → «+1.3» | — | ❌ | A-39-тэй ижил дотоод бөөрөнхийллийн зөрүү. |
| A-48 | Chapters/Conclusion.tex:19 | ижил кодоор 82 → 81 | — | — | ⚠ | dev B5 tr, D2 tr локалд алга. |
| A-49 | Chapters/Conclusion.tex:19 | алдааны мессежээр засах +0.3 | Тайлангийн тоогоор H4 110 → E1 111: 1/300 = 0.33 | — | ⚠ | dev H4, E1 локалд алга; арифметик нийцтэй. |
| A-50 | Chapters/Conclusion.tex:19-20 | алдааны 38% орчуулгаас | 124 ✅; 47/124 = 37.9% | results/runs/dev/E2/…__s1__h_H4.jsonl | ⚠ | A-14-тэй ижил. |
| A-51 | Chapters/Conclusion.tex:20-21 | 2 828 хос → 8 601 мөр, QLoRA MADLAD-400-3B chrF++ 53.5 → 74.8 (Qwen3.5-9B 58.0) | 3B ✅ (google/madlad400-3b-mt); бусад — | build/translations/m1_madlad_improved.meta.json | ⚠ | MT өгөгдөл ба chrF++ үнэлгээний гаралт (scripts/mt/mt_metrics.py-ийн гаралт, Kaggle) локалд алга. |
| A-52 | Chapters/Conclusion.tex:21-23 | M1a dev хариулах 56.7%; Qwen орчуулгатай I3t-ээс 9.8 хувь өндөр; +40/−18, p = 0.0054 | 127/224 = 56.70%; I3t 105/224 = 46.88% → +9.82; +40/−18, p = 0.00536; I3t translation_cache = qwen3.5-9b.fix | results/runs/dev/I3t/…jsonl → results/runs/dev/M1a/…jsonl (+ meta) | ✅ | |
| A-53 | Chapters/Conclusion.tex:23-24 | test хариулах 41.1% → 53.6% (+32/−13, p = 0.0066); нийт 101/200 (50.5%) | 62/151 = 41.06; 81/151 = 53.64; +32/−13, p = 0.00661; 101/200 = 50.50 | results/runs/test/I3t/…jsonl → results/runs/test/M1a/…jsonl | ✅ | |
| A-54 | Chapters/Conclusion.tex:24-25 | 13 асуулт хасахад 59 → 72 (+25/−12, p = 0.047) | 59 → 72 (n = 138), +25/−12, p = 0.0470 | дээрхтэй ижил | ✅ | |
| A-55 | Chapters/Conclusion.tex:25-26 | 6-г ч хасахад 57 → 66 (+21/−12, p = 0.16) | 57 → 66 (n = 132), +21/−12, p = 0.163 | дээрхтэй ижил | ✅ | |
| A-56 | Chapters/Conclusion.tex:27-29 | M1ens (M1a + M1ks, M1g8, M1m, M1rr): нийт 110/200 (55.0%), хариулах 90/151 (59.6%); M1a-аас +10/−1 (p = 0.012) | summary extra/derived_from таарсан; 110/200; 90/151 = 59.60; +10/−1, p = 0.0117 | results/runs/test/M1ens/…summary.json, …jsonl; results/runs/test/M1a/…jsonl | ✅ | |
| A-57 | Chapters/Conclusion.tex:29-30 | 13 ба 6 хасахад +8/−1, засваргүй p = 0.039 | 66 → 73 (n = 132), +8/−1, p = 0.0391 | results/runs/test/M1a → test/M1ens | ✅ | |
| A-58 | Chapters/Conclusion.tex:30 | dev ахиц +11/−1, p = 0.006 | +11/−1, p = 0.00635 (127 → 137) | results/runs/dev/M1a/…jsonl → results/runs/dev/M1ens/…jsonl | ✅ | |
| A-59 | Chapters/Conclusion.tex:31 | хариулах 61.2% → 59.6% (dev → test) | dev 137/224 = 61.16; test 90/151 = 59.60 | results/runs/dev/M1ens, test/M1ens | ✅ | |
| A-60 | Chapters/Conclusion.tex:31-32 | «Гишүүдийн аль нь ч дангаараа M1a-аас илүү гараагүй тул хамгийн сайн ганц тохиргоо нь M1a (50.5%)» | M1a test 101/200 = 50.5 ✅; гэвч M1m 102/200 = 51.0% (+1/−0), хариулах M1m 82, M1ks 82 > M1a 81; dev хариулах M1rr 131, M1ks 130, M1m 129 > M1a 127 | results/runs/test/M1a, M1m, M1ks, M1rr, M1g8 (…__mn__s0.jsonl) | ❌ | Тоогоор M1m нэг асуултаар илүү (нийт ба хариулах хоёр хэмжүүрээр). «Ач холбогдолтой илүү гараагүй (бүгд p ≥ 0.14)» гэсэн утгаар л үнэн → найруулга засах. 11-01-ээс хойшхи ганц тохиргоо (M1s7_v3 test 161/200 = 80.5%) ч давна. |
| A-61 | Chapters/Conclusion.tex:32-33 | M1ensr 60.0% | 120/200 = 60.00% | results/runs/test/M1ensr/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| A-62 | Chapters/Conclusion.tex:35-36 | 400 асуултын fresh; засвартай чуулга test 78.0%, fresh 45.8% | n = 400 ✅; test M1ensfxv2lk 156/200 = 78.00% ✅; fresh — | results/runs/test/M1ensfxv2lk/arctic-r1-7b__mn__s0.jsonl | ⚠ | results/runs/fresh/M1ensfxv2lk локалд алга. |
| A-63 | Chapters/Conclusion.tex:38-39 | d5 (2 552 асуулт, 5 010 мөр), d6 (740, 1 028), d7 (568, 797; Kaggle T4 QLoRA) | d7 568 ✅ (build/d7/own_d7_clean.jsonl = 568 мөр); бусад — | build/d7/own_d7_clean.jsonl | ⚠ | d5/d6 сургалтын файл ба d7-ийн 797 мөрийн SFT файл локалд алга (data/train/sft/*, Kaggle). build/synth_own/candidates.jsonl = 2 779 нь d5-ийн эх (Ch6:493-тай таарна). |
| A-64 | Chapters/Conclusion.tex:39-41 | M1s7e_v3f (d7 + 8 хувилбар + 2 засвар + шүүлт + rules v3): fresh 255/400 (63.8%; хариулах 60.2%), test 166/200 (83.0%; 78.8%), нийлбэр 421/600 (70.2%) | meta: adapter d7, candidates 8, repair_rounds 2; summary: vote_filter = true, rules = v3; 63.75; 183/304 = 60.20; 83.00; 119/151 = 78.81; 70.17 | results/runs/fresh/M1s7e_v3f/…; results/runs/test/M1s7e_v3f/… | ✅ | |
| A-65 | Chapters/Conclusion.tex:42 | fresh хариулах d5 vs D2 +36/−17 (p = 0.013) | Тайлангийн тоогоор p = 0.0127 | — | ⚠ | D2-суурь run (M1s2) fresh дээр локалд алга (results/runs/fresh/M1a нь хоосон файл). |
| A-66 | Chapters/Conclusion.tex:42-43 | санал хураалт ба шүүлт d7-оос +31/−11 (p = 0.003) | fresh хариулах M1s7_v3 → M1s7e_v3f: +31/−11, p = 0.00289 (163 → 183) | results/runs/fresh/M1s7_v3/…jsonl → results/runs/fresh/M1s7e_v3f/…jsonl | ✅ | «Test дээр ахиц ажиглагдаагүй»: test M1s7_v3 → M1s7e_v3f нийт +10/−5, p = 0.30 — нийцтэй. |
| A-67 | Chapters/Conclusion.tex:43 | d7 зөвхөн нийт дүнд p = 0.025 | Тайлангийн +38/−20 → p = 0.0247 | — | ⚠ | results/runs/fresh/M1s6_v3 алга (зөвхөн түүхий M1s6). |
| A-68 | Chapters/Conclusion.tex:44-46 | rules v3 22 хоёрдмол асуултыг зөвд тооцуулсан → түүнгүйгээр нийт 66.8%; 70.2% хөгжүүлэлтийн дүн | 421 − 22 = 399 → 66.5%; Ch6:579 401/600 = 66.8%; JSONL: v3f-д 24 тодруулга, 2 нь дүрэмгүйгээр аль хэдийн зөв | results/runs/fresh/M1s7e_v3f, M1s7e, M1s7e_v3 | ⚠ | «22-ыг зөвд тооцуулсан» гэвэл 399 (66.5%) — найруулга 2-оор зөрнө; «22-т ажилласан, цэвэр нэмэр 20» гэвэл 401 (66.8%) нийцнэ. Дүрэмгүй run хадгалагдаагүй тул ⚠; найруулгыг засахыг санал болгоно. |
| A-69 | Chapters/Conclusion.tex:46-47 | fresh2 (304): 56.6% (хариулах 53.9%) | 172/304 = 56.58; 125/232 = 53.88 | results/runs/fresh2/M1s7e_v3f/…summary.json; runs_metrics.json | ✅ | |
| A-70 | Chapters/Conclusion.tex:48-49 | d8: 512 асуулт, 622 мөр | build/train_q8/train_q8.jsonl = 512 мөр; build/d8/build_report.json samples = 622 (d8__arctic-r1-7b.jsonl = 622 мөр) | build/train_q8/train_q8.jsonl; build/d8/build_report.json | ✅ | results/runs-аас гадуурх машин гаралт (exec_stats: 512 → 486; own_d8_clean = 472 — Ch6:614-тэй таарна). |
| A-71 | Chapters/Conclusion.tex:49 | d8 загварын гаралт +30/−12, p = 0.008 | fresh M1s7e → M1s8e +22/−8 ба test +8/−4 = +30/−12, p = 0.0079 | results/runs/fresh/M1s7e → M1s8e; results/runs/test/M1s7e → M1s8e | ✅ | |
| A-72 | Chapters/Conclusion.tex:50 | шүүлт ба дүрмийн дараа 425 ба 421, p = 0.64 | M1s8e_v3f 262 + 163 = 425; M1s7e_v3f 255 + 166 = 421; +19/−12 (fresh) ба +4/−7 (test) = +23/−19, p = 0.644 | results/runs/fresh, test: M1s7e_v3f → M1s8e_v3f | ✅ | |
| A-73 | Chapters/Conclusion.tex:50-52 | fresh3 (304): 57.6% (175/304, CI95 51.9–63.0; хариулах 56.9%) | 175/304 = 57.57; Wilson [51.95, 62.99]; 132/232 = 56.90 | results/runs/fresh3/M1s8e_v3f/…summary.json; runs_metrics.json | ✅ | CI нь Wilson (bootstrap биш); 51.95 → 51.9 (±0.1 дотор). |
| A-74 | Chapters/Conclusion.tex:52-53 | шинэ асуулт дээрх нарийвчлал 57 орчим хувь | 56.58 ба 57.57 | fresh2/fresh3 summary.json | ✅ | |
| A-75 | FrontBackMatter/Abstract.tex:49; Chapters/Conclusion.tex:47, 53, 68 | 68%-ийн зорилго (хүрээгүй) | — | — | — (зорилт/босго) | 68% зорилго Оршлын Зорилго/Зорилтууд/Таамаглалд тодорхойлогдоогүй (зөвхөн Ch6:473 «68%-ийн зорилгын алхмууд: fresh+test (600)»). Тэр хэмжүүрээр M1s7e_v3f 70.2% ≥ 68 (хөгжүүлэлт); битүүмжилсэн fresh2 56.6, fresh3 57.6 < 68 → «хүрээгүй» нь fresh2/3-д үнэн. Зорилгыг Оршилд, аль санд тавьсныг тодорхойлох. |
| A-76 | Chapters/Conclusion.tex:64 (tab:goals-met, мөр 1) | 28 view, 425 багана, 45 нэр томьёо, 20 KPI, 635 жишээ; I, M run-д 579, үүнээс dev-ийн 224 | 28; 425; glossary.yaml 45 term; metrics.yaml 20 metric (14 dimension); 160 + 195 + 280 = 635; run meta index.meta.examples = 579; index_dev 384 − index 160 = 224 | db_t2s/100_t2s_views.sql; knowledge/*.yaml, *.jsonl; build/index*/meta.json, build/index_dev.json; results/runs/dev/M1a/…meta.json | ✅ | 579 нь results/runs meta-д; бусад нь results/runs-аас гадуурх файл. |
| A-77 | Chapters/Conclusion.tex:65 (мөр 2) | 7 алхамтай дамжлага, 131 нэрлэсэн тохиргоо | 7 алхам — Ch2:50, 206-тай нийцтэй; config/experiments.yaml «runs:» = 134 нэр (7c1740c ба 593df4f commit-д 133) | config/experiments.yaml | ❌ | 131 хуучирсан (сүүлд M2s8e г.м. нэмэгдсэн). WEB, WEB2, WEBA-г хасвал одоо 131 гарах боловч 131-ийг оруулсан 7c1740c-д бүртгэл 133 байсан тул энэ тайлбар таарахгүй. Ch4:68, Ch5:194-т мөн 131. |
| A-78 | Chapters/Conclusion.tex:66 (мөр 3) | C1–C3, D2 (A100), D3 (T4); M1 chrF++ 53.5 → 74.8 (Qwen3.5-9B 58.0); d5 → d6 → d7; H3: d5 p = 0.013, d7 p = 0.025 | dev C1–C3 run ✅; adapter d5/d6/d7 (fresh meta) ✅; бусад — | results/runs/dev/C1, C2, C3; results/runs/fresh/M1s5, M1s6, M1s7 (meta) | ⚠ | chrF++, D3, сургалтын төхөөрөмж, M1s2 ба M1s6_v3 локалд алга. |
| A-79 | Chapters/Conclusion.tex:67 (мөр 4) | test хариулах H4 → E2 +17/−3 (p = 0.0026); M1a → M1ens +10/−1 (p = 0.012) | H4 → E2: тайлангийн тоогоор p = 0.00258 (H4 200 алга); M1a → M1ens +10/−1, p = 0.0117 ✅ | results/runs/test/M1a → test/M1ens | ⚠ | 200 асуултын H4 test гаралт алга. |
| A-80 | Chapters/Conclusion.tex:68 (мөр 5) | dev 300 + test 200; test 21.0% → 55.0% (хариулах 24.5% → 59.6%); хамгийн сайн ганц тохиргоо M1a 50.5% (53.6%); fresh 400; M1s7e_v3f fresh+test 70.2%; fresh2 56.6%; fresh3 57.6% | 300, 200, 400 ✅; M1ens 110/200, 90/151 ✅; M1a 101/200, 81/151 ✅; 421/600 = 70.17 ✅; 172/304 ✅; 175/304 ✅; D2 — | (дээрх файлууд) | ❌ | ❌ нүд: «хамгийн сайн ганц тохиргоо M1a» (A-60; огнооны хязгааргүй тул M1m 51.0%, M1s7_v3 80.5% давна). ⚠ нүд: D2 21.0/24.5 (test/D2 алга). |
| A-81 | Chapters/Conclusion.tex:73 | dev 300, test 200, fresh 400, fresh2 ба fresh3 тус бүр 304 | 300; 200; 400; 304; 304 | results/runs/*/…summary.json | ✅ | |
| A-82 | Chapters/Conclusion.tex:74-76 | A7 → B5 нийт 7 → 43; ямар ч хослолд p ≤ 2.1×10⁻⁷ | A7 7/300 ✅; хамгийн муу хослол +43/−7 → p = 2.10×10⁻⁷ ✅ (арифметик) | results/runs/dev/A7/…jsonl | ⚠ | B5 локалд алга. |
| A-83 | Chapters/Conclusion.tex:79-80 | 11-01-ний байдлаар test-ийн «нийт EX» M1ens 55.0% (хариулах 59.6%) | 110/200; 90/151 | results/runs/test/M1ens/…jsonl | ✅ | Нэр томьёо: «нийт EX» биш «нийт зөв» (EX нь хариулах боломжтой асуултын хэмжүүр, Ch6:10-12). |
| A-84 | Chapters/Conclusion.tex:80 | хамгийн сайн ганц тохиргоо M1a-д 50.5% | A-60-тай ижил | results/runs/test/M1a, M1m | ❌ | 11-01 гэхэд M1m-ийн test (2026-10-31) 102/200 = 51.0% бэлэн байсан. |
| A-85 | Chapters/Conclusion.tex:80-81 | M1ensr 60.0%; хоёр түлхүүр үг dev-д тохиолдоогүй | 120/200 ✅; «таамаг», «өрсөлдөгч» dev-ийн асуултын текстэд 0 (зөвхөн P054-ийн notes талбарт «таамаг»); test-ийн 4 асуултад (A053, K062, X052, L057) | results/runs/test/M1ensr/…jsonl; evalset/dev.jsonl, test.jsonl | ✅ | |
| A-86 | Chapters/Conclusion.tex:86-88 | dev 146/224 (4 тохиргооны аль нэг) ба M1ens 137/224; test 102/151 (5 гишүүн) ба 90 | union(M1a, M1ks, M1g8, M1m) dev = 146/224 ✅; M1ens 137 ✅; test 5 гишүүний union = 102/151 ✅; 90 ✅ | results/runs/dev, test: M1a, M1ks, M1g8, M1m, M1rr, M1ens | ✅ | Анхаар: dev-ийн M1ens 5 гишүүнтэй, түүний oracle (M1rr-тэй) 155/224 — 146-тай харьцуулах нь сонголтын зайг дутуу харуулна. |
| A-87 | Chapters/Conclusion.tex:92-95 | abstain v2: CV 154.5 ± 1.7; in-sample дүрэм 159; хослуулахад 160.9 ± 1.0 | — | — | ⚠ | CV гаралт локалд алга (docs/ACCURACY_PLAN.md:98-99 л); 159 = dev E4 (локалд алга). |
| A-88 | Chapters/Conclusion.tex:100 | semantic model-оос бичсэн 14 хосын сануулга | table_hints.yaml: 2 хүснэгттэй 14 мөр (+2 нэг хүснэгттэй, +4 багана/шүүлтийн) | knowledge/table_hints.yaml | ✅ | results/runs-аас гадуур. |
| A-89 | Chapters/Conclusion.tex:101-102 | dev-ийн 97.3%-д gold хүснэгт prompt-д байдаг | table_recall = 1: 218/224 = 97.32% (dev M1a, I3, I3t, E2, M1ks, M1rr, M1ens — ижил) | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl (table_recall) | ✅ | Хариулах боломжтой 224 асуулт дээр. |
| A-90 | Chapters/Conclusion.tex:104-105 | d5 fresh хариулах p = 0.013; d7 fresh нийт p = 0.025 | A-65, A-67-той ижил | — | ⚠ | |
| A-91 | Chapters/Conclusion.tex:107-108 | fresh2: хэцүү 20.8%, олон домэйн холилдсон 34.5% | hard 10/48 = 20.83; cross 10/29 = 34.48 | results/runs/fresh2/M1s7e_v3f/…summary.json (by_difficulty, by_domain) | ✅ | |
| A-92 | Chapters/Conclusion.tex:109 | fresh3 57.6% ба fresh2 56.6% ялгарсангүй; хэцүү 27.1% | 175/304 ба 172/304; хэцүү 13/48 = 27.08 | runs_metrics.json (fresh3 M1s8e_v3f) | ✅ | |
| A-93 | Chapters/Conclusion.tex:110-112 | fresh3 24 (fresh2 30) асуултад зөв хувилбар сонгогдоогүй; fresh3 32 хоёрдмолын 3-т л тодруулга | 156 − 132 = 24; 155 − 125 = 30; n_amb = 32, clarify = 3 | runs_metrics.json (voting, amb_clarify) | ✅ | A-24-ийн таамаглалтай ижил. |
| A-94 | Chapters/Conclusion.tex:117-118 | 8 хувилбартай тохиргоо T4 (4 зэрэгцээ): дундаж 52 с/асуулт, p50 78 с, p95 708 с; M1ens 5 гишүүн | fresh M1s7e: wall 20 833.0 с / 400 = 52.08; p50 77.9 с, p95 707.9 с; workers = 4; 2× Tesla T4; M1ens 5 гишүүн (summary) | results/runs/fresh/M1s7e/arctic-r1-7b__mn__s0.meta.json, .jsonl | ✅ | |

#### Локалд байхгүй гаралт (⚠-ийн шалгалт)
- dev/B5, dev/B5 tr (хавтас бүхэлдээ алга) — хамааралтай мөр: A-13, A-29, A-38, A-39, A-46, A-47, A-48, A-82
- dev/D2, dev/D2 fix, dev/D2 tr (алга) — A-13, A-30, A-38, A-39, A-46, A-47, A-48
- dev/H4, dev/E1 (алга) — A-49; dev/E4 (алга) — A-87
- test/D2 (хавтас алга) — A-7, A-41, A-45, A-80
- test/H4 (зөвхөн 180 асуултын __t4, summary/meta-гүй; 200 асуултын A100 run алга) — A-8, A-42, A-45, A-79
- fresh/M1ensfxv2lk (алга) — A-19, A-62
- fresh/M1a (хоосон jsonl) ба D2-суурь fresh run M1s2 (алга) — A-65, A-78, A-90
- fresh/M1s6_v3 (алга; зөвхөн түүхий M1s6) — A-67, A-78, A-90
- fresh/M1s7e_v3f-ийн rules v3-гүй хувилбар (хадгалагдаагүй) — A-21, A-68
- B бүлгийн prompt-ийн токены гаралт (B run) — A-28
- MT: 2 828 хосын өгөгдөл, 8 601 мөр, chrF++ үнэлгээний гаралт (Kaggle /kaggle/working/mt; scripts/mt/mt_metrics.py) — A-15, A-36, A-51, A-78
- d5/d6 сургалтын өгөгдөл, d7-ийн 797 мөрийн SFT файл (data/train/sft/*) — A-63
- E2 алдааны гар ангилал (орчуулгын 47) — A-14, A-50
- abstain v2 CV гаралт — A-87
- DB мөрийн тоо (t2s db-build log) — A-2
- Хуучин meta-д GPU талбар (A100 run-ууд), сургалтын log — A-25, A-34, A-78
- Урьдчилан зарласан баримт (11-01) — A-12

#### 📚 Ном зүйн тоо (04-citations-д шалгана)
- Intro.tex:19-21 — Arctic-Text2SQL-R1 7B, BIRD test 68.5% EX — yao_2025_arctic_text2sql_r1
- Intro.tex:86 — Kaggle T4×2 үнэгүй квот «долоо хоногт 30 цаг» — эшлэлгүй (Kaggle баримт бичиг)
- Ch1_Related.tex:29 — OmniSQL: 2.5 сая синтетик хос, 7B — li_2025_omnisql
- Ch1_Related.tex:30-31 — Arctic-R1 reward: 1 / 0.1 / 0 — yao_2025_arctic_text2sql_r1
- Ch1_Related.tex:31-33 — Arctic-R1 32B BIRD самбарт 71.83%; 7B BIRD test 68.5% EX — yao_2025_arctic_text2sql_r1
- Ch1_Related.tex:33-34 — Reward-SQL: Qwen2.5-Coder-7B BIRD dev 68.9% — zhang_2025_reward_sql
- Ch1_Related.tex:45-47 — RSL-SQL: strict recall 94% хүртэл, EX-д +1.2 хувь — cao_2024_rsl_sql
- Ch1_Related.tex:54-56 — XiYan-SQL: сургасан 7B сонгогч олонхоос +3.1 хувь (73.34 vs 70.21%; дотоод зөрүү 3.13 ✓), сургаагүй 7B сонгогч 62.84% — liu_2025_xiyan_sql
- Ch1_Related.tex:56-57 — JudgeSQL: 7B шүүгч, self-consistency-оос дунджаар +3.33 хувь — bai_2025_judgesql
- Ch1_Related.tex:60-61 — LatentRefusal: 4 жишиг, дунджаар 88.5% F1 — ren_2026_latentrefusal
- Ch1_Related.tex:66 — MultiSpider: Spider-ийг 6 хэл рүү орчуулсан — dou_2023_multispider. Дотоод зөрүү: Ch1:169 tab:related-compare-д «7 хэл» (6 + англи байж болох) — нэгтгэх
- Ch1_Related.tex:66-67 — MultiSpider 2.0: шилдэг загварууд 4% EX — pham_2026_multispider2
- Ch1_Related.tex:70 — Kattamuri нар: 3B загвар, 3 000 жишээ — kattamuri_2025_contrastive_grpo
- Ch1_Related.tex:98-99 — Databricks Genie: нэг space-д 100 хүртэл заавар — databricks_genie
- Ch1_Related.tex:162-165 (tab:related-compare) — OmniSQL 7–32B, 2.5 сая хос; Arctic-R1 7–32B; XiYan 7B сонгогч; JudgeSQL 7B шүүгч — тус бүрийн эшлэл
- (Тоон биш, мэдээлэл) Ch1_Related.tex:134-135 — Vanna MIT, Wren AI Apache 2.0 лиценз; Ch1_Related.tex:89, 185 — «2026 оны 10-р сарын байдлаар» хайлтын огноо

#### Тоолол
✅ 52 · ❌ 7 · ⚠ 32 (мөр); зорилт/босго 3 (A-29, A-30, A-75 — тусад нь, ✅/❌/⚠-д ороогүй); шалгасан нийт тоо: ≈310 (📚-ийн ≈40 тоо тусад нь, тоолоогүй)

❌ нь 4 ялгаатай асуудал: (1) «28 хүснэгт» шошго (A-1); (2) «+1.4» бөөрөнхийллийн дотоод зөрүү, зөв нь +1.3 (A-39, A-47); (3) «хамгийн сайн ганц тохиргоо M1a / гишүүдийн аль нь ч илүү гараагүй» — M1m 102/200 = 51.0% (A-60, A-80, A-84); (4) «131 нэрлэсэн тохиргоо» хуучирсан, одоо 134 (A-77).

### B — Ch2_Method, Ch3_Data, Ch4_Model (арга зүй, өгөгдөл, загвар хөгжүүлэлт)

Тэмдэглэл: (1) Битүүмжилсэн fresh2/fresh3/fresh4 файл, results/runs/fresh2|fresh3-ийн jsonl, build/translations/*fresh2*/*fresh3* кэшийг нээгээгүй; fresh2/fresh3-ыг зөвхөн runs_metrics ба *.summary.json / *.meta.json-оор шалгав. (2) «Тохиргооны файл / код / DDL» гэж тэмдэглэсэн мөрүүдийн нотолгоо results/runs-аас гадуур (config/*.yaml, scripts/, src/, db/, knowledge/, build/). (3) Хэрэв run локалд байхгүй ч тайлангийн өөрийн тоо хоорондоо зөрвөл ❌ (дотоод зөрүү) гэж тэмдэглэв.

| # | Байршил (файл:мөр) | Тайлан дахь тоо | Дахин тооцоолсон | Эх файл | Төлөв | Тайлбар |
|---|---|---|---|---|---|---|
| B-1 | Chapters/Ch2_Method.tex:33-34,57,105 | «≤2» засвар (Зураг 2.1); «8 хувилбар» (Зураг 2.1, алхам 6, Зураг 2.2) | E2: repair_rounds=2, candidates=8, sampling=true, dialect=sqlite_transpile; M1s7e/M1s8e/M2s8e мөн 8 ба 2 | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.meta.json | ✅ | meta.options-оос |
| B-2 | Chapters/Ch2_Method.tex:50,206 | «долоон алхам» | l.51–59 жагсаалт 7 зүйлтэй; Зураг 2.1-д 7 боловсруулах алхам | — (дотоод) | ✅ | Run-аас шалгах тоо биш; дотоод тууштай |
| B-3 | Chapters/Ch2_Method.tex:82 (tab:req ФБ1) | «Нэг GPU, локал vLLM» | serving бичигдсэн бүх run: 2× Tesla T4, --tensor-parallel-size 2; build/logs-ийн 21 vLLM лог бүгд TP=2 | results/runs/fresh/M1s7e/arctic-r1-7b__mn__s0.meta.json (serving); build/logs/vllm_*.log | ⚠ | Нэг GPU (A100/L4) дээрх serving бичлэг локалд алга; локал бичлэг T4×2 (2 GPU) гэж харуулдаг тул T4 run-уудад «Нэг GPU» зөрнө — тодруулах |
| B-4 | Chapters/Ch2_Method.tex:85 (tab:req ФБ4) | 30 с; M1a p50 ≈ 61 с (T4); H4 p50 7.9 с, p95 57.5 с (A100) | 30 с = eval.latency_budget_p95_ms 30000 ✅; dev M1a p50 61.44 с ✅ (candidates=1; сервер T4: vllm_d2_20261026_152022.log — fp16, TP2, «FA2 … compute capability >= 8» алдаа); H4 (A100) — алга | results/runs/dev/M1a/arctic-r1-7b__mn__s0.summary.json; config/default.yaml | ⚠ | dev/H4 байхгүй; test/H4 зөвхөн __t4 (180 асуулт, T4, meta/summary-гүй): p50 59.1 с, p95 431.9 с — 7.9/57.5-ийг батлахгүй |
| B-5 | Chapters/Ch2_Method.tex:118,136 | dev (300), test (200); /300, /200; /224, /151 | dev n=300 (224/38/38); test n=200 (151/24/25) | runs_metrics.md (жишээ нь results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl, results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl); evalset/MANIFEST.json | ✅ | |
| B-6 | Chapters/Ch2_Method.tex:119 | 2026-11-01-ний урьдчилан зарласан test хэмжилт | fresh-ээс өмнөх сүүлийн test багц (M1ks, M1rr, M1ens*, M1g8, M1m): 2026-10-31 11:39–18:18 UTC (= УБ 10-31 19:39 – 11-01 02:18); дараагийн test run 2026-11-07 (M1s6) | results/runs/test/M1m/arctic-r1-7b__mn__s0.meta.json г.м. | ⚠ | УБ цагаар огноо тохирч байгаа ч «урьдчилан зарласан»-ыг машин гаралтаар батлах боломжгүй; 11-01-ээс өмнө test дээр meta-тай 8 үүсгэлтийн run (E2, I3, I3t, M1a, M1ks, M1rr, M1g8, M1m) бий |
| B-7 | Chapters/Ch2_Method.tex:120 | fresh2, fresh3-ыг тус бүр нэг удаа | fresh2: үүсгэлтийн нэг run M1s7e (sessions 1); M1s7e_v3, _v3f нь derived_from=M1s7e (reselect); fresh3: M1s8e + M1s8e_v3f (derived) | results/runs/fresh2/M1s7e/arctic-r1-7b__mn__s0.meta.json; results/runs/fresh3/M1s8e/arctic-r1-7b__mn__s0.meta.json | ✅ | GPU үүсгэлт тус бүр 1; гэхдээ fresh2 дээр 3, fresh3 дээр 2 хувилбар (reselect) оноологдсон |
| B-8 | Chapters/Ch2_Method.tex:120 | dev ба test гэр бүлээр давхцалгүй | dev 271, test 177 family; огтлолцол 0 | evalset/dev.jsonl; evalset/test.jsonl | ✅ | |
| B-9 | Chapters/Ch2_Method.tex:124 | 3-gram cosine ≥ 0.8 | eval/split.py: _vec(n=3), near_duplicates(threshold=0.8); training.yaml dedup_threshold 0.8; scripts/dev/dedup_examples.py | src/mn_text2sql/eval/split.py | ✅ | Код/тохиргоо |
| B-10 | Chapters/Ch2_Method.tex:125 | E3c-ийн 0.5 | E3c: abstain_threshold 0.5, low_conf_action clarify | config/experiments.yaml | ✅ | Тохиргооны файл (test/E3c-д meta байхгүй) |
| B-11 | Chapters/Ch2_Method.tex:135 | тоог 0.01 хүлцэлтэй | eval.float_tolerance 0.01 | config/default.yaml | ✅ | Тохиргооны файл |
| B-12 | Chapters/Ch2_Method.tex:164 (tab:arctic) | Greedy (T = 0); sampling-аар 8 хувилбар | 1 хувилбартай run: sampling=false (llm.temperature 0.0; models.yaml «greedy (temperature 0)»); E2/M1s7e/M1s8e: candidates 8, sampling true (arctic temperature 0.8) | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.meta.json; config/models.yaml | ✅ | |
| B-13 | Chapters/Ch2_Method.tex:165 (tab:arctic) | T4×2 (fp16) эсвэл A100 (bf16), контекст 32 768 | T4×2 fp16 32 768 ✅ (serving.vllm_args_effective «--dtype half --tensor-parallel-size 2 --max-model-len 32768», gpu 2× Tesla T4; 21 vLLM лог бүгд half/32768/TP2); A100 (bf16) — бичлэг алга | results/runs/fresh/M1s7e/arctic-r1-7b__mn__s0.meta.json; build/logs/vllm_*.log | ⚠ | Хуучин meta-ийн «vllm_args» нь models.yaml-ийн анхдагч («--dtype bfloat16 --max-model-len 24576»; runner.py-д mspec) — бодит аргумент биш; A100 дээр override-гүй бол контекст 24 576 байх магадлалтай; scripts/server/eval_rules.sh A100-д fp16/32768 ашигладаг |
| B-14 | Chapters/Ch2_Method.tex:185 | λ = 0.5 | retrieval.hybrid_alpha 0.5 | config/default.yaml | ✅ | Тохиргооны файл |
| B-15 | Chapters/Ch2_Method.tex:196 (tab:aux-models) | Qwen3.5-9B: 4 бит (T4) | Qwen орчуулгын кэш/мета локалд алга (build/translations-д зөвхөн MADLAD) | — | ⚠ | Kaggle notebook qwen3.5-9b-г «--dtype half --tensor-parallel-size 2» (4 битгүй) serve хийдэг (scripts/notebook/make_notebook.py); 4 бит нь m0_translate.py hf_causal --load-4bit байж болно — кэшийн meta хэрэгтэй |
| B-16 | Chapters/Ch3_Data.tex:15-16 | 13 бизнес схем, 189 хүснэгт ба view | CREATE SCHEMA 13; CREATE TABLE 171 + CREATE VIEW 18 = 189 | db/migrations/*.sql; db/views/*.sql | ✅ | Статик DDL-ээс тоолсон |
| B-17 | Chapters/Ch3_Data.tex:20-21 | seed 42; «өнөөдөр» 2026-06-30; түүх 2024-01-01 | project.seed 42, as_of_date 2026-06-30, data.history_start 2024-01-01; run meta db_snapshot {seed 42, business_date 2026-06-30} | config/default.yaml; results/runs/dev/A1/arctic-r1-7b__mn__s0.meta.json | ✅ | |
| B-18 | Chapters/Ch3_Data.tex:21-22 | 3 000 харилцагч, 2 666 зээл, 212 566 гүйлгээ, 17 салбар, 158 ажилтан; нийт 648 205 мөр | 2 666 ✅ (бүх run-ийн db_snapshot.loans); 3 000 ✅ (datagen/people.py round(3000×scale), scale 1.0); 17 ✅ (016_seed.sql 5 + refdata.py NEW_BRANCHES 12); 212 566, 158, 648 205 — гаралт алга | results/runs/dev/A1/arctic-r1-7b__mn__s0.meta.json; src/mn_text2sql/datagen/; db/migrations/016_seed.sql | ⚠ | DB-ийн мөрийн тооны гаралт (datagen лог / DB count) хэрэгтэй; одоогоор зөвхөн docs-д бий |
| B-19 | Chapters/Ch3_Data.tex:25,177 | 189 объект; 28 view (×2) | db_t2s/100_t2s_views.sql-д CREATE VIEW t2s.* = 28; semantic_model.yaml 28 хүснэгт | db_t2s/100_t2s_views.sql | ✅ | |
| B-20 | Chapters/Ch3_Data.tex:31,49 | 160 → 355 → 635 (×2) | examples.jsonl 160; + examples_plus.jsonl 195 = 355 (build/index_plus.json examples 355); + examples_plus2.jsonl 280 = 635 | knowledge/examples*.jsonl; build/index_plus.json | ✅ | |
| B-21 | Chapters/Ch3_Data.tex:32-33 | E бүлэг 160 жишээ | dev/test E2, E4, E4f, M1ensE2*: index.meta.examples = 160 | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.meta.json; results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.meta.json | ✅ | |
| B-22 | Chapters/Ch3_Data.tex:32-33 | B, D, H бүлэг 160 жишээ | B/D/H run локалд алга | — | ⚠ | |
| B-23 | Chapters/Ch3_Data.tex:33-34,49 | I, M бүлэг 579 = 160 + 195 + 224 (×2) | I3*, M1*, M1s*/M2s* (dev/test/fresh/fresh2/fresh3) meta: index_plus_dev, examples 579; build/index_plus_dev.json examples 579 (include_dev); 160+195+224 = 579 | results/runs/dev/M1a/arctic-r1-7b__mn__s0.meta.json; build/index_plus_dev.json | ✅ | |
| B-24 | Chapters/Ch3_Data.tex:34 | 3-р шатны 280 жишээ аль ч run-д ороогүй | examples_plus2.jsonl 280; локал бүх run-ийн индекс 160 эсвэл 579 (475/635 жишээтэй индекс ашигласан run алга) | results/runs/*/*/*.meta.json | ✅ | Локал run-уудын хүрээнд |
| B-25 | Chapters/Ch3_Data.tex:45 (tab:knowledge) | 28 view, 425 багана | semantic_model.yaml: 28 хүснэгт, 425 багана; build/index*/meta schema_docs 453 = 28 + 425 | knowledge/semantic_model.yaml; build/index/meta.json | ✅ | |
| B-26 | Chapters/Ch3_Data.tex:46 (tab:knowledge) | Нэр томьёо 45 (+52 нэмэлт); 7 нь хоёрдмол | glossary.yaml 45 ✅ (index meta glossary_terms 45); ambiguous 7 ✅; glossary_plus.yaml нь НИЙТ 52 = 45 (ижил id) + 7 шинэ | knowledge/glossary.yaml; knowledge/glossary_plus.yaml | ❌ | Нүд «+52 нэмэлт» буруу: нэмэлт нь 7 (нийт 52); experiments.yaml J1 ч «7 шинэ нэр томьёо». Шалтгаан: glossary_plus-ийн нийт тоог нэмэлт гэж андуурсан |
| B-27 | Chapters/Ch3_Data.tex:47 (tab:knowledge) | 20 үзүүлэлт, 14 хэмжээс | metrics.yaml: metrics 20, dimensions 14 | knowledge/metrics.yaml | ✅ | Хажуугийн тэмдэглэл: «барагдуулалтын хувь» нэртэй үзүүлэлт metrics.yaml-д алга |
| B-28 | Chapters/Ch3_Data.tex:48 (tab:knowledge) | багана бүрт ≤400 утга | knowledge.value_index_max_distinct 400; retrieval/build.py 400-аас олон ялгаатай утгатай баганыг алгасна | config/default.yaml; src/mn_text2sql/retrieval/build.py | ✅ | |
| B-29 | Chapters/Ch3_Data.tex:63-65 | BIRD train 5 000; 2 000 асуултаар rejection sampling; асуулт бүрт 8 | data.n_questions 5000 ✅; sampling.n 8 ✅; 2 000 (SAMPLE_LIMIT env, scripts/server/train_a100.sh) — бичлэг алга | config/training.yaml | ⚠ | C1 sampling-ийн гаралт хэрэгтэй |
| B-30 | Chapters/Ch3_Data.tex:65; Chapters/Ch4_Model.tex:54 | C3: … ба 160 жишээ | experiments.yaml C3 «жишээний сан (160)»; knowledge/examples.jsonl 160 | config/experiments.yaml | ✅ | |
| B-31 | Chapters/Ch3_Data.tex:65-66 | D2: 3 756 мөр; өөрийн DB-ийн 344 жишээ; 16 384 токен | 16 384 ✅ (training.yaml d2 max_length); 344 — зөвхөн training.yaml l.92-ийн хүний тайлбарт; 3 756 — D2 build_report алга | config/training.yaml | ⚠ | d2 build_report.json хэрэгтэй |
| B-32 | Chapters/Ch3_Data.tex:66-67 | D3: медиан 5 546 токен; gold баганын recall 99.0% | гаралт алга | — | ⚠ | D3 build_report / schema-linking шинжилгээ хэрэгтэй |
| B-33 | Chapters/Ch3_Data.tex:68-69 | S1–S4: 629, 2 516, 64, 480 | гаралт алга | — | ⚠ | scripts/t2s_inv/build_sft.py-ийн гаралт хэрэгтэй |
| B-34 | Chapters/Ch3_Data.tex:76,153 | 123 засвар (MT v2 сохор хяналт) (×2) | MT v2 өгөгдөл/хяналт локалд алга (data/ хавтас байхгүй) | — | ⚠ | |
| B-35 | Chapters/Ch3_Data.tex:86 (tab:mt-data) | 2 828 хос (val 287), 8 домэйн | алга | — | ⚠ | data/mt/v2/pairs.jsonl хэрэгтэй |
| B-36 | Chapters/Ch3_Data.tex:87 (tab:mt-data) | 123 хэллэг | алга | — | ⚠ | |
| B-37 | Chapters/Ch3_Data.tex:88 (tab:mt-data) | 256 минимал хос | алга | — | ⚠ | |
| B-38 | Chapters/Ch3_Data.tex:90; Chapters/Ch4_Model.tex:131 | 8 601 мөр (×2) | алга | — | ⚠ | data/mt/v2/sft/sft_madlad.jsonl эсвэл madlad_m1/t2s_meta.json (records) хэрэгтэй |
| B-39 | Chapters/Ch3_Data.tex:91 (tab:mt-data) | 150 хос | алга | — | ⚠ | |
| B-40 | Chapters/Ch3_Data.tex:99 | 8 домэйн | dev/test/fresh: 8 домэйн | evalset/dev.jsonl; evalset/MANIFEST.json | ✅ | |
| B-41 | Chapters/Ch3_Data.tex:102 | 8 test-suite хуулбар | build/testsuite.json 8 DB (nbfi_ts1–ts8); testsuite_build.json validation_failed 0 ×8; db.testsuite.count 8 | build/testsuite.json; build/testsuite_build.json | ✅ | |
| B-42 | Chapters/Ch3_Data.tex:102 | бие даасан 4 хянагч agent | машин бичлэг алга | — | ⚠ | |
| B-43 | Chapters/Ch3_Data.tex:114 (tab:evalset dev) | 300; 224; 38; 38; 57/121/46; 56; 271 | evalset/dev.jsonl-ээс: бүгд таарсан; MANIFEST.json ижил; run: dev n=300 (224/38/38), dev/A1 mixed n=56 | evalset/dev.jsonl; evalset/MANIFEST.json; results/runs/dev/A1/arctic-r1-7b__mixed__s0.jsonl | ✅ | Хүндрэлийн багана зөвхөн хариулах боломжтой асуултаар (бүх 300-аар 89/165/46) — толгойд заагаагүй |
| B-44 | Chapters/Ch3_Data.tex:115 (tab:evalset test) | 200; 151; 24; 25; 38/82/31; 38; 177 | evalset/test.jsonl: бүгд таарсан; MANIFEST ижил; run test n=200 (151/24/25) | evalset/test.jsonl; evalset/MANIFEST.json | ✅ | Хүндрэл мөн зөвхөн хариулах боломжтой (бүгдээр 59/110/31) |
| B-45 | Chapters/Ch3_Data.tex:128-135 (tab:eval-examples) | 2025 (BETWEEN '2025-01-01' AND '2025-12-31'); 2021; 2026-01-01 … 2026-06-30, 'MOBILE' | dev A001 (easy, gold яг ийм), C045 (hard, 2 CTE), A003 (холимог хувилбар яг таарсан; gold channel='MOBILE', 2026-01-01..2026-06-30), C056 (боломжгүй, PII), A058 (хоёрдмол) | evalset/dev.jsonl | ✅ | |
| B-46 | Chapters/Ch3_Data.tex:148 (tab:quality) | 500 × (үндсэн DB + 8): 0 алдаа; oracle EX 100% | 500 = 300 + 200 ✅; 8 ✅; «0 алдаа / 100%» — check-gold гаралт алга | build/testsuite.json | ⚠ | `t2s check-gold … --testsuite` гаралт хэрэгтэй |
| B-47 | Chapters/Ch3_Data.tex:149-150 (tab:quality) | ойролцоо давхардал 0; SQL загвараар бараг ижил 6 (test) | MANIFEST.json near_duplicates: dev_vs_test [], examples_vs_eval [] ✅ (зөвхөн 160 жишээ, 2026-10-15); «6» — гаралт алга | evalset/MANIFEST.json | ⚠ | 195/280 жишээний давхардлын гаралт ба «6»-гийн эх үүсвэр хэрэгтэй |
| B-48 | Chapters/Ch3_Data.tex:151 (tab:quality) | 425 багана, 45 нэр томьёо; 0 зөрчил | 425 ✅; 45 ✅; «0 зөрчил» — шалгалтын гаралт алга | knowledge/semantic_model.yaml; knowledge/glossary.yaml | ⚠ | |
| B-49 | Chapters/Ch3_Data.tex:31-32,152 | Жишээний сан (635): DB дээр 0 алдаа (×2) | 635 ✅; «0 алдаа» — гаралт алга | knowledge/examples*.jsonl | ⚠ | |
| B-50 | Chapters/Ch3_Data.tex:154 (tab:quality) | S2 статик шалгалт 100% | алга | — | ⚠ | |
| B-51 | Chapters/Ch3_Data.tex:160-161 | fresh 400 (8 × 50; 304/48/48), 2026-11-01-ний дараа | fresh.jsonl: 400, 8 домэйн × 50, 304/48/48; fresh run n=400 (304/48/48); git af8066c (2026-11-02) «Fresh 400-question eval set» | evalset/fresh.jsonl; results/runs/fresh/M1s5/arctic-r1-7b__mn__s0.summary.json | ✅ | |
| B-52 | Chapters/Ch3_Data.tex:161-163 | fresh2 304 (8 × 38; 232/40/32) | n=304, 232/40/32; summary by_domain: 8 домэйн × 29 хариулах = 232 | results/runs/fresh2/M1s7e/arctic-r1-7b__mn__s0.summary.json | ✅ | Домэйн тус бүрийн нийт 38 = 304/8; хариулахгүй асуултын домэйн хуваарийг битүүмжилсэн файлгүйгээр шалгах боломжгүй |
| B-53 | Chapters/Ch3_Data.tex:164-165 | fresh3 304 (8 × 38; 232/40/32) | n=304, 232/40/32; by_domain 8 × 29 | results/runs/fresh3/M1s8e/arctic-r1-7b__mn__s0.summary.json | ✅ | B-52-тай ижил анхааруулга |
| B-54 | Chapters/Ch3_Data.tex:165 | fresh3 gold алдаа 0 | гаралт алга | — | ⚠ | |
| B-55 | Chapters/Ch3_Data.tex:168-169 | d5: 2 552 (1 485 + 930 + 137) | 1 485 + 930 + 137 = 2 552 ✅ (дотоод); өгөгдөл алга (build/synth_own/candidates.jsonl 2 779 нэр дэвшигч — шууд харьцуулах боломжгүй) | — | ⚠ | own_d5 өгөгдөл хэрэгтэй |
| B-56 | Chapters/Ch3_Data.tex:169 | d6: 740 асуулт, алдааны 7 төрөл | алга | — | ⚠ | |
| B-57 | Chapters/Ch3_Data.tex:169-170 | d7 568; d8 512 | build/d7/own_d7_clean.jsonl 568 мөр (түүхий own_d7 581, train_q7 618); build/train_q8/train_q8.jsonl 512, build/d8/exec_stats.json in=512 | build/d7/own_d7_clean.jsonl; build/train_q8/train_q8.jsonl; build/d8/exec_stats.json | ✅ | d7-ийн 568 нь шалгалтын дараах, d8-ийн 512 нь шалгалтын өмнөх тоо (дараа нь 472) — l.170-ийн «шалгаад … хассан»-тай уялдуулах |
| B-58 | Chapters/Ch3_Data.tex:177 | 500 (fresh 400, fresh2 304, fresh3 304) | run-уудын n | runs_metrics.md | ✅ | |
| B-59 | Chapters/Ch4_Model.tex:16 | англи 43/300, кирилл 4/300 | 43/300; 4/300 | results/runs/dev/A1/arctic-r1-7b__en__s0.jsonl; results/runs/dev/A1/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| B-60 | Chapters/Ch4_Model.tex:21 (tab:a-group гарчиг) | dev 300, Kaggle T4 | n=300; A7 2026-10-16 20:27–21:02 үүсгэсэн, сервер: fp16, TP 2, «FA2 … compute capability >= 8» (T4) | build/logs/vllm_arctic-r1-7b_20261016_185525.log | ✅ | A1/A6 (09:30–12:11)-ийн серверийн лог локалд алга; хурд ижил төстэй |
| B-61 | Chapters/Ch4_Model.tex:27 | A1: 4 (1.3%) | 4/300 = 1.33% (sqlite_native, describe=false) | results/runs/dev/A1/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| B-62 | Chapters/Ch4_Model.tex:28 | A2: 43 (14.3%) | 43/300 = 14.33% (variant en) | results/runs/dev/A1/arctic-r1-7b__en__s0.jsonl | ✅ | |
| B-63 | Chapters/Ch4_Model.tex:29 | A3: 0 | 0/300 (variant latin) | results/runs/dev/A1/arctic-r1-7b__latin__s0.jsonl | ✅ | |
| B-64 | Chapters/Ch4_Model.tex:30 | A6: 6 (2.0%) | 6/300 = 2.00% (postgres_prompt) | results/runs/dev/A6/arctic-r1-7b__mn__s0.jsonl | ✅ | __smoke (10 асуулт) файлыг тооцоогүй |
| B-65 | Chapters/Ch4_Model.tex:31 | A7: 7 (2.3%) | 7/300 = 2.33% (sqlite_transpile) | results/runs/dev/A7/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| B-66 | Chapters/Ch4_Model.tex:36-37 | r = 32, α = 64, бүх linear, LR 2×10⁻⁴, cosine, 2 epoch; A100 bf16 | sft_defaults: lora_r 32, lora_alpha 64, all-linear, learning_rate 2.0e-4, cosine, epochs 2, bf16 true | config/training.yaml | ✅ | Тохиргооны файл. d5 (1e-4), d6 (5e-5), d7/d8 (1e-4, warmup 0.05)-д LR өөр — ерөнхий өгүүлбэр тэдгээрт хамаарахгүй |
| B-67 | Chapters/Ch4_Model.tex:38 | T4 дээр vLLM-ийн LoRA горим ~3 дахин удаан | dev/A7 (суурь) wall 2 125.8 с vs dev/C1 (--lora-modules c1–c3, T4×2) 6 702.9 с / 300 асуулт; prompt токен ижил (1 115 347), гаралт ойролцоо (782 vs 701) → 3.15× (C2 2.72×, C3 3.16×) | results/runs/dev/A7/arctic-r1-7b__mn__s0.meta.json; results/runs/dev/C1/arctic-r1-7b__mn__s0.meta.json; build/logs/vllm_arctic-r1-7b_20261017_100647.log | ✅ | |
| B-68 | Chapters/Ch4_Model.tex:52 (tab:training C1) | 380 алхам, ~1 ц 55 мин | сургалтын лог алга | — | ⚠ | Modal-ын trainer_state.json/лог хэрэгтэй |
| B-69 | Chapters/Ch4_Model.tex:55 (tab:training D2) | 3 756 мөр; 470 алхам, ~2.25 ц | алга | — | ⚠ | Дотоод: d2 жор (batch 1 × GA 16, 2 epoch) → ceil(3756/16)=235 × 2 = 470 тууштай |
| B-70 | Chapters/Ch4_Model.tex:56 (tab:training D3) | 112/116 алхам, loss 0.555 | алга | — | ⚠ | |
| B-71 | Chapters/Ch4_Model.tex:57 (tab:training d5) | 2 552 асуулт (5 010 мөр); 2 эпох; loss 0.249 | 2 эпох ✅ (training.yaml d5); бусад алга | config/training.yaml | ⚠ | |
| B-72 | Chapters/Ch4_Model.tex:58 (tab:training d6) | 740 (1 028 мөр); 116/130 алхам (checkpoint-100) | алга | — | ⚠ | Дотоод: ceil(1028/16)=65 × 2 = 130 (1 028 нь сургалтын мөр бол; d6 eval_share 0.05) |
| B-73 | Chapters/Ch4_Model.tex:59 (tab:training d7) | 568 (797 мөр); 100 алхам, 5.2 ц, loss 0.130 | 568 ✅ (build/d7/own_d7_clean.jsonl); 797, 100, 5.2, 0.130 алга | build/d7/own_d7_clean.jsonl | ⚠ | Дотоод: DDP 2 × GA 8 = 16 → ceil(797/16)=50 × 2 = 100 тууштай |
| B-74 | Chapters/Ch4_Model.tex:60 (tab:training d8) | 512 (шалгалтын дараа 472; 622 мөр); 78 алхам (2 эпох); loss ≈ 0.09 | 512 ✅; 472 ✅ (own_d8_clean.jsonl); 622 ✅ (d8__arctic-r1-7b.jsonl; build_report samples 622); 2 эпох ✅ (training.yaml); 78 — ceil(622/16)=39 × 2 = 78 тууштай боловч global_step алга; loss алга | build/d8/build_report.json; build/d8/exec_stats.json; build/d8/own_d8_clean.jsonl | ⚠ | |
| B-75 | Chapters/Ch4_Model.tex:68 | I бүлэг: 160 → 579 | index 160 (build/index) → 579 (index_plus_dev) | results/runs/dev/I3/arctic-r1-7b__mn__s0.meta.json | ✅ | |
| B-76 | Chapters/Ch4_Model.tex:68 | Нийт 131 нэрлэсэн тохиргоо | experiments.yaml runs: 134 (HEAD 1b9634b); энэ өгүүлбэр орсон 7c1740c-д 133; sqrl-only A5, F10-ыг хасвал HEAD-д 132 | config/experiments.yaml (git show 7c1740c:config/experiments.yaml) | ❌ | Хуучирсан тоо эсвэл өөр тодорхойлолт; Ch5_System.tex:194, Conclusion.tex:65-д ч 131 |
| B-77 | Chapters/Ch4_Model.tex:78 (tab:bc-group B1) | 11 (3.7%) | алга (11/300 = 3.67 дотоод ✅) | — | ⚠ | |
| B-78 | Chapters/Ch4_Model.tex:79 (tab:bc-group B2) | 14 (4.7%) | алга (14/300 = 4.67 ✅) | — | ⚠ | |
| B-79 | Chapters/Ch4_Model.tex:80 (tab:bc-group B4) | 4 жишээ; 22 (7.3%) | fewshot_k 4 ✅ (experiments.yaml B4); 22 алга (7.33 ✅) | config/experiments.yaml | ⚠ | |
| B-80 | Chapters/Ch4_Model.tex:81 (tab:bc-group B5) | 43 (14.3%) | алга (14.33 ✅) | — | ⚠ | |
| B-81 | Chapters/Ch4_Model.tex:82 (tab:bc-group C1) | 9 (3.0%); 7; GPU A100 | 9/300 = 3.00% ✅; 7/224 ✅; GPU: dev үнэлгээ T4×2 дээр (vLLM лог 2026-10-17 10:06: --lora-modules c1,c2,c3, fp16, TP2, «FA2 … compute capability >= 8»; C1 мөрүүд 10:14–12:06) | results/runs/dev/C1/arctic-r1-7b__mn__s0.jsonl; build/logs/vllm_arctic-r1-7b_20261017_100647.log | ❌ | Зөвхөн GPU нүд зөрнө (тоо таарсан): баганад сургалтын GPU (Modal A100) бичигдсэн бололтой, B мөрүүдэд T4 нь үнэлгээний GPU; l.38-ийн «T4 дээр LoRA ~3× удаан» нь яг энэ run |
| B-82 | Chapters/Ch4_Model.tex:83 (tab:bc-group C3) | 30 (10.0%); 26; A100 | нийт 29/300 = 9.67%; хариулах 24/224 = 10.71% (raw 28, strict 28 — 30/26 гаргах тодорхойлолт алга); GPU T4×2 (C1-тэй ижил сервер) | results/runs/dev/C3/arctic-r1-7b__mn__s0.jsonl | ❌ | Нүд: «30 (10.0%)» → 29 (9.7%); «26» → 24; GPU. results/REPORT.md ч 10.7 (= 24/224). Бичгийн алдаа эсвэл локалд байхгүй өөр run |
| B-83 | Chapters/Ch4_Model.tex:84 (tab:bc-group D2) | 47 (15.7%); 37; A100 | алга (47/300 = 15.67 ✅) | — | ⚠ | |
| B-84 | Chapters/Ch4_Model.tex:102 (tab:ablation) | A7 → B5: 2.3 → 14.3, +12.0 | A7 7/300 = 2.33 ✅; B5 алга; Δ 36/300 = 12.0 ✅ | results/runs/dev/A7/arctic-r1-7b__mn__s0.jsonl | ⚠ | |
| B-85 | Chapters/Ch4_Model.tex:103 (tab:ablation) | B5 → D2: 14.3 → 15.7, +1.4 | алга; тайлангийн өөрийн тоогоор 43 → 47: Δ = 4/300 = 1.33 → «+1.3» | — (tab:bc-group-ийн 43, 47) | ❌ | Дотоод зөрүү: +1.4 нь бөөрөнхийлсөн хувиудын зөрүү (15.7 − 14.3); бусад мөр яг Δ ашигласан (D2 → D2 fix: 11/300 = 3.67 → +3.7; бөөрөнхийлсний зөрүү 3.6 байх байсан) |
| B-86 | Chapters/Ch4_Model.tex:104 (tab:ablation) | D2 → D2 fix: 15.7 → 19.3, +3.7 | алга; 47 → 58: 3.67 ✅ дотоод | — | ⚠ | |
| B-87 | Chapters/Ch4_Model.tex:105 (tab:ablation) | D2 fix → D2 tr: 19.3 → 27.0, +7.7 | алга; 58 → 81: 7.67 ✅; 81 нь † тайлбартай таарна | — | ⚠ | |
| B-88 | Chapters/Ch4_Model.tex:106 (tab:ablation) | D2 → H1: 15.7 → 24.7, +9.0 | алга; 47 → 74: 9.0 ✅ | — | ⚠ | |
| B-89 | Chapters/Ch4_Model.tex:107 (tab:ablation) | H1 → H4: 24.7 → 36.7, +12.0 | алга (dev/H4 байхгүй; test/H4 зөвхөн 180 асуулттай __t4); 74 → 110: 12.0 ✅ | — | ⚠ | |
| B-90 | Chapters/Ch4_Model.tex:108 (tab:ablation) | H4 → E1: 36.7 → 37.0, +0.3 | алга; 110 → 111: 0.33 ✅ | — | ⚠ | |
| B-91 | Chapters/Ch4_Model.tex:109 (tab:ablation) | E1 → E2: 37.0 → 41.0, +4.0 | E2 dev 123/300 = 41.0 ✅; E1 алга; Δ 12/300 = 4.0 ✅ | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ⚠ | |
| B-92 | Chapters/Ch4_Model.tex:110 (tab:ablation) | E2 → E3c: 41.0 → 45.7, +4.7 | E2 ✅; dev/E3c алга; Δ 14/300 = 4.67 ✅ | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ⚠ | |
| B-93 | Chapters/Ch4_Model.tex:111 (tab:ablation) | E2 → E4: 41.0 → 53.0, +12.0 | E2 ✅; dev/E4 алга; Δ 36/300 = 12.0 ✅ | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ⚠ | |
| B-94 | Chapters/Ch4_Model.tex:114-115 | test дээр +6.5; үүний 2.0 нь dev-д тохиолдоогүй хоёр түлхүүр үгээс | test E2 77/200 = 38.5 → E4 90/200 = 45.0: +6.5 ✅; E2→E4: +14/−1; «таамаг» (future): A053, K062, X052 ба «өрсөлдөгч» (missing_data): L057 — 4 асуулт E2, E4f-д буруу, E4-д зөв; хоёр үг dev-ийн question_mn-д 0 удаа → 4/200 = 2.0 ✅ | results/runs/test/E2/arctic-r1-7b__mn__s1__h_H4.jsonl; results/runs/test/E4/…; results/runs/test/E4f/…; src/mn_text2sql/pipeline/selection.py (REFUSE_RULES) | ✅ | |
| B-95 | Chapters/Ch4_Model.tex:116-117 | хариулах EX 44.6 → 39.3% | E2 dev 100/224 = 44.64 ✅; dev/E3c алга (39.3% = 88/224 байх) | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ⚠ | test/E3c (meta-гүй) 59/151 = 39.07 — dev-ийн утга биш |
| B-96 | Chapters/Ch4_Model.tex:117 | үргэлж тодруулдаг систем dev-д 25.3% | (38 боломжгүй + 38 хоёрдмол)/300 = 25.33% (тодруулга хоёуланд нь зөв) | evalset/dev.jsonl (категори); тодорхойлолт | ✅ | |
| B-97 | Chapters/Ch4_Model.tex:117-119 | B5 tr → D2 tr: 82 → 81 (+12/−13, p = 1.0; хариулах +12/−11) | алга; дотоод: 82 + 12 − 13 = 81 ✅; exact binomial n=25, k=12 → p = 1.0 ✅; n=23, k=11 → 1.0 | — | ⚠ | |
| B-98 | Chapters/Ch4_Model.tex:127 | нэр томьёоны орчуулга ≤6 мөр | term_hints(limit=6) | src/mn_text2sql/pipeline/translate_terms.py | ✅ | Код |
| B-99 | Chapters/Ch4_Model.tex:128 | 500 асуултын маск 122 → 37 | qwen3.5-9b.t2 кэш локалд алга (эх: docs/WORKLOG.md 2026-10-20 Colab) | — | ⚠ | |
| B-100 | Chapters/Ch4_Model.tex:143 (tab:mt-hparams) | 4 бит NF4, double quant; тооцоолол fp32 | BitsAndBytesConfig(load_in_4bit, nf4, double_quant, compute fp32) | scripts/mt/train_mt.py:131-132 | ✅ | Код |
| B-101 | Chapters/Ch4_Model.tex:144 (tab:mt-hparams) | r = 32, α = 64, dropout 0.05; q, k, v, o, wi_0, wi_1, wo | --r 32 (анхдагч), lora_alpha = 2r = 64, dropout 0.05, SEQ2SEQ_TARGETS; M1 команд дарж бичээгүй | scripts/mt/train_mt.py; scripts/server/run_plan_l4.sh:679 | ✅ | Код/тохиргоо |
| B-102 | Chapters/Ch4_Model.tex:145 (tab:mt-hparams) | LR 3×10⁻⁴, cosine, warmup 3%, 2 epoch (270 алхам) | LR 3e-4 ✅; cosine ✅; 2 epoch ✅; warmup: код 0.03 × нэг GPU-гийн алхам = int(0.03 × 538) = 16 алхам (бодит 270-ийн ≈5.9%); 270 — t2s_meta.json global_step алга (ceil(8601/64) × 2 = 270 тууштай) | scripts/mt/train_mt.py; scripts/server/run_plan_l4.sh:679 | ⚠ | «warmup 3%» нэрлэсэн; DataParallel-д бодит хувь ≈6% (train_mt.py docstring-д ч дурдсан) |
| B-103 | Chapters/Ch4_Model.tex:146 (tab:mt-hparams) | 4 × GA 8 × 2 GPU = 64 (epoch-д 135), дээд урт 256; batch 16 | --batch 4 --grad-acc 8 ✅; DataParallel 2×T4 → 64 ✅ (docstring «M1: 4 × 2 × grad-acc 8 = 64»); --max-len 256 ✅; --batch анхдагч 16 ✅; 135 = ceil(8601/64) — лог алга | scripts/mt/train_mt.py; scripts/server/run_plan_l4.sh:679 | ⚠ | |
| B-104 | Chapters/Ch4_Model.tex:147 (tab:mt-hparams) | 94.4 сая (нийтийн 3.1%) | print_trainable_parameters гаралт алга | — | ⚠ | Kaggle Version 16-ийн лог хэрэгтэй |
| B-105 | Chapters/Ch4_Model.tex:148 (tab:mt-hparams) | val 287 хос; beam 4 | beam 4 ✅ (train_mt.py num_beams=4; build/translations/m1_madlad_*.meta.json beams 4); 287 алга | build/translations/m1_madlad_improved.meta.json | ⚠ | |
| B-106 | Chapters/Ch4_Model.tex:153 | 2026-10-26, Version 16, 3.7 цаг, loss 43.3 → 7.9 | лог алга; тууштай: m1_madlad_improved кэш ашигласан dev/M1a 2026-10-26T15:25Z эхэлсэн | results/runs/dev/M1a/arctic-r1-7b__mn__s0.meta.json | ⚠ | |
| B-107 | Chapters/Ch4_Model.tex:157 | T4-ийн 15 GB | serving.gpu «Tesla T4, 15360 MiB» | results/runs/fresh/M1s7e/arctic-r1-7b__mn__s0.meta.json | ✅ | l.38-ийн «16 GB» нь нэрлэсэн багтаамж (📚) |
| B-108 | Chapters/Ch4_Model.tex:164-165 | RAG 12.0; орчуулга ижил кодоор 7.7 | B5, D2 fix, D2 tr алга (дотоод: 36/300, 23/300 ✅) | — | ⚠ | |
| B-109 | Chapters/Ch4_Model.tex:165 | нэмэлт сургалт 1.4 хувь (ижил кодоор 82 → 81) | 43 → 47: 1.33 → «1.3»; 82 → 81 алга | — | ❌ | B-85-тай ижил дотоод зөрүү |
| B-110 | Chapters/Ch4_Model.tex:166 | dev-ийн chrF++ 53.5 → 74.8 (M1) | MT гаралт алга | — | ⚠ | 74.8 нь M1-ийн val chrF++ (run_plan_l4.sh:1986 тайлбар; Ch4 l.133 «val хосоор chrF++»), энд «dev-ийн» гэжээ — шошгыг тодруулах |

#### Локалд байхгүй гаралт (⚠-ийн шалтгаан)
- dev/B1, dev/B2, dev/B4, dev/B5 (бүхэл хавтас) — хамааралтай мөр: B-22, B-77, B-78, B-79, B-80, B-84, B-108
- dev/D2, «D2 fix», «D2 tr», «B5 tr» (бүхэл хавтас) — B-22, B-83, B-85, B-86, B-87, B-88, B-97, B-108, B-109
- dev/H1, dev/H4 (бүхэл хавтас; test/H4 зөвхөн 180 асуулттай __t4, summary/meta-гүй) — B-4, B-22, B-88, B-89, B-90
- dev/E1, dev/E3c, dev/E4 (бүхэл хавтас; test/E3c meta-гүй) — B-90, B-91, B-92, B-93, B-95
- A100 дээрх serving бичлэг (бодит vLLM аргумент; хуучин meta-д зөвхөн models.yaml-ийн анхдагч) ба нэг GPU-тэй serving — B-3, B-13
- Qwen3.5-9B орчуулгын кэш ба meta (qwen3.5-9b, qwen3.5-9b.fix, qwen3.5-9b.t2) — B-15, B-99
- Синтетик DB-ийн мөрийн тооны гаралт (datagen лог / DB count) — B-18
- Сургалтын лог / trainer_state.json / t2s_meta.json / build_report: c1, d2, d3, d5, d6, d7, d8 (Modal, Vast, Kaggle-ийн output) — B-29, B-31, B-32, B-68–B-74
- t2s_inv (S1–S4) build гаралт — B-33
- MT v2 өгөгдөл (data/mt/v2/: pairs.jsonl, sft_madlad.jsonl, хэллэг, минимал хос, хүний хуудас) ба MADLAD M1 сургалтын output (/kaggle/working/mt/madlad_m1/t2s_meta.json, val_report.json), M0/M1 mt_score — B-34–B-39, B-102–B-106, B-110
- Gold / мэдлэгийн сан / жишээний шалгалтын гаралт (check-gold dev+test+fresh3, knowledge↔DB, 635 жишээ гүйцэтгэх, S2 статик шалгалт, «SQL загвараар бараг ижил 6») — B-46–B-50, B-54
- d5, d6 өөрийн DB-ийн өгөгдөл — B-55, B-56, B-71, B-72
- 4 хянагч agent-ийн бичлэг — B-42
- 2026-11-01-ний урьдчилан бүртгэлийн баримт — B-6

#### 📚 Ном зүйн тоо (04-citations-д шалгана)
- Chapters/Ch2_Method.tex:160 — «~7B параметр» (Qwen2.5-Coder-7B-Instruct суурь) — hui_2024_qwen25_coder; snowflake_2025_arctic_card
- Chapters/Ch2_Method.tex:162 — «BIRD test 68.5% EX» — yao_2025_arctic_text2sql_r1
- Chapters/Ch2_Method.tex:170-171 — LoRA «7B загварыг нэг GPU дээр сургах»; QLoRA «4 бит» — hu_2022_lora; dettmers_2023_qlora
- Chapters/Ch2_Method.tex:179-180 — MADLAD «400 гаруй хэлний өгөгдөл» — kudugunta_2023_madlad
- Chapters/Ch2_Method.tex:196 — Qwen3.5-9B «~9B» — загварын карт (иш татаагүй)
- Chapters/Ch2_Method.tex:197 — MADLAD-400-3B-MT «Encoder–decoder (T5), ~3B» — kudugunta_2023_madlad
- Chapters/Ch4_Model.tex:38 — T4 «16 GB» — NVIDIA T4-ийн үзүүлэлт (run meta-д 15 360 MiB; l.157 «15 GB»-тай зөрөхгүй: нэрлэсэн vs ашиглах боломжтой)
- Chapters/Ch4_Model.tex:41 — Kaggle-ийн сесс «12 цаг» — Kaggle платформын хязгаар

#### Тоолол
✅ 47 · ❌ 6 · ⚠ 57 (110 мөр); шалгасан нийт тоо: 312

### C — Chapters/Ch6_Results.tex мөр 1–340 (§«SQL үүсгэх загварын үр дүн»: tab:dev-full, fig:ladder, tab:test, tab:mcnemar-dev, tab:mcnemar, tab:errors, tab:by-domain, tab:sql-structure, tab:err-cause, проз)

Аргачлал: тоо бүрийг `results/runs/<split>/<config>/` дахь JSONL-ээс (runs_metrics.md/json, mcn.py, өөрийн stdlib скрипт `scratchpad/ledger/c_work/checks.py`, `checks2.py`, `pcheck.py`) дахин тооцов. «нийт» McNemar = mcn.py `all_field` (бүх файлд `all_overall`-тай ижил), «хариулах» = `answerable`. Локалд байхгүй мөрийн хувьд **дотоод уялдааг** (тоо ↔ %, ангиллын нийлбэр, McNemar-ын +/− ↔ хүснэгтийн тоо, +/− ↔ яг binomial p) шалгаж тайлбарт бичив — эдгээр нь ⚠ хэвээр. Тайлангийн бүх p-утга +/−-тойгоо дотооддоо нийцтэй (82 хос шалгасан), бүх CI нь Wilson-той таарсан (bootstrap биш).

| # | Байршил (файл:мөр) | Тайлан дахь тоо | Дахин тооцоолсон | Эх файл | Төлөв | Тайлбар |
|---|---|---|---|---|---|---|
| C-1 | Chapters/Ch6_Results.tex:11-12 | үргэлж тодруулах систем: dev 25.3%, test 24.5% | dev (38+38)/300=76/300=25.33%; test (24+25)/200=49/200=24.50% | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl; results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl (ангиллын тоо) | ✅ | Аналитик: боломжгүй ба хоёрдмол бүх тодруулга зөвд тооцогдоно. |
| C-2 | Chapters/Ch6_Results.tex:17, 27 | Dev 300 = 224 / 38 / 38 | n=300; 224/38/38 | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl (300-тай бүх dev файл ижил) | ✅ | |
| C-3 | Chapters/Ch6_Results.tex:29 | Үргэлж тодруулах (dev): 76 (25.3%), 0 (0%), 38, 38 | 76/300=25.33%; 0/224; 38; 38 | (аналитик) dev ангиллын тоо | ✅ | Ийм run файл байхгүй, ангиллын тооноос шууд гарна. |
| C-4 | Chapters/Ch6_Results.tex:31 | D2: 47 (15.7%), 37 (16.5%), 0, 10, A100 | дотоод: 47/300=15.67%; 37/224=16.52%; 37+0+10=47 | — (results/runs/dev/D2/ алга) | ⚠ | REPORT.json-д D2 ex=null («хийгдээгүй») — туслах нотолгоо алга. D2→D2 fix, D2→H4 McNemar-тай уялдаатай. |
| C-5 | Chapters/Ch6_Results.tex:32 | D2 fix: 58 (19.3%), 46 (20.5%), 0, 12 | дотоод: 58/300=19.33%; 46/224=20.54%; 46+0+12=58; 47+13−2=58; 37+10−1=46 | — (dev/D2 fix алга) | ⚠ | |
| C-6 | Chapters/Ch6_Results.tex:33 | D2 tr: 81 (27.0%), 73 (32.6%), 0, 8 | дотоод: 81/300=27.00%; 73/224=32.59%; 73+0+8=81; 58+51−28=81; 46+46−19=73 | — (dev/D2 tr алга) | ⚠ | |
| C-7 | Chapters/Ch6_Results.tex:34 | H1: 74 (24.7%), 47 (21.0%), 17, 10 | дотоод: 74/300=24.67%; 47/224=20.98%; 47+17+10=74 | — (dev/H1 алга) | ⚠ | |
| C-8 | Chapters/Ch6_Results.tex:35 | H4: 110 (36.7%), 82 (36.6%), 16, 12 | дотоод: 110/300=36.67%; 82/224=36.61%; 82+16+12=110; локал dev/I3-аас буцааж: 123−30+17=110, 97−27+12=82 | — (dev/H4 алга) | ⚠ | Локал dev/I3, dev/I3t ба H4→I3/I3t McNemar-тай бүрэн нийцтэй. |
| C-9 | Chapters/Ch6_Results.tex:36 | E1: 111 (37.0%), 86 (38.4%), 14, 11 | дотоод: 111/300=37.00%; 86/224=38.39%; 86+14+11=111; 110+8−7=111; 82+7−3=86 | — (dev/E1 алга) | ⚠ | |
| C-10 | Chapters/Ch6_Results.tex:37 | E2: 123 (41.0%), 100 (44.6%), 13, 10; «8 хувилбар» | 123/300=41.00%; 100/224=44.64%; 13; 10; meta candidates=8 | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | A100 тэмдэглэгээг meta-аар шалгах боломжгүй (serving блок алга). |
| C-11 | Chapters/Ch6_Results.tex:38 | E3c: 137 (45.7%), 88 (39.3%), 30, 19; итгэл < 0.5 | дотоод: 137/300=45.67%; 88/224=39.29%; 88+30+19=137. Босго: test/E3c summary abstain_threshold=0.5, low_conf_action=clarify | — (dev/E3c алга) | ⚠ | 0.5 босгыг test-ийн E3c summary баталсан; dev-ийн тоо локалд алга. |
| C-12 | Chapters/Ch6_Results.tex:39 | E4: 159 (53.0%), 107 (47.8%) | дотоод: 159/300=53.00%; 107/224=47.77% | — (dev/E4 алга) | ⚠ | |
| C-13 | Chapters/Ch6_Results.tex:40 | I3t: 132 (44.0%), 105 (46.9%); «579 жишээ» | 132/300=44.00%; 105/224=46.875%; meta index.meta.examples=579; translation_cache=qwen3.5-9b.fix | results/runs/dev/I3t/arctic-r1-7b__mn__s0.jsonl (+ .meta.json) | ✅ | 46.875→46.9 (.x5 хил). T4-ийг meta-аар шалгах боломжгүй. |
| C-14 | Chapters/Ch6_Results.tex:41 | M1a: 160 (53.3%), 127 (56.7%) | 160/300=53.33%; 127/224=56.70% | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-15 | Chapters/Ch6_Results.tex:42 | M1m: 161 (53.7%), 129 (57.6%), 17, 15 | 161/300=53.67%; 129/224=57.59%; 17; 15 | results/runs/dev/M1m/arctic-r1-7b__mn__s0.jsonl | ✅ | translation_cache=m1_madlad_marked. |
| C-16 | Chapters/Ch6_Results.tex:43 | M1g8: 158 (52.7%), 126 (56.3%), 17, 15; «нэр томьёо 8» | 158/300=52.67%; 126/224=56.25%; 17; 15; meta glossary_k=8 | results/runs/dev/M1g8/arctic-r1-7b__mn__s0.jsonl | ✅ | 56.25→56.3 (.x5 хил). |
| C-17 | Chapters/Ch6_Results.tex:44 | M1ks: 165 (55.0%), 130 (58.0%), 17, 18 | 165/300=55.00%; 130/224=58.04%; 17; 18 | results/runs/dev/M1ks/arctic-r1-7b__mn__s0.jsonl | ✅ | knowledge_select=True. |
| C-18 | Chapters/Ch6_Results.tex:45 | M1r: 184 (61.3%), 127 (56.7%), 33, 24, GPU-гүй | 184/300=61.33%; 127/224=56.70%; 33; 24 | results/runs/dev/M1r/arctic-r1-7b__mn__s0.jsonl | ✅ | summary derived_from=M1a, rule_refuse/clarify=True. |
| C-19 | Chapters/Ch6_Results.tex:46 | M1rr: 164 (54.7%), 131 (58.5%) | 164/300=54.67%; 131/224=58.48% | results/runs/dev/M1rr/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-20 | Chapters/Ch6_Results.tex:47 | M1ens: 176 (58.7%), 137 (61.2%); «5 тохиргоо» | 176/300=58.67%; 137/224=61.16%; summary derived_from=M1rr + extra [M1ks, M1a, M1g8, M1m] = 5 | results/runs/dev/M1ens/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-21 | Chapters/Ch6_Results.tex:48 | M1ensr: 197 (65.7%), 137 (61.2%), 31, 29 | 197/300=65.67%; 137/224=61.16%; 31; 29 | results/runs/dev/M1ensr/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-22 | Chapters/Ch6_Results.tex:50 | M1ip: 164 (54.7%), 129 (57.6%), 19, 16, T4 | 164/300=54.67%; 129/224=57.59%; 19; 16; meta serving.gpu=2×Tesla T4 | results/runs/dev/M1ip/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-23 | Chapters/Ch6_Results.tex:51 | M1fs: 158 (52.7%), 124 (55.4%), 16, 18, T4 | 158/300=52.67%; 124/224=55.36%; 16; 18; 2×Tesla T4 | results/runs/dev/M1fs/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-24 | Chapters/Ch6_Results.tex:52 | M1vf: 167 (55.7%), 132 (58.9%), 20, 15, T4 | 167/300=55.67%; 132/224=58.93%; 20; 15; 2×Tesla T4 | results/runs/dev/M1vf/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-25 | Chapters/Ch6_Results.tex:53 | M1rt: 161 (53.7%), 129 (57.6%), 17, 15, T4 | 161/300=53.67%; 129/224=57.59%; 17; 15; 2×Tesla T4 | results/runs/dev/M1rt/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-26 | Chapters/Ch6_Results.tex:54 | M1ensx (M1ens + M1ip, M1fs, M1vf): 180 (60.0%), 142 (63.4%), 17, 21 | локал dev/M1ensx = 183 (61.00%), 145 (64.73%), 17, 21; дотоод: 180/300=60.0, 142/224=63.39, 142+17+21=180; 176+8−4=180, 137+8−3=142 | — (8 гишүүнтэй хувилбар локалд алга) | ⚠ | dev/M1ensx хавтсын файлын summary extra = 9 гишүүн (M1ks, M1a, M1g8, M1m, M1ip, M1fs, M1vf, **M1lx, M1afx**) = M1ensx2-ын бүрэлдэхүүн (C-29) — хавтсыг x2-оор дарж бичсэн бололтой. M1ensx0/M1ensxr0 = 5 гишүүн. Тайлангийн мөр дотооддоо уялдаатай. |
| C-27 | Chapters/Ch6_Results.tex:56 | M1lx: 160 (53.3%), 128 (57.1%), 17, 15, T4 | 160/300=53.33%; 128/224=57.14%; 17; 15; 2×Tesla T4; translation_cache=m1_madlad_lex2 | results/runs/dev/M1lx/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-28 | Chapters/Ch6_Results.tex:57 | M1afx: 171 (57.0%), 138 (61.6%), 17, 16, T4; «4 засвар» | 171/300=57.00%; 138/224=61.61%; 17; 16; 2×Tesla T4; meta options M1a-аас 4 ялгаатай (extract_fallback, guard_scope, literal_fix, transpile_fix) | results/runs/dev/M1afx/arctic-r1-7b__mn__s0.jsonl | ✅ | dev/M1a_fx (GPU-гүй, M1a-ийн гаралт дээр засвар) = 172/138/17/17 — өөр файл; тайлан GPU run M1afx-ийг зөв ашигласан. |
| C-29 | Chapters/Ch6_Results.tex:58 | M1ensx2: 183 (61.0%), 145 (64.7%), 17, 21 | 183/300=61.00%; 145/224=64.73%; 17; 21; summary extra = M1ensx-ийн 8 + M1lx, M1afx | results/runs/dev/M1ensx/arctic-r1-7b__mn__s0.jsonl | ✅ | Файлын config_id «M1ensx» боловч бүрэлдэхүүн нь M1ensx2. Хавтасны нэр/тайлбарыг засах хэрэгтэй. |
| C-30 | Chapters/Ch6_Results.tex:59 | M1ensE2: 186 (62.0%), 151 (67.4%), 14, 21; «E2-ийн 8 хувилбар», «жин 2» | 186/300=62.00%; 151/224=67.41%; 14; 21; summary derived_from=E2 (cand=8), extra [M1ks, M1a, M1g8, M1m, M1rr, I3t], extra_weight=2 | results/runs/dev/M1ensE2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | extra_weight=2 нь бүх extra гишүүнд үйлчилнэ; «I3t (жин 2)» гэсэн хэллэг ойлгомж муутай. |
| C-31 | Chapters/Ch6_Results.tex:63-64 | § McNemar (хариулах, M1a-тай): M1ip +13/−11, M1fs +19/−22, M1vf +21/−16, M1rt +2/−0, бүгд p ≥ 0.5 | mcn answerable: +13/−11 p=0.839; +19/−22 p=0.755; +21/−16 p=0.511; +2/−0 p=0.500 | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/dev/{M1ip,M1fs,M1vf,M1rt}/arctic-r1-7b__mn__s0.jsonl (mcn.py) | ✅ | |
| C-32 | Chapters/Ch6_Results.tex:63 | § V27 (2026-11-01) | meta: M1ip 2026-10-31T21:15Z … M1rt 2026-11-01T06:16Z (Улаанбаатарын цагаар 11-01 05:15–14:16) | results/runs/dev/{M1ip,M1fs,M1vf,M1rt}/arctic-r1-7b__mn__s0.meta.json | ✅ | UTC-ээр M1ip 10-31-нд эхэлсэн; UTC+8-аар 11-01. |
| C-33 | Chapters/Ch6_Results.tex:64 | M1rt-ийн аврах механизм 0 асуултад идэвхжсэн | `rescued`=None 300/300 (runner.py: sum(c.rescued) or None ⇒ 0); meta rescue_truncated=True | results/runs/dev/M1rt/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-34 | Chapters/Ch6_Results.tex:65 | M1ens → M1ensx +8/−3 (p = 0.23) | локал M1ensx (=x2): +10/−2 p=0.0386; дотоод: binom(8,3)=0.227 | — (8 гишүүнтэй M1ensx алга) | ⚠ | C-26-г үз. |
| C-35 | Chapters/Ch6_Results.tex:66 | ¶ V28 (2026-11-01) | M1lx 2026-11-01T07:11Z–09:23Z; M1afx 09:23Z–11:34Z | results/runs/dev/{M1lx,M1afx}/arctic-r1-7b__mn__s0.meta.json | ✅ | |
| C-36 | Chapters/Ch6_Results.tex:66 | M1a → M1lx +1/−0 (p = 1) | mcn answerable +1/−0 p=1 | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/dev/M1lx/arctic-r1-7b__mn__s0.jsonl | ✅ | нийт +1/−1 (тайланд дурдаагүй). |
| C-37 | Chapters/Ch6_Results.tex:66-67 | M1a → M1afx +11/−0 (p = 9.8·10⁻⁴); «11-ийн 8 нь ижил гаралт дээрх засварын нөлөө» | mcn answerable +11/−0 p=9.77e-4; 11 хожлын 8-д M1a ба M1afx-ийн raw_output байт-тэнцүү (эцсийн sql 11-д ялгаатай); GPU-гүй M1a_fx эдгээрийн 10-ыг давтана | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/dev/M1afx/arctic-r1-7b__mn__s0.jsonl (+ results/runs/dev/M1a_fx/arctic-r1-7b__mn__s0.jsonl) | ✅ | |
| C-38 | Chapters/Ch6_Results.tex:67-68 | M1ens → M1ensx2 +10/−2 (p = 0.039); Bonferroni 0.077 | mcn answerable +10/−2 p=0.0386; 2×0.03857=0.0771 | results/runs/dev/M1ens/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/dev/M1ensx/arctic-r1-7b__mn__s0.jsonl | ✅ | M1ensx файл = x2 бүрэлдэхүүн (C-29). |
| C-39 | Chapters/Ch6_Results.tex:68-69 | M1ens → M1ensE2 +14/−0 (p = 1.2·10⁻⁴) | mcn answerable +14/−0 p=1.22e-4 | results/runs/dev/M1ens/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/dev/M1ensE2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-40 | Chapters/Ch6_Results.tex:72 | Wilson D2 (dev, хариулах) 12.2–21.9% | дотоод: Wilson(37/224)=12.23–21.94 | — (dev/D2 алга) | ⚠ | Тайлангийн 37/224-тэй нийцтэй. |
| C-41 | Chapters/Ch6_Results.tex:72 | Wilson H4 (dev) 30.6–43.1% | дотоод: Wilson(82/224)=30.57–43.09 | — (dev/H4 алга) | ⚠ | |
| C-42 | Chapters/Ch6_Results.tex:72 | Wilson E2 (dev) 38.3–51.2% | Wilson(100/224)=38.28–51.19 (bootstrap 38.39–51.34) | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | Wilson-той таарсан (bootstrap биш) — l.12-ын мэдэгдлийг баталж байна. |
| C-43 | Chapters/Ch6_Results.tex:72 | Wilson M1a (dev) 50.1–63.0% | Wilson(127/224)=50.149–63.02 (bootstrap 50.45–63.39) | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-44 | Chapters/Ch6_Results.tex:86 | fig:ladder (A7, 2.3) | dev/A7 mn: нийт 7/300=2.33% | results/runs/dev/A7/arctic-r1-7b__mn__s0.jsonl | ✅ | кирилл (mn) хувилбар (en=21.3%). |
| C-45 | Chapters/Ch6_Results.tex:86 | fig:ladder (B5, 14.3) | — | — (dev/B5 алга) | ⚠ | REPORT.json B5 ex=null. Хүснэгтэд байхгүй цорын ганц бар. |
| C-46 | Chapters/Ch6_Results.tex:86 | fig:ladder D2 15.7, D2fix 19.3, D2tr 27.0, H4 36.7 | tab:dev-full-ийн нийт %-тай ижил (C-4…C-8) | — (dev/D2, D2 fix, D2 tr, H4 алга) | ⚠ | Дотоод уялдаа таарсан. |
| C-47 | Chapters/Ch6_Results.tex:86 | fig:ladder (E2, 41.0) | 123/300=41.00% | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-48 | Chapters/Ch6_Results.tex:86 | fig:ladder E3c 45.7, E4 53.0 | tab:dev-full-тэй ижил (C-11, C-12) | — (dev/E3c, dev/E4 алга) | ⚠ | |
| C-49 | Chapters/Ch6_Results.tex:87-88 | тасархай шугам «үргэлж тодруулах: 25.3» | 76/300=25.33% | (аналитик) | ✅ | |
| C-50 | Chapters/Ch6_Results.tex:95, 108 | Test 200 = 151 / 24 / 25 | n=200; 151/24/25 | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl (200-тай бүх test файл ижил) | ✅ | |
| C-51 | Chapters/Ch6_Results.tex:95-96 | test нь dev-ээс өөр гэр бүлд (family давхцал 0) | dev 271 family, test 177 family, огтлолцол 0 | evalset/dev.jsonl; evalset/test.jsonl | ✅ | results/runs-аас гадуурх evalset (dev/test битүүмжлээгүй). |
| C-52 | Chapters/Ch6_Results.tex:97 | few-shot санд test-ийн 6 асуулттай бараг ижил SQL загвартай жишээ | — | — | ⚠ | 6 ID нь §validity (l.767)-д жагсаагдсан ч «бараг ижил загвар»-ын шинжилгээний гаралт (examples_plus ↔ test gold SQL) локалд хадгалагдаагүй. |
| C-53 | Chapters/Ch6_Results.tex:110 | Үргэлж тодруулах (test): 49 (24.5%), 0 (0%), 24, 25 | 49/200=24.50%; 0; 24; 25 | (аналитик) test ангиллын тоо | ✅ | |
| C-54 | Chapters/Ch6_Results.tex:112 | D2 (test): 42 (21.0%), 37 (24.5%), 0, 5, A100 | дотоод: 42/200=21.0; 37/151=24.50; 37+0+5=42 | — (results/runs/test/D2/ алга) | ⚠ | |
| C-55 | Chapters/Ch6_Results.tex:113 | H4 (test, A100): 68 (34.0%), 48 (31.8%), 9, 11 | дотоод: 68/200=34.0; 48/151=31.79; 48+9+11=68; локал test/I3-аас буцааж: 75−22+15=68, 60−21+9=48 | — (A100 run алга) | ⚠ | Локалд зөвхөн results/runs/test/H4/arctic-r1-7b__mn__s0__t4.jsonl (180 асуулт, meta/summary-гүй): 65/180 (36.1%), 50/138 (36.2%), 5, 10 — өөр run, харьцуулах боломжгүй. |
| C-56 | Chapters/Ch6_Results.tex:114 | E2 (test): 77 (38.5%), 62 (41.1%), 5, 10, T4 | 77/200=38.50%; 62/151=41.06%; 5; 10 | results/runs/test/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | T4-ийг meta-аар шалгах боломжгүй (serving блок алга; 10 цаг, 183 с/асуулт — T4-тэй нийцтэй). |
| C-57 | Chapters/Ch6_Results.tex:115 | E3c (test): 93 (46.5%), 59 (39.1%), 17, 17, GPU-гүй | 93/200=46.50%; 59/151=39.07%; 17; 17 | results/runs/test/E3c/arctic-r1-7b__mn__s1__h_H4.jsonl (+ summary; meta алга) | ✅ | summary derived_from=E2, abstain_threshold=0.5, low_conf_action=clarify. |
| C-58 | Chapters/Ch6_Results.tex:116 | E4 (test): 90 (45.0%), 64 (42.4%), 10, 16, GPU-гүй | 90/200=45.00%; 64/151=42.38%; 10; 16 | results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | derived_from=E2; vote_filter, rule_refuse, rule_clarify=True. |
| C-59 | Chapters/Ch6_Results.tex:117 | I3t (test): 77 (38.5%), 62 (41.1%), 5, 10; «579 жишээ» | 77/200=38.50%; 62/151=41.06%; 5; 10; index examples=579 | results/runs/test/I3t/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-60 | Chapters/Ch6_Results.tex:118 | I3tr (test): 90 (45.0%), 60 (39.7%), 15, 15 | 90/200=45.00%; 60/151=39.74%; 15; 15 | results/runs/test/I3tr/arctic-r1-7b__mn__s0.jsonl | ✅ | derived_from=I3t. |
| C-61 | Chapters/Ch6_Results.tex:119 | M1a (test): 101 (50.5%), 81 (53.6%), 6, 14 | 101/200=50.50%; 81/151=53.64%; 6; 14 | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-62 | Chapters/Ch6_Results.tex:120 | M1m (test): 102 (51.0%), 82 (54.3%), 6, 14 | 102/200=51.00%; 82/151=54.30%; 6; 14 | results/runs/test/M1m/arctic-r1-7b__mn__s0.jsonl | ✅ | 2×Tesla T4. |
| C-63 | Chapters/Ch6_Results.tex:121 | M1g8 (test): 96 (48.0%), 74 (49.0%), 8, 14 | 96/200=48.00%; 74/151=49.01%; 8; 14 | results/runs/test/M1g8/arctic-r1-7b__mn__s0.jsonl | ✅ | 2×Tesla T4. |
| C-64 | Chapters/Ch6_Results.tex:122 | M1ks (test): 100 (50.0%), 82 (54.3%), 6, 12 | 100/200=50.00%; 82/151=54.30%; 6; 12 | results/runs/test/M1ks/arctic-r1-7b__mn__s0.jsonl | ✅ | 2×Tesla T4. |
| C-65 | Chapters/Ch6_Results.tex:123 | M1r (test): 113 (56.5%), 78 (51.7%), 16, 19 | 113/200=56.50%; 78/151=51.66%; 16; 19 | results/runs/test/M1r/arctic-r1-7b__mn__s0.jsonl | ✅ | derived_from=M1a. |
| C-66 | Chapters/Ch6_Results.tex:124 | M1rr (test): 100 (50.0%), 81 (53.6%), 8, 11 | 100/200=50.00%; 81/151=53.64%; 8; 11 | results/runs/test/M1rr/arctic-r1-7b__mn__s0.jsonl | ✅ | 2×Tesla T4. |
| C-67 | Chapters/Ch6_Results.tex:126 | M1ens (test): 110 (55.0%), 90 (59.6%), 6, 14; «5 тохиргоо» | 110/200=55.00%; 90/151=59.60%; 6; 14; derived_from=M1rr + 4 extra | results/runs/test/M1ens/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-68 | Chapters/Ch6_Results.tex:127 | M1ensr (test): 120 (60.0%), 87 (57.6%), 14, 19 | 120/200=60.00%; 87/151=57.62%; 14; 19 | results/runs/test/M1ensr/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-69 | Chapters/Ch6_Results.tex:129 | M1ensE2 (test): 109 (54.5%), 90 (59.6%), 5, 14 | 109/200=54.50%; 90/151=59.60%; 5; 14 | results/runs/test/M1ensE2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-70 | Chapters/Ch6_Results.tex:133-135 | † бүрэлдэхүүн dev-тэй ижил (M1rr + M1ks, M1a, M1g8, M1m); «Kaggle, 2026-10-31» | test/M1ens summary derived_from=M1rr, extra=[M1ks, M1a, M1g8, M1m] (= dev); test M1ks/M1rr/M1g8/M1m meta started 2026-10-31 11:39–16:50Z, serving.gpu=2×Tesla T4 | results/runs/test/{M1ens,M1ks,M1rr,M1g8,M1m}/arctic-r1-7b__mn__s0.{summary,meta}.json | ✅ | |
| C-71 | Chapters/Ch6_Results.tex:136 | ‡ dev-д E4 159 > E3c 137 | — | — (dev/E3c, dev/E4 алга) | ⚠ | tab:dev-full-тэй нийцтэй. |
| C-72 | Chapters/Ch6_Results.tex:136-137 | * «таамаг», «өрсөлдөгч» dev-д 0, зөвхөн test-ийн 4 асуултад | cyr_key(question_mn) скан: dev 0/300; test 4/200 (A053, K062, X052 — «таамаг»; L057 — «өрсөлдөгч»), 4 бүгд unanswerable; E4 4-ийг refused, E2/E4f answered | evalset/dev.jsonl; evalset/test.jsonl; results/runs/test/{E2,E4,E4f}/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | Дүрмийн regex: src/mn_text2sql/pipeline/selection.py REFUSE_RULES (v1). |
| C-73 | Chapters/Ch6_Results.tex:137-138 | * dev-д дэмжлэгтэй үгээр E4 ба I3tr 86 (43.0%), M1ensr ≈117 (58.5%), M1r 109–113 | Дахин бүтээлт: 2 үггүйгээр эдгээр 4 асуултад өөр v1 дүрэм ажиллахгүй; 4-ийн үр дүнг дүрэмгүй эх хувилбараар солиход E4 (E4f) 90→86 (43.0%), I3tr (I3t) 90→86 (43.0%), M1ensr (M1ens) 120→117 (58.5%), M1r (M1a) 113→109 (54.5%) | results/runs/test/{E4,E4f}/arctic-r1-7b__mn__s1__h_H4.jsonl; results/runs/test/{I3tr,I3t,M1ensr,M1ens,M1r,M1a}/arctic-r1-7b__mn__s0.jsonl | ❌ | Таамаглал: E4f = E4 дүрэмгүй (summary-аар батлагдсан); I3tr-д I3t-г эх гэж авсан. test/M1a-ийн 4 асуултын гаралт одоо локалд бий (бүгд answered, буруу) тул M1r-ийг **109** гэж нарийсгаж болно (§validity l.760-ийн «локалд алга» хуучирсан). **[Зохицуулагч: ✅→❌ — I3tr-ийн нүд: E-27-ийн дахин тооцоолол — 2 үггүй үед I3tr-ийн санал шүүлт A053, K062-оос татгалзана (тэдгээртэй ижил result_hash-тай бусад I3t хариултаас I3tr 6/6 ба 1/1-ийг татгалзсан), зөвхөн X052, L057 оноо алдана → 88 (44.0%), 86 биш. E4 86, M1ensr ≈117 ✅; M1r 109–113 муж зөв (яг 112)]** |
| C-74 | Chapters/Ch6_Results.tex:138-139 | Wilson D2 (test, хариулах) 18.3–31.9% | дотоод: Wilson(37/151)=18.33–31.94 | — (test/D2 алга) | ⚠ | |
| C-75 | Chapters/Ch6_Results.tex:139 | Wilson E4 (test) 34.8–50.4% | Wilson(64/151)=34.79–50.36 (bootstrap 34.44–50.33) | results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-76 | Chapters/Ch6_Results.tex:139 | Wilson M1a (test) 45.7–61.4% | Wilson(81/151)=45.70–61.41 (bootstrap 47.02–61.59) | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-77 | Chapters/Ch6_Results.tex:139 | Wilson M1ens (test) 51.6–67.1% (нийт 48.1–61.7%) | Wilson(90/151)=51.63–67.10; нийт Wilson(110/200)=48.08–61.74 | results/runs/test/M1ens/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-78 | Chapters/Ch6_Results.tex:140-141 | ¶ test дээр нэг удаа (2026-11-01, V28) | test/M1ensE2 meta нь E2-ийн 2026-10-17/18 огноог өвлөсөн | results/runs/test/M1ensE2/arctic-r1-7b__mn__s1__h_H4.meta.json | ⚠ | Дахин сонголтын огноо meta/summary-д бүртгэгдээгүй. |
| C-79 | Chapters/Ch6_Results.tex:141 | Dev +14/−0; test M1ens → M1ensE2 хариулах +9/−9, нийт +9/−10 (p = 1) | dev mcn +14/−0 (C-39); test mcn answerable +9/−9 p=1; all_field +9/−10 p=1 | results/runs/test/M1ens/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/test/M1ensE2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-80 | Chapters/Ch6_Results.tex:154 | dev B5 tr → D2 tr: нийт +12/−13 (1.0); хариулах +12/−11 (1.0) | дотоод: p=1.0; 1.0 | — (dev/B5 tr, dev/D2 tr алга) | ⚠ | |
| C-81 | Chapters/Ch6_Results.tex:155 | dev D2 → D2 fix: +13/−2 (0.007); +10/−1 (0.012) | дотоод: p=0.00739; 0.0117; 47+13−2=58; 37+10−1=46 | — (dev/D2, dev/D2 fix алга) | ⚠ | |
| C-82 | Chapters/Ch6_Results.tex:156 | dev D2 fix → D2 tr: +51/−28 (0.013); +46/−19 (0.0011) | дотоод: p=0.0128; 0.00109; 58+51−28=81; 46+46−19=73 | — | ⚠ | |
| C-83 | Chapters/Ch6_Results.tex:157 | dev D2 → H4: +77/−14 (10⁻¹¹); +54/−9 (6×10⁻⁹) | дотоод: p=1.05e-11; 6.11e-9; 47+77−14=110; 37+54−9=82 | — | ⚠ | |
| C-84 | Chapters/Ch6_Results.tex:158 | dev H4 → E1: +8/−7 (1.0); +7/−3 (0.34) | дотоод: p=1; 0.344; 110+8−7=111; 82+7−3=86 | — | ⚠ | |
| C-85 | Chapters/Ch6_Results.tex:159 | dev H4 → E2: +27/−14 (0.06); +26/−8 (0.003) | дотоод: p=0.0596; 0.00294; 110+27−14=123, 82+26−8=100 (= локал E2) | — (dev/H4 алга) | ⚠ | |
| C-86 | Chapters/Ch6_Results.tex:160 | dev H4 → I3: +30/−17 (0.079); +27/−12 (0.024) | дотоод: p=0.0789; 0.0237; 110+30−17=123, 82+27−12=97 (= локал dev/I3) | — (dev/H4 алга) | ⚠ | |
| C-87 | Chapters/Ch6_Results.tex:161 | dev H4 → I3t: +37/−15 (0.003); +33/−10 (0.0006) | дотоод: p=0.00319; 0.000606; 110+37−15=132, 82+33−10=105 (= локал I3t) | — (dev/H4 алга) | ⚠ | |
| C-88 | Chapters/Ch6_Results.tex:162 | dev M1a → M1vf: +28/−21 (0.39); +21/−16 (0.51) | mcn all_field +28/−21 p=0.392; answerable +21/−16 p=0.511 | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/dev/M1vf/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-89 | Chapters/Ch6_Results.tex:163 | dev M1ens → M1ensx (+3 гишүүн): +8/−4 (0.39); +8/−3 (0.23) | локал M1ensx (=x2): +10/−3 p=0.0923, +10/−2 p=0.0386; дотоод: p(8,4)=0.388, p(8,3)=0.227 | — (8 гишүүнтэй M1ensx алга) | ⚠ | C-26-г үз. |
| C-90 | Chapters/Ch6_Results.tex:164 | dev M1a → M1afx (4 засвар): +12/−1 (0.0034); +11/−0 (9.8×10⁻⁴) | mcn all_field +12/−1 p=0.00342; answerable +11/−0 p=9.77e-4; meta 4 засварын тохиргоо | results/runs/dev/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/dev/M1afx/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-91 | Chapters/Ch6_Results.tex:165 | dev M1ens → M1ensx2 (+5 гишүүн): +10/−3 (0.092); +10/−2 (0.039) | mcn all_field +10/−3 p=0.0923; answerable +10/−2 p=0.0386; extra 4→9 (+5) | results/runs/dev/M1ens/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/dev/M1ensx/arctic-r1-7b__mn__s0.jsonl | ✅ | M1ensx хавтас = x2 бүрэлдэхүүн. |
| C-92 | Chapters/Ch6_Results.tex:166 | dev M1ens → M1ensE2: +15/−5 (0.041); +14/−0 (1.2×10⁻⁴) | mcn all_field +15/−5 p=0.0414; answerable +14/−0 p=1.22e-4 | results/runs/dev/M1ens/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/dev/M1ensE2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-93 | Chapters/Ch6_Results.tex:181 | test D2 → H4: +42/−16 (8.6×10⁻⁴); +26/−15 (0.12) | дотоод: p=8.62e-4; 0.117; 42+42−16=68; 37+26−15=48 | — (test/D2, test/H4 A100 алга) | ⚠ | |
| C-94 | Chapters/Ch6_Results.tex:182 | test D2 → E2: +48/−13 (7.7×10⁻⁶); +37/−12 (4.7×10⁻⁴) | дотоод: p=7.67e-6; 4.70e-4; 42+48−13=77, 37+37−12=62 (= локал E2) | — (test/D2 алга) | ⚠ | |
| C-95 | Chapters/Ch6_Results.tex:183 | test H4 → E2: +18/−9 (0.12); +17/−3 (0.0026) | дотоод: p=0.122; 0.00258; 68+18−9=77, 48+17−3=62 (= локал E2) | — (test/H4 A100 алга) | ⚠ | |
| C-96 | Chapters/Ch6_Results.tex:184 | test H4 → I3: +22/−15 (0.32); +21/−9 (0.043) | дотоод: p=0.324; 0.0428; 68+22−15=75, 48+21−9=60 (= локал test/I3) | — (test/H4 A100 алга) | ⚠ | |
| C-97 | Chapters/Ch6_Results.tex:185 | test H4 → I3t: +24/−15 (0.20); +23/−9 (0.020) | дотоод: p=0.200; 0.0201; 68+24−15=77, 48+23−9=62 (= локал I3t) | — (test/H4 A100 алга) | ⚠ | |
| C-98 | Chapters/Ch6_Results.tex:186 | test E2 → E4: +14/−1 (0.001); +3/−1 (0.63) | mcn all_field +14/−1 p=9.77e-4; answerable +3/−1 p=0.625 | results/runs/test/E2/arctic-r1-7b__mn__s1__h_H4.jsonl ↔ results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | 9.77e-4 ≈ 0.001 (3 орны нарийвчлал); 0.625→0.63 (.x5 хил). |
| C-99 | Chapters/Ch6_Results.tex:187 | test I3t → M1a: +37/−13 (9.4×10⁻⁴); +32/−13 (0.0066) | mcn all_field +37/−13 p=9.36e-4; answerable +32/−13 p=0.00661 | results/runs/test/I3t/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-100 | Chapters/Ch6_Results.tex:188 | test I3t → M1a, 13 ба 6 асуултгүй: +26/−12 (0.034); +21/−12 (0.16) | 19 ID-г хасаж (§validity l.764–767; 19 бүгд answerable): нийт +26/−12 p=0.0336 (n=181); хариулах +21/−12 p=0.163 (n=132) | дээрхтэй ижил хос + c_work/checks.py (mcn-тэй ижил логик) | ✅ | |
| C-101 | Chapters/Ch6_Results.tex:190 | test M1a → M1ens (гол): +11/−2 (0.023); +10/−1 (0.012) | mcn all_field +11/−2 p=0.02246; answerable +10/−1 p=0.0117 | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/test/M1ens/arctic-r1-7b__mn__s0.jsonl | ❌ | Яг p=0.02246 → 2 оронтой 0.022; тайлангийн 0.023 нь 0.0225-аас давхар бөөрөнхийлсөн (өчүүхэн, хүлээн авав). **[Зохицуулагч: ✅→❌ — exact p = 0.02246 → 2 оронтой 0.022; тайланд 0.023 (0.0225-аас давхар бөөрөнхийлсөн) — өчүүхэн, гэхдээ дэвтрийн дүрмээр (p-ийг 2 оронтой) зөрүү]** |
| C-102 | Chapters/Ch6_Results.tex:191 | test M1a → M1ens, 13 ба 6-гүй: +9/−2 (0.065); +8/−1 (0.039) | нийт +9/−2 p=0.0654 (n=181); хариулах +8/−1 p=0.0391 (n=132) | C-101-ийн хос + 19 ID хассан | ✅ | |
| C-103 | Chapters/Ch6_Results.tex:192 | test M1a → M1ks: +9/−10 (1.0); +7/−6 (1.0) | mcn +9/−10 p=1; +7/−6 p=1 | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/test/M1ks/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-104 | Chapters/Ch6_Results.tex:193 | test M1a → M1rr: +17/−18 (1.0); +15/−15 (1.0) | mcn +17/−18 p=1; +15/−15 p=1 | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/test/M1rr/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-105 | Chapters/Ch6_Results.tex:194 | test M1a → M1g8: +8/−13 (0.38); +5/−12 (0.14) | mcn +8/−13 p=0.383; +5/−12 p=0.143 | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/test/M1g8/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-106 | Chapters/Ch6_Results.tex:195 | test M1a → M1m: +1/−0 (1.0); +1/−0 (1.0) | mcn +1/−0 p=1; +1/−0 p=1 | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/test/M1m/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-107 | Chapters/Ch6_Results.tex:196 | test M1a → M1ensr: +23/−4 (3.1×10⁻⁴); +10/−4 (0.18) | mcn +23/−4 p=3.11e-4; +10/−4 p=0.180 | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/test/M1ensr/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-108 | Chapters/Ch6_Results.tex:197 | test I3t → M1ens: +43/−10 (5.6×10⁻⁶); +38/−10 (6.2×10⁻⁵) | mcn +43/−10 p=5.55e-6; +38/−10 p=6.17e-5 | results/runs/test/I3t/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/test/M1ens/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-109 | Chapters/Ch6_Results.tex:198 | test I3t → M1ens, 13 ба 6-гүй: +31/−10 (0.0015); +26/−10 (0.011) | нийт +31/−10 p=0.001450 (n=181); хариулах +26/−10 p=0.0113 (n=132) | C-108-ийн хос + 19 ID хассан | ✅ | |
| C-110 | Chapters/Ch6_Results.tex:199 | test E4 → M1ens: +41/−21 (0.015); +38/−12 (3.1×10⁻⁴) | mcn +41/−21 p=0.0151; +38/−12 p=3.06e-4 | results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl ↔ results/runs/test/M1ens/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-111 | Chapters/Ch6_Results.tex:200 | test H4 → M1ens: +50/−8 (1.6×10⁻⁸); +46/−4 (4.5×10⁻¹⁰) | дотоод: p=1.57e-8; 4.46e-10; 68+50−8=110, 48+46−4=90 (= локал M1ens) | — (test/H4 A100 алга) | ⚠ | |
| C-112 | Chapters/Ch6_Results.tex:201 | test D2 → M1ens: +72/−4 (3.6×10⁻¹⁷); +56/−3 (1.2×10⁻¹³) | дотоод: p=3.59e-17; 1.19e-13; 42+72−4=110, 37+56−3=90 | — (test/D2 алга) | ⚠ | |
| C-113 | Chapters/Ch6_Results.tex:203 | test M1ens → M1ensE2 (V28): +9/−10 (1.0); +9/−9 (1.0) | mcn +9/−10 p=1; +9/−9 p=1 | results/runs/test/M1ens/arctic-r1-7b__mn__s0.jsonl ↔ results/runs/test/M1ensE2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-114 | Chapters/Ch6_Results.tex:206 | * M1a-ийн test гаралтыг V26-ийн гаралтаас (2026-11-01) | test/M1a meta: run 2026-10-27T15:57–17:25Z; гаралт татсан огноо бүртгэгдээгүй | results/runs/test/M1a/arctic-r1-7b__mn__s0.meta.json | ⚠ | |
| C-115 | Chapters/Ch6_Results.tex:207-208 | test дээр «20 гаруй» харьцуулалт | tab:mcnemar-д 21 харьцуулалтын мөр | (тайлангийн хүснэгт) | ✅ | Дотоод тоолол. |
| C-116 | Chapters/Ch6_Results.tex:211-212 | Суурь загварт англи хувилбар кирилл хувилбараас 10 дахин олон зөв (43 ба 4) | dev/A1 en нийт 43/300, mn нийт 4/300 (43/4=10.75); хариулахаар 37 ба 2 | results/runs/dev/A1/arctic-r1-7b__en__s0.jsonl; results/runs/dev/A1/arctic-r1-7b__mn__s0.jsonl | ✅ | A1 = суурь загвар (meta adapter=None). «зөв» = нийт зөв. |
| C-117 | Chapters/Ch6_Results.tex:213-214 | D2-ийн сургалтаас өөрийн DB-ийн 344 жишээ бүгд хасагдсан | — | — | ⚠ | Зөвхөн config/training.yaml-ийн тайлбар ба docs-д; D2-ийн сургалтын өгөгдөл угсралтын log (Kaggle Version 7) локалд алга. |
| C-118 | Chapters/Ch6_Results.tex:214-215 | pass@8 127/224 (56.7%), санал хураалт 100-г сонгосон | 224 бүгд 8 хувилбартай; any(cand_correct)=127/224=56.70% (runs_metrics voting oracle_at_k=56.7); сонгосон зөв 100 | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-119 | Chapters/Ch6_Results.tex:215-216 | H4 dev 36.7% (хариулах 36.6%), test 34.0% (31.8%) | дотоод (C-8, C-55) | — (dev/H4, test/H4 A100 алга) | ⚠ | test/H4 __t4 (180 асуулт) 36.1%/36.2% — өөр run. |
| C-120 | Chapters/Ch6_Results.tex:216 | E4-ийн дүрэм dev дээр +12.0 | дотоод: 53.0−41.0=12.0 | — (dev/E4 алга) | ⚠ | |
| C-121 | Chapters/Ch6_Results.tex:216-217 | test дээр +6.5 хувь | (90−77)/200=6.5 пп | results/runs/test/E2/arctic-r1-7b__mn__s1__h_H4.jsonl; results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-122 | Chapters/Ch6_Results.tex:217 | test-ийн ахицын 4 асуулт dev-д тохиолдоогүй 2 түлхүүр үгээс | E2→E4 нийт 14 хожилд A053, K062, X052, L057 бүгд орсон; dev-д 0 | C-121-ийн файлууд + evalset/dev.jsonl, evalset/test.jsonl | ✅ | |
| C-123 | Chapters/Ch6_Results.tex:217-218 | dev-д дэмжлэгтэй үгээр +4.5 | дахин бүтээлт: E4′=86 → (86−77)/200=4.5 пп; E2→E4′ +10/−1 p=0.0117 | C-73-ийн файлууд | ✅ | C-73-ийн таамаглалтай. |
| C-124 | Chapters/Ch6_Results.tex:218 | хариулах +3/−1, p = 0.63 | mcn answerable +3/−1 p=0.625 | results/runs/test/E2/arctic-r1-7b__mn__s1__h_H4.jsonl ↔ results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | .x5 хил. |
| C-125 | Chapters/Ch6_Results.tex:220, 228 | E2 dev хариулах боломжтой 124 буруу | 224−100=124 (error_stage: wrong_result 102, empty 22) | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-126 | Chapters/Ch6_Results.tex:221 | Орчуулгын асуудалтай асуултын зөв 23.1%, бусдынх 51.2% (E2) | дотоод: 12/52=23.08%, 88/172=51.16%, 12+88=100 | — | ⚠ | Тэмдэглэсэн 52 асуултын жагсаалт (scripts/translate/check_report.py-ийн хэвлэсэн гаралт) хадгалагдаагүй; docs/ACCURACY_PLAN.md (зөвхөн байршил) 52/172 хуваалтыг заана. |
| C-127 | Chapters/Ch6_Results.tex:221-222 | H1-д 21.2% ба 20.9% | дотоод: 11/52=21.15%, 36/172=20.93%, 11+36=47 (=H1 хариулах) | — (dev/H1 алга) | ⚠ | |
| C-128 | Chapters/Ch6_Results.tex:222-223 | D2-ийн 51 алдаа (гүйцэтгэл 44, guard 7), 31 нь boolean | дотоод: 44+7=51 | — (dev/D2 алга) | ⚠ | |
| C-129 | Chapters/Ch6_Results.tex:224 | D2 fix: нийт 47 → 58 (+13/−2, p = 0.007) | дотоод: 47+13−2=58; p=0.00739 | — | ⚠ | C-81-тэй ижил. |
| C-130 | Chapters/Ch6_Results.tex:234 | tab:errors: Орчуулга — маск 24, нэр томьёо 23 → 47 | дотоод: 24+23=47 | — | ⚠ | Асуулт бүрийн шошготой файл алга; зөвхөн docs/WORKLOG.md §4.5-д («agent, зөвхөн уншсан») гар ангиллын нэгтгэл. |
| C-131 | Chapters/Ch6_Results.tex:235 | Нэр томьёо, KPI-ийн тодорхойлолт 22 | — | — | ⚠ | C-130-тай ижил шалтгаан. |
| C-132 | Chapters/Ch6_Results.tex:236 | Хүснэгт / холбоос / багана 19 | — | — | ⚠ | |
| C-133 | Chapters/Ch6_Results.tex:237 | Нэгтгэл / томьёо / логик 18 | — | — | ⚠ | |
| C-134 | Chapters/Ch6_Results.tex:238 | Утга / литерал 9 | — | — | ⚠ | |
| C-135 | Chapters/Ch6_Results.tex:239 | Огноо, гаралтын багана, валют г.м. 9 | дотоод: 47+22+19+18+9+9=124 | — | ⚠ | WORKLOG-д 3+2+2('%q')+1+1(scorer)=9 гэж задарсан. |
| C-136 | Chapters/Ch6_Results.tex:263 | applications: E2 15/28 | 15/28 | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl (runs_metrics.json by_domain) | ✅ | |
| C-137 | Chapters/Ch6_Results.tex:264 | collection: E2 8/28 | 8/28 | мөн адил | ✅ | |
| C-138 | Chapters/Ch6_Results.tex:265 | cross: E2 5/28 | 5/28 | мөн адил | ✅ | |
| C-139 | Chapters/Ch6_Results.tex:266 | customers: E2 17/28 | 17/28 | мөн адил | ✅ | |
| C-140 | Chapters/Ch6_Results.tex:267 | deposits: E2 17/28 | 17/28 | мөн адил | ✅ | |
| C-141 | Chapters/Ch6_Results.tex:268 | gl_trends: E2 9/27 | 9/27 | мөн адил | ✅ | |
| C-142 | Chapters/Ch6_Results.tex:269 | loans: E2 20/29 | 20/29 | мөн адил | ✅ | |
| C-143 | Chapters/Ch6_Results.tex:270 | payments: E2 9/28 | 9/28 | мөн адил | ✅ | |
| C-144 | Chapters/Ch6_Results.tex:272 | Хялбар/дунд/хүнд: E2 37/57 · 50/121 · 13/46 | easy 37/57; medium 50/121; hard 13/46 | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl (runs_metrics.json by_difficulty) | ✅ | |
| C-145 | Chapters/Ch6_Results.tex:263-272 | D2 багана: 6/28, 4/28, 0/28, 10/28, 5/28, 4/27, 7/29, 1/28; 16/57 · 21/121 · 0/46 | дотоод: домэйн нийлбэр 37, хүндрэл 16+21+0=37 (= D2 хариулах 37); хуваарь (28…29; 57/121/46) локал dev-тэй таарна | — (dev/D2 алга) | ⚠ | |
| C-146 | Chapters/Ch6_Results.tex:285-286 | M1a test нийт 50.5% (81/151, 53.6%), M1ens 55.0% (90/151, 59.6%) | 101/200=50.50; 81/151=53.64; 110/200=55.00; 90/151=59.60 | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl; results/runs/test/M1ens/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-147 | Chapters/Ch6_Results.tex:288 | E5h_w3: H4-ийн SQL-ийг 3 дахин жинлэсэн | — | — (dev/E5h_w3 алга) | ⚠ | |
| C-148 | Chapters/Ch6_Results.tex:299 | C1 (dev): EX нийт 3.0, EX хар. 3.1 | 9/300=3.00%; 7/224=3.125% | results/runs/dev/C1/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| C-149 | Chapters/Ch6_Results.tex:299 | C1: Ажилласан 85.3; P/R 59.0/53.0; Багана R 29.1; WHERE R 25.8; Агрегат = 66.4; Илүү JOIN 13.9; Ойр алдаа 3.6 | JSONL proxy: exec_ok 192/224=85.7% (summary executable_pct 86.0 — бүх оролдлого); буруу ба soft_f1≥0.5 = 7/224=3.1% | results/runs/dev/C1/arctic-r1-7b__mn__s0.jsonl (proxy) | ⚠ | sqlglot шинжилгээний script/гаралт локалд алга. Ижил proxy E2-д яг таарсан (C-152) боловч C1-д 1 асуултаар зөрнө (85.3=191/224, 3.6=8/224): шинжилгээ өөр C1 файл (docs-д C1 p50 3.8 с, локал 32.6 с) эсвэл өөр тодорхойлолт ашигласан байж магадгүй — шалгах шаардлагатай. |
| C-150 | Chapters/Ch6_Results.tex:300 | D2 (dev): 15.7, 16.5, 81.2, 81.2/84.1, 62.5, 52.6, 75.4, 21.0, 7.6 | EX дотоод (C-4) | — (dev/D2 алга; sqlglot гаралт алга) | ⚠ | |
| C-151 | Chapters/Ch6_Results.tex:301 | H4 (dev): 36.7, 36.6, 91.5, 88.9/94.4, 76.5, 63.3, 83.0, 18.8, 9.8 | EX дотоод (C-8) | — (dev/H4 алга; sqlglot гаралт алга) | ⚠ | |
| C-152 | Chapters/Ch6_Results.tex:302 | E2 (dev): EX 41.0, 44.6; Ажилласан 100; Ойр алдаа 10.7 | 123/300=41.00; 100/224=44.64; exec_ok 224/224=100%; буруу ба soft_f1≥0.5 = 24/224=10.71% | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | «Ойр алдаа»-ны хуваарь = бүх хариулах (224). |
| C-153 | Chapters/Ch6_Results.tex:302 | E2 (dev): P/R 88.7/93.4; Багана R 75.8; WHERE R 62.2; Агрегат = 80.8; Илүү JOIN 18.8 | — | — (sqlglot гаралт алга) | ⚠ | |
| C-154 | Chapters/Ch6_Results.tex:303 | E5h_w3 (dev): 53.3, 48.2, 100, 89.5/93.6, 77.9, 64.2, 82.6, 17.4, 10.7 | дотоод: 160/300=53.3, 108/224=48.2 (=224−116, tab:err-cause) | — (dev/E5h_w3 алга) | ⚠ | |
| C-155 | Chapters/Ch6_Results.tex:304 | H4 (test): 34.0, 31.8, 94.7, 86.1/91.5, 73.2, 59.4, 80.8, 17.2, 12.6 | EX дотоод (C-55) | — (test/H4 A100 алга; __t4 = өөр run) | ⚠ | |
| C-156 | Chapters/Ch6_Results.tex:318 | tab:err-cause толгой: D2 test (114), H4 test (103), E5h_w3 dev (116) | дотоод: 151−37=114; 151−48=103; 224−108=116 | — | ⚠ | Гурван багана бүгд локалд алга; ангиллын script-ийн гаралт алга. |
| C-157 | Chapters/Ch6_Results.tex:320 | Шүүлтийн багана дутуу 26.3 / 31.1 / 30.2 | дотоод: 30/114, 32/103, 35/116 (бүхэл тоонд буудаг) | — | ⚠ | |
| C-158 | Chapters/Ch6_Results.tex:321 | Агрегат / GROUP BY 26.3 / 21.4 / 25.9 | дотоод: 30/114, 22/103, 30/116 | — | ⚠ | |
| C-159 | Chapters/Ch6_Results.tex:322 | Хүснэгт дутуу/буруу 27.2 / 12.6 / 21.6 | дотоод: 31/114, 13/103, 25/116 | — | ⚠ | |
| C-160 | Chapters/Ch6_Results.tex:323 | Бүтэц ижил, утга/нөхцөл/багана буруу 9.6 / 25.2 / 13.8 | дотоод: 11/114, 26/103, 16/116 | — | ⚠ | |
| C-161 | Chapters/Ch6_Results.tex:324 | Ажиллахгүй SQL 5.3 / 7.8 / 0 | дотоод: 6/114, 8/103, 0/116 | — | ⚠ | |
| C-162 | Chapters/Ch6_Results.tex:325 | ORDER / LIMIT 2.6 / 0 / 7.8 | дотоод: 3/114, 0/103, 9/116 | — | ⚠ | |
| C-163 | Chapters/Ch6_Results.tex:326 | Хоосон үр дүн / SQL гараагүй 2.6 / 1.9 / 0.9 | дотоод: 3/114, 2/103, 1/116; багана бүрийн нийлбэр 114/103/116 | — | ⚠ | docs/SQL_QUALITY_AND_GAP.md-д D2-д 2.7% гэсэн; тайлангийн 2.6 (=3/114) арифметикээр зөв. |
| C-164 | Chapters/Ch6_Results.tex:331-332 | хүснэгтийн recall 53.0 → 84.1%, баганын recall 29.1 → 62.5% | (= tab:sql-structure C1, D2) | — (sqlglot гаралт алга) | ⚠ | |
| C-165 | Chapters/Ch6_Results.tex:332 | H4: хүснэгтийн recall 94.4%, баганын recall 76.5% | (= tab:sql-structure H4) | — (sqlglot гаралт алга) | ⚠ | |
| C-166 | Chapters/Ch6_Results.tex:333-334 | dev: хүснэгтийн recall 93–94%, агрегат 81–83%, хариулах EX 37–48% | хүснэгтийн H4/E2/E5h_w3: 94.4/93.4/93.6; 83.0/80.8/82.6; EX 36.6/44.6/48.2 → муж таарна; E2 EX 44.6 локалд ✅ | — (sqlglot гаралт, dev/H4, dev/E5h_w3 алга) | ⚠ | |
| C-167 | Chapters/Ch6_Results.tex:334-335 | шүүлтийн багана дутуу 26–31%, агрегат/GROUP BY 21–26% | tab:err-cause 26.3–31.1; 21.4–26.3 → таарна | — | ⚠ | |
| C-168 | Chapters/Ch6_Results.tex:335 | Хүснэгт сонголтын алдаа 13–27% | tab:err-cause 12.6–27.2 → таарна | — | ⚠ | |
| C-169 | Chapters/Ch6_Results.tex:335-336 | gold хүснэгт prompt-д 97% тохиолдолд орсон | table_recall=1 хувь (хариулах): dev E2/I3t 218/224=97.3%; test E2/I3t 147/151=97.4%; test H4 __t4 134/138=97.1% | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl; results/runs/test/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | runner.py: table_recall = (gold ∩ retrieval.linked_tables хэмжээ) / (gold хэмжээ). Анхны «FK-bridge» шинжилгээний гаралт локалд алга; run-ийн талбараар 97% давтагдсан. |
| C-170 | Chapters/Ch6_Results.tex:337-338 | AST-ийн хэмжээний харьцааны медиан 1.0–1.1 | — | — (sqlglot гаралт алга) | ⚠ | Тайлангийн хүснэгтэд энэ багана алга. |
| C-171 | Chapters/Ch6_Results.tex:338 | илүү JOIN хийсэн SQL 17–24% | тайлангийн хүснэгтэд 13.9–21.0 (C1-гүйгээр 17.2–21.0); 24 гэсэн утга хүснэгтэд алга | — (sqlglot гаралт алга) | ❌ | docs/SQL_QUALITY_AND_GAP.md (зөвхөн байршил)-ийн «D2 + орчуулга (dev)» 23.7 мөрийг тайлангийн хүснэгтэд оруулаагүй; прозын муж харагдахгүй мөрөөс гарсан → хүснэгттэй уялдуулах. **[Зохицуулагч: ⚠→❌ — тайлангийн өөрийн tab:sql-structure-ийн «Илүү JOIN» багана 13.9–21.0 (C1-гүйгээр 17.2–21.0); «17–24%» муж хүснэгттэй зөрчилдөнө — дотоод зөрүү тул ❌ (sqlglot гаралт алга ч зөрүү тайлан дотроо харагдана)]** |
| C-172 | Chapters/Ch6_Results.tex:338-339 | E2-д ажилласан SQL-ийн хувь 100% | exec_ok 224/224; summary executable_pct=100.0 | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| C-173 | Chapters/Ch6_Results.tex:339 | E5h_w3-д ажилласан SQL-ийн хувь 100% | — | — (dev/E5h_w3 алга) | ⚠ | |

#### Локалд байхгүй гаралт (⚠-ийн шалтгаан)
- dev/D2 (хавтас бүхэлдээ алга) — хамааралтай мөр: C-4, C-40, C-46, C-81, C-83, C-128, C-129, C-145, C-150, C-164
- dev/D2 fix (хавтас алга) — C-5, C-46, C-81, C-82, C-129
- dev/D2 tr (хавтас алга) — C-6, C-46, C-80, C-82
- dev/B5, dev/B5 tr (хавтас алга) — C-45, C-80
- dev/H1 (хавтас алга) — C-7, C-127
- dev/H4 (хавтас алга) — C-8, C-41, C-46, C-83, C-84, C-85, C-86, C-87, C-119, C-151, C-165, C-166
- dev/E1 (хавтас алга) — C-9, C-84
- dev/E3c (хавтас алга; босго 0.5-ыг test/E3c summary баталсан) — C-11, C-48, C-71
- dev/E4 (хавтас алга) — C-12, C-48, C-71, C-120
- dev/M1ensx — 8 гишүүнтэй хувилбар (M1ens + M1ip, M1fs, M1vf) алга; хавтсанд M1ensx2-ын бүрэлдэхүүнтэй (summary extra 9) файл байна — C-26, C-34, C-89
- dev/E5h_w3 (хавтас алга) — C-147, C-154, C-156…C-163, C-166, C-167, C-168, C-173
- test/D2 (хавтас алга) — C-54, C-74, C-93, C-94, C-112, C-156…C-163
- test/H4 — A100-ийн 200 асуултын run алга; зөвхөн 180 асуултын `__t4` файл (meta/summary-гүй, өөр run) — C-55, C-93, C-95, C-96, C-97, C-111, C-119, C-155, C-156…C-163
- sqlglot-оор бүтэц харьцуулсан шинжилгээний script ба гаралт (P/R, багана R, WHERE R, агрегат, илүү JOIN, AST харьцаа, алдааны шалтгааны ангилал) — локалд алга, зөвхөн docs/SQL_QUALITY_AND_GAP.md-д хүснэгт хэлбэрээр — C-149, C-150, C-151, C-153, C-154, C-155, C-156…C-168, C-170, C-171
- E2 dev-ийн 124 алдааны гар ангилал (асуулт бүрийн шошго) — зөвхөн docs/WORKLOG.md §4.5-д нэгтгэл — C-130…C-135
- Орчуулгын шалгалтаар тэмдэглэсэн 52 асуултын жагсаалт (scripts/translate/check_report.py-ийн гаралт хадгалагдаагүй) — C-126, C-127
- Few-shot сан (examples_plus) ↔ test gold SQL ижил загварын шинжилгээний гаралт — C-52
- D2-ийн сургалтын өгөгдөл угсралтын log (344 мөр max_length-аар хасагдсан) — C-117
- Огноо бүртгэгдээгүй: test/M1ensE2-ийн дахин сонголт (meta нь E2-оос өвлөгдсөн), test/M1a-ийн V26 гаралт — C-78, C-114
- REPORT.json: D2, B5, H1, H4, E1, E2, E3c, E4-д ex=null («⏳ хийгдээгүй») — туслах нотолгоо өгөхгүй.

#### 📚 Ном зүйн тоо (04-citations-д шалгана)
- (Энэ хэсэгт (мөр 1–340) гадны өгүүлэл/бүтээгдэхүүнд хамаарах тоо алга.)

#### Нэмэлт тэмдэглэл (тоон бус; тоололд ороогүй)
- Chapters/Ch6_Results.tex:70-71 — D2/D2 fix-ийн commit `74bfe96`, `69e3084` локал git түүхэд олдсонгүй (`git cat-file` → «Not a valid object name»). Өөр репо/цэвэрлэгээний өмнөх түүх байж болно.
- Chapters/Ch6_Results.tex:284-287 — «M1 гэр бүлийн бүтэн JSONL Kaggle-д ... локал руу татаагүй», «зөвхөн төлөв ба зөв эсэхийг Kaggle-ийн log-оос» гэсэн өгүүлбэр **хуучирсан**: results/runs/{dev,test}/M1*/ JSONL-д бүтэн sql/raw_output байна (test M1a/M1ks/M1rr/M1g8/M1m/M1r/M1ens/M1ensr 194/200, dev M1a/M1ens 287/300 хоосон биш). M1-ийн бүтцийн шинжилгээг одоо хийх боломжтой.
- Chapters/Ch6_Results.tex:244-247 — K035 жишээ (чанарын): E2 dev K035 буруу; таамаг SQL-д 'CLOSED', gold-д 'RESOLVED'; question_used-д «closed cases», «Tenge», орчуулагдаагүй «Долларын» байгаа ✅.
- Chapters/Ch6_Results.tex:252 — сул домэйн гэж cross, payments, gl_trends-ийг нэрлэсэн боловч E2-д collection 8/28 (28.6%) нь payments 9/28 (32.1%), gl_trends 9/27 (33.3%)-аас доогуур — үг хэллэгийг засах.
- §validity l.760 (энэ хэсгээс гадуур) — «M1a-ийн эдгээр 4 асуултын гаралт локалд алга» хуучирсан; test/M1a одоо локалд бий → M1r-ийн тохируулсан тоо яг 109 (C-73).
- GPU багана: зөвхөн meta-д `serving` блок (2×Tesla T4, `--dtype half`, `adapters/d2__arctic-r1-7b__merged16`) байгаа run-д шалгагдана — dev M1ip, M1fs, M1vf, M1rt, M1lx, M1afx; test M1ks, M1rr, M1g8, M1m (+ тэднээс өвлөсөн M1ens/M1ensr) → T4 ✅. Бусад meta-д `vllm_args` нь тогтмол «--dtype bfloat16» мөр (T4 гэж тэмдэглэсэн run-д ч, T4 bf16 дэмждэггүй) тул dev E2/I3t/M1a/M1m/M1g8/M1ks/M1rr, test E2/I3t/M1a-ийн GPU тэмдэглэгээг шалгах боломжгүй. GPU-гүй мөрүүдэд summary `derived_from` байгаа ✅.
- p-утгын нарийвчлал: test M1a → M1ens нийт p яг 0.02246 (тайланд 0.023 — давхар бөөрөнхийлөлт); test E2 → E4 нийт 9.77e-4-ийг «0.001»; dev D2 → D2 fix 0.00739-ийг «0.007» гэх мэт 1 оронтой бичсэн — бүгд хүлээн зөвшөөрөгдөх, гэхдээ нэг стандарт (2 орон) барих нь зүйтэй.

#### Тоолол
✅ 98 · ❌ 0 · ⚠ 75 (мөр; нийт 173); шалгасан нийт тоо: 778 (✅ мөрүүдэд 444; ⚠ мөрүүдэд 334 — эдгээрийн ихэнхийг дотоод уялдаагаар (тоо↔%, ангиллын нийлбэр, McNemar ↔ хүснэгт, +/− ↔ p) шалгасан, зөрчил илрээгүй)

### D — Ch6_Results.tex мөр 341–672 (Орчуулгын загварын үр дүн … fresh3; tab:mt-results, tab:latency, tab:fresh-steps, tab:fresh-mcnemar, tab:fresh-breakdown, tab:fresh2, tab:d8, tab:fresh3)

Тэмдэглэгээ ба арга:
- «Эх файл» баганад `<split>/<cfg>` = `results/runs/<split>/<cfg>/arctic-r1-7b__mn__s0.jsonl` (ба ижил нэртэй `.summary.json` / `.meta.json`); зөвхөн E2/E4 нь `arctic-r1-7b__mn__s1__h_H4.*`. Бүх тоо `mn` (кирилл) хувилбараас.
- Нийт зөв, хариулах EX, Wilson CI: `runs_metrics.md/json`. McNemar: `mcn.py`-ийн `compare()`-ийг дуудах `d_mcn_all.py` (answerable = «хариулах», all_field = «нийт»; бүх хосод all_field = all_overall).
- «600 асуулт»-ын McNemar: fresh ба test-ийг тус тусад нь mcn.py-ийн аргаар тооцож wins/losses-ийг нэмээд, нийлбэр discordant хос дээр `mcn.binom_two_sided`-ийг дуудсан (`d_mcn_all.py`-ийн төгсгөл).
- dev/test/fresh-ийн бүлгийн тооллого, test-ийн дэд олонлог, union/oracle: `d_open.py` (зөвхөн онооны талбар, нэгтгэл хэвлэнэ). fresh2/fresh3: зөвхөн brief-ийн whitelisted түлхүүрээр `d_sealed.py` (нэгтгэл л хэвлэнэ) + runs_metrics/summary/meta + mcn.py. Битүүмжилсэн jsonl-ийн мөрийг хэзээ ч хэвлээгүй.
- Скриптүүд: `…\scratchpad\ledger\d_show.py, d_mcn_all.py, d_open.py, d_sealed.py`.
- Хүснэгтийн мөрөнд локалд байгаа ба байхгүй багана холилдсон tab:fresh-breakdown-ийг: локал багануудыг (n, M1s7_v3, M1s7e_v3f) мөр тус бүрээр (D-89…D-102), локалд байхгүй 3 баганыг нэг ⚠ мөрөөр (D-103) өгөв.

| # | Байршил (файл:мөр) | Тайлан дахь тоо | Дахин тооцоолсон | Эх файл | Төлөв | Тайлбар |
|---|---|---|---|---|---|---|
| D-1 | Chapters/Ch6_Results.tex:344-347 | dev 300; M1 chrF++ кирилл 74.8, латин 73.6; нэр томьёо 69.0%; dev-ийн жишиг англи орчуулгын таарц 59.6% | dev 300 ✅ (evalset/dev.jsonl 300 мөр; m1_madlad_improved.meta.json n = 600 = 300×2); MT хэмжүүрийн хадгалсан гаралт алга | evalset/dev.jsonl; build/translations/m1_madlad_improved.meta.json | ⚠ | chrF++/нэр томьёог scripts/mt/baseline_dev.py, term_accuracy.py зөвхөн stdout-д хэвлэдэг; term_accuracy нь data/mt/v0/terms.jsonl (локалд data/ хавтас алга) шаардана; Kaggle /kaggle/working/mt/madlad_m1/val_report.json алга. |
| D-2 | Chapters/Ch6_Results.tex:347 | MT сургалтын 8 601 мөр (dev-тэй давхцаагүй) | — | — | ⚠ | data/mt/v2/sft/sft_madlad.jsonl, data/mt/v2/pairs.jsonl локалд алга. |
| D-3 | Chapters/Ch6_Results.tex:348 | DB утга хадгалалт M1 13.6% (n = 22), Qwen 63.6% | n = 22 ✅ (dev-д `values` хоосон биш 22 асуулт); 13.6% = 3/22, 63.6% = 14/22 (дотоод уялдаатай); хувь — гаралт алга | evalset/dev.jsonl | ⚠ | Хувийг baseline_dev.py (stdout) гаргадаг, хадгалсан гаралт алга. |
| D-4 | Chapters/Ch6_Results.tex:350-351 | M0 chrF++ 53.5, Qwen 58.0 | — | — | ⚠ | MT гаралт алга (D-1); M0 (zero-shot MADLAD)-ийн орчуулгын кэш build/translations-д ч алга. |
| D-5 | Chapters/Ch6_Results.tex:351-352 | M0a dev EX 36.2% (хариулах 224); I3t 46.9%; 10.7 хувиар бага | I3t 105/224 = 46.88% ✅; M0a — алга; 46.875 − 36.2 = 10.7 (арифметик ✅) | dev/I3t | ⚠ | results/runs/dev/M0a байхгүй. |
| D-6 | Chapters/Ch6_Results.tex:352-354 | M1a хариулах 127/224 = 56.7% (CI 50.1–63.0), нийт 160/300 (53.3%); I3t-ээс 22 асуулт (+9.8 хувь) | 127/224 = 56.70%, Wilson [50.15, 63.02]; 160/300 = 53.33%; 127 − 105 = 22; 22/224 = 9.82 | dev/M1a, dev/I3t | ✅ | 50.15 → 50.1 (.x5 зах, ±0.1 дотор). |
| D-7 | Chapters/Ch6_Results.tex:354 | E4 dev 159/300 | — | — | ⚠ | results/runs/dev/E4 байхгүй (зөвхөн test/E4). |
| D-8 | Chapters/Ch6_Results.tex:355 | M1a vs I3t (dev) +40/−18, p = 0.0054 | хариулах 105→127, +40/−18, p = 0.00535 | dev/I3t → dev/M1a | ✅ | |
| D-9 | Chapters/Ch6_Results.tex:355-356 | test хариулах I3t 62 → M1a 81 (+32/−13, p = 0.0066) | 62→81, +32/−13, p = 0.00661 | test/I3t → test/M1a | ✅ | |
| D-10 | Chapters/Ch6_Results.tex:356-357 | 13 асуулт хасахад 59 → 72 (+25/−12, p = 0.047) | n = 138: 59→72, +25/−12, p = 0.0470 | test/I3t, test/M1a | ✅ | 13 ID-г (A008, C012, G014, G018, G021, G022, K008, K011, K026, L039, P010, P011, P029) docs/MT_INVARIANT_PLAN.md:282-283-аас зөвхөн дэд олонлогийн тодорхойлолт болгон авсан; тоог runs-оос тооцов. |
| D-11 | Chapters/Ch6_Results.tex:357-358 | 6-г ч хасахад 57 → 66 (+21/−12, p = 0.16) | n = 132: 57→66, +21/−12, p = 0.163 | test/I3t, test/M1a | ✅ | 6 ID (P030, A040, C036, A015, L024, L020) — docs/QA_DEFENSE_1.md:302-303. |
| D-12 | Chapters/Ch6_Results.tex:360-361 | M1m +2/−0, p = 0.5 | хариулах 127→129, +2/−0, p = 0.5 | dev/M1a → dev/M1m | ✅ | meta translation_cache = m1_madlad_marked («» хамгаалалт). |
| D-13 | Chapters/Ch6_Results.tex:361 | M1g8: нэр томьёо 4 → 8; +13/−14 | +13/−14 (127→126, p = 1.0); meta glossary_k = 8, анхдагч 4 (src/mn_text2sql/pipeline/options.py:50) | dev/M1a → dev/M1g8 | ✅ | |
| D-14 | Chapters/Ch6_Results.tex:362-363 | M1ks: хайлтын 12 нэр томьёо; 130/224 (+15/−12, p = 0.70) | 130/224; +15/−12, p = 0.701; meta knowledge_select = True, select_pool анхдагч 12 (options.py:52) | dev/M1a → dev/M1ks | ✅ | |
| D-15 | Chapters/Ch6_Results.tex:363-364 | 4 тохиргооны аль нэг нь зөв 146/224 (65.2%) | M1a ∪ M1ks ∪ M1g8 ∪ M1m = 146/224 = 65.18% | dev/M1a, dev/M1ks, dev/M1g8, dev/M1m | ✅ | |
| D-16 | Chapters/Ch6_Results.tex:365-367 | reranker: хайлтын эхний 4-өөр 77.2% → дунджаар 1.4 нэр томьёогоор 79.3% | build/rerank/bge_ft_dev.json-д зөвхөн асуулт тус бүрийн сонголт: хоосон биш сонголтын дундаж 1.41 (≈1.4); recall-ын гаралт алга | build/rerank/bge_ft_dev.json (results/runs-ээс гадуур) | ⚠ | dev-ийн `glossary_terms`-тэй энгийн харьцуулалт 174/238 = 73.1% өгсөн тул тайлангийн «хэрэгтэй нэр томьёо»-ны шошго өөр бололтой — 77.2/79.3-ыг гаргасан хэмжилтийн гаралт хэрэгтэй. |
| D-17 | Chapters/Ch6_Results.tex:367 | M1rr 131/224 (+18/−14, p = 0.60) | 131; +18/−14, p = 0.597 | dev/M1a → dev/M1rr | ✅ | meta glossary_select_cache = build/rerank/bge_ft_dev.json. |
| D-18 | Chapters/Ch6_Results.tex:368-369 | M1ens 137/224 (61.2%), +11/−1 (p = 0.006) | 137/224 = 61.16%; +11/−1, p = 0.00635 | dev/M1a → dev/M1ens | ✅ | |
| D-19 | Chapters/Ch6_Results.tex:370 | M1ensr нийт 197/300 (65.7%) | 197/300 = 65.67% | dev/M1ensr | ✅ | |
| D-20 | Chapters/Ch6_Results.tex:373-374 | M1a-аас бусад 4 гишүүнийг test дээр нэг удаа (Kaggle, 2026-10-31); суурь M1rr | test/M1ks, M1rr, M1g8, M1m meta: started 2026-10-31, /tmp/t2s (Kaggle), Tesla T4×2; test/M1ens derived_from = M1rr; test/M1a 2026-10-27 | test/M1ks, test/M1rr, test/M1g8, test/M1m, test/M1ens (meta.json) | ✅ | l.444-ийн «2026-11-01» нь derived run тул meta-д эх run-ий огноо (10-31) — шалгах боломжгүй. |
| D-21 | Chapters/Ch6_Results.tex:374-376 | M1ens test нийт 110/200 (55.0%; 48.1–61.7), хариулах 90/151 (59.6%; 51.6–67.1); M1a-аас +10/−1 (p = 0.012) | 55.0% W[48.08, 61.74]; 59.60% W[51.63, 67.10]; +10/−1, p = 0.0117 | test/M1ens, test/M1a | ✅ | |
| D-22 | Chapters/Ch6_Results.tex:376-377 | dev +11/−1 (p = 0.006); хариулах 61.2% → 59.6% | D-18, D-21-тэй ижил | dev/M1ens, test/M1ens | ✅ | |
| D-23 | Chapters/Ch6_Results.tex:377-379 | 13 + 6 хасахад M1a 66/132 (50.0%) → M1ens 73/132 (55.3%), +8/−1, p = 0.039 | 66→73 /132 = 50.00% → 55.30%, +8/−1, p = 0.0391 | test/M1a, test/M1ens | ✅ | ID: D-10, D-11. |
| D-24 | Chapters/Ch6_Results.tex:379 | I3t-ээс +38/−10 (p = 6.2×10⁻⁵); 19 асуултгүй +26/−10, p = 0.011 | +38/−10, p = 6.17e-05; n = 132: +26/−10, p = 0.0113 | test/I3t, test/M1ens | ✅ | |
| D-25 | Chapters/Ch6_Results.tex:380-381 | M1ks +7/−6, M1rr +15/−15, M1m +1/−0 (бүгд p = 1.0); M1g8 +5/−12, p = 0.14 | бүгд таарсан (p = 1, 1, 1; 0.143) | test/M1a → test/M1ks, test/M1rr, test/M1m, test/M1g8 | ✅ | Үгийн анхааруулга: «гишүүдийн аль нь ч M1a-аас илүү гараагүй» нь статистик утгаар л үнэн — хариулах M1ks, M1m 82 > M1a 81. |
| D-26 | Chapters/Ch6_Results.tex:382-383 | 5 тохиргооны аль нэг нь зөв 102/151, 67.5% | 102/151 = 67.55% | test/M1a, test/M1ks, test/M1g8, test/M1m, test/M1rr | ✅ | |
| D-27 | Chapters/Ch6_Results.tex:383 | хамгийн сайн ганц тохиргоо M1a (50.5%) | 101/200 = 50.5% | test/M1a | ❌ | Тоо таарсан; гэхдээ test/M1m нийт 102/200 = 51.0% (ач холбогдолгүй) — «хамгийн сайн» нь dev-ээр сонгосон утгаар. **[Зохицуулагч: ✅→❌ — тайлангийн tab:test-д M1m 102 (51.0%) > M1a 101 (50.5%) тул «хамгийн сайн ганц тохиргоо M1a» нь өөрийн хүснэгттэй зөрчилдөнө; A-60, A-80, A-84, E-62-тэй нэг асуудал (зөвхөн «статистикийн хувьд ялгаагүй» гэвэл үнэн)]** |
| D-28 | Chapters/Ch6_Results.tex:384 | M1ensr test нийт 120/200 (60.0%) | 120/200 = 60.0% | test/M1ensr | ✅ | |
| D-29 | Chapters/Ch6_Results.tex:385-386 | боломжгүй 4 асуултыг шинэ түлхүүр үгээр татгалзсан; dev-д дэмжлэгтэй үгээр ≈117/200 (58.5%) | A053, K062, X052, L057 бүгд M1ensr-т refused; A053-ыг M1ens аль хэдийн abstain хийсэн → 120 − 3 = 117 = 58.5% | test/M1ens, test/M1ensr | ✅ | 4 ID-г docs/QA_DEFENSE_1.md:346-аас (дэд олонлог) авсан; «dev-д тохиолдоогүй» эсэхийг шалгаагүй. |
| D-30 | Chapters/Ch6_Results.tex:386-387 | хариулах 5 асуултад буруу ажиллаж M1ens-ийн 3 зөвийг алдагдуулсан (90 → 87); M1a → M1ensr +10/−4, p = 0.18 | M1ens→M1ensr: хариулах 5 асуулт шинээр refused/clarify, 3 нь M1ens-д зөв; 90→87 (+0/−3); M1a→M1ensr +10/−4, p = 0.180 | test/M1ens, test/M1ensr, test/M1a | ✅ | |
| D-31 | Chapters/Ch6_Results.tex:397 | chrF++ Qwen 58.0 / 33.9 | — | — | ⚠ | MT гаралт алга (D-1). |
| D-32 | Chapters/Ch6_Results.tex:398 | chrF++ M0 53.5 / 51.1 | — | — | ⚠ | MT гаралт ба M0 кэш алга. |
| D-33 | Chapters/Ch6_Results.tex:399 | chrF++ M1 74.8 / 73.6 | — | — | ⚠ | MT гаралт алга. |
| D-34 | Chapters/Ch6_Results.tex:400 | Нэр томьёо Qwen/M1: кирилл 46.3/69.0%, латин 26.7/67.5% | — | — | ⚠ | data/mt/v0/terms.jsonl алга. |
| D-35 | Chapters/Ch6_Results.tex:401 | EX хариулах I3t / M0a / M1a = 46.9 / 36.2 / 56.7% | I3t 46.88 ✅, M1a 56.70 ✅, M0a — алга | dev/I3t, dev/M1a | ⚠ | dev/M0a байхгүй. |
| D-36 | Chapters/Ch6_Results.tex:402 | Латин → кирилл үгийн нарийвчлал 89.1% → 94.8% | — | — | ⚠ | scripts/mt/translit_eval.py зөвхөн stdout. |
| D-37 | Chapters/Ch6_Results.tex:403 | Маскласан асуулт (T2 засвар, dev+test 500) 122 → 37 | 122 ✅: build/translations/qwen3.5-9b.jsonl-ийн mn хувилбар (500 мөр)-ын 122-т masked ≠ source; 37 — дахин гаргах гаралт алга | build/translations/qwen3.5-9b.jsonl, qwen3.5-9b.fix.jsonl | ⚠ | fix кэшийн `fix` талбар mn-д spurious_mask 90 (122 − 90 = 32) — 37 шууд гарахгүй; T2 кодоор дахин маскласан гаралт хэрэгтэй. |
| D-38 | Chapters/Ch6_Results.tex:404 | D2 fix → D2 tr: dev нийт +7.7 хувь (p = 0.013) | — | — | ⚠ | dev/D2 fix, dev/D2 tr локалд алга. |
| D-39 | Chapters/Ch6_Results.tex:420 | H4, I3t ~20–30 с/асуулт; dev 300 ≈ 2–2.5 цаг | I3t dev: wall 9 113.1 с / 300 = 30.4 с; 2.53 цаг (хүрээний дээд зах); H4 — алга | dev/I3t (meta.json) | ⚠ | dev/H4 байхгүй; test/H4 нь 180 асуулттай __t4, meta-гүй. |
| D-40 | Chapters/Ch6_Results.tex:421 | B бүлэг ~53 с; prompt 13–20 мянган токен | — | — | ⚠ | dev/B* байхгүй. |
| D-41 | Chapters/Ch6_Results.tex:422 | E2 (8 хувилбар + засвар) ~175 с/асуулт; dev 300 ≈ 14.6 цаг | dev/E2 meta: wall 3 968.4 с = 13.2 с/асуулт (1.1 цаг; index /workspace — A100); test/E2 (T4): 36 630.1 с / 200 = 183.2 с/асуулт (300-д ≈ 15.3 цаг); candidates 8, repair_rounds 2 ✅ | dev/E2, test/E2 (`__s1__h_H4.meta.json`) | ❌ | «dev 300 ≈ 14.6 цаг» хэмжсэн утга биш: ~175 нь test E2-ийн T4 хурдны үнэлгээ (docs/WORKLOG.md:188, 298) ×300. Бодит dev E2 A100 дээр 1.1 цаг; T4 дээрх test E2 183 с/асуулт. «Kaggle T4×2» гарчигтай ч зөрнө. Засвар: «~183 с; test 200 ≈ 10.2 цаг» эсвэл dev-ийг A100 гэж тэмдэглэх. |
| D-42 | Chapters/Ch6_Results.tex:423 | E3c, E4 ≈ 0 (GPU-гүй, E2-ийн хувилбараас) | test/E4 meta derived_from = E2 | test/E4 (meta.json) | ✅ | test/E3c meta-гүй; dev E3c/E4 алга. |
| D-43 | Chapters/Ch6_Results.tex:424 | M1a ~38 с/асуулт; dev 300 ≈ 3.2 цаг | dev/M1a meta: wall 8 031.4 с / 300 = 26.8 с/асуулт, 2.23 цаг; test/M1a 5 264 с / 200 = 26.3 с | dev/M1a, test/M1a (meta.json) | ❌ | Локал run-ууд ~27 с/асуулт, 2.2 цаг. 38 / 3.2 цагийн эх сурвалж олдсонгүй (магадгүй Kaggle notebook-ийн нийт хугацаа эсвэл өөр оролдлого; MADLAD орчуулга кэшээс, 600 орчуулга 634 с л). |
| D-44 | Chapters/Ch6_Results.tex:425 | M1ens ≈ 5 × M1a; сонголт GPU-гүй, 5 гишүүний нийлбэр | dev гишүүдийн gpu_seconds_per_q: 26.8 + 35.7 + 30.4 + 26.6 + 25.4 = 144.9 = 5.4 × M1a; test/M1ens derived_from M1rr | dev/M1a, dev/M1ks, dev/M1g8, dev/M1m, dev/M1rr (summary.json); test/M1ens (meta) | ✅ | |
| D-45 | Chapters/Ch6_Results.tex:426 | M1s7e (8 хувилбар + 2 засвар) ~52 с; fresh 400 ≈ 5.8 цаг; p50 78 с | wall 20 833.0 / 400 = 52.1 с; 5.79 цаг; p50 77.9 с; candidates 8, repair_rounds 2 | fresh/M1s7e (meta, summary) | ✅ | |
| D-46 | Chapters/Ch6_Results.tex:432 | H4 A100: p50 7.9 с, p95 57.5 с | — | — | ⚠ | dev/H4 байхгүй (test/H4 __t4 нь T4, p50 59.1 с). |
| D-47 | Chapters/Ch6_Results.tex:432 | M1a T4 p50 ≈ 61 с | dev/M1a latency p50 61 435.8 мс = 61.4 с | dev/M1a (summary.json) | ✅ | test/M1a p50 65.1 с. |
| D-48 | Chapters/Ch6_Results.tex:435-436 | I3t test 38.5% = E2; 6–8 дахин бага тооцоолол | I3t 77/200 = 38.5%, E2 77/200 = 38.5%; test wall харьцаа 36 630.1 / 5 924.3 = 6.2× | test/I3t, test/E2 | ✅ | dev харьцааг гаргах боломжгүй (dev E2 A100). |
| D-49 | Chapters/Ch6_Results.tex:436-439 | M1ens тооцоолол ≈ 5 дахин; M1a test 50.5% | 5.4× (D-44); 101/200 = 50.5% | dev гишүүд (summary); test/M1a | ✅ | |
| D-50 | Chapters/Ch6_Results.tex:446-447 | M1ensfxv2lk dev 80.3%, test 78.0% | dev 241/300 = 80.33%; test 156/200 = 78.0% | dev/M1ensfxv2lk, test/M1ensfxv2lk | ✅ | |
| D-51 | Chapters/Ch6_Results.tex:448 | fresh 400: 8 домэйн × 50; хариулах 304, боломжгүй 48, хоёрдмол 48; easy 105, medium 232, hard 63 | бүгд таарсан | fresh/M1s7e_v3f (category/difficulty/domain тооллого) | ✅ | |
| D-52 | Chapters/Ch6_Results.tex:449-450 | 4 агент бичиж, 4 агент хянасан; 56 бичлэг засагдсан | — | — | ⚠ | Зохиох/хянах үйл явцын лог локалд алга. |
| D-53 | Chapters/Ch6_Results.tex:450-451 | dev, test, жишээний сангийн 1 135 асуулт | 300 + 200 + (160 + 195 + 280) = 1 135 | evalset/dev.jsonl, evalset/test.jsonl, knowledge/examples.jsonl, knowledge/examples_plus.jsonl, knowledge/examples_plus2.jsonl (мөрийн тоо) | ✅ | Бүрэлдэхүүнийг тайлан заагаагүй; энэ хуваарь яг таарч байна. |
| D-54 | Chapters/Ch6_Results.tex:453-455 | M1ensfxv2lk fresh 183/400 (45.8%), хариулах 133/304 (43.8%); хялбар 53/75 (70.7%), дунд 70/166 (42.2%), хэцүү 10/63 (15.9%) | хуваарь 400, 304, 75, 166, 63 ✅ (fresh-ийн хариулах: easy 75, medium 166, hard 63); тоологч — алга; 53 + 70 + 10 = 133 (дотоод ✅) | fresh/M1s7e_v3f (хуваарь) | ⚠ | results/runs/fresh/M1ensfxv2lk байхгүй. |
| D-55 | Chapters/Ch6_Results.tex:455-457 | M1a fresh-ийн 187 буруу хариулт (2 агент): 32, 31, 28, 24, 16, 15, 14, 12; орчуулга 15 | нийлбэр 187 (дотоод ✅) | — | ⚠ | fresh/M1a jsonl хоосон (0 байт); ангиллын гаралт алга. |
| D-56 | Chapters/Ch6_Results.tex:457-458 | буруу хариултын 156/171-д gold-ийн бүх хүснэгт prompt-д | — | — | ⚠ | fresh/M1a хоосон; 171 = 304 − 133 (M1ensfxv2lk-ийн хариулах алдаа) байж болзошгүй — аль нь ч локалд алга. |
| D-57 | Chapters/Ch6_Results.tex:458-460 | d5 санд D2 8 оролдлогоос нэгийг ч зөв бичээгүй 1 034 асуулт: 74.8 / 20.9 / 2.9 / 1.4% | нийлбэр 100.0% (дотоод) | — | ⚠ | Энэ шинжилгээний гаралт локалд алга. |
| D-58 | Chapters/Ch6_Results.tex:461 | D2 сургалтад 344 жишээ 16 мянган токеноос урт тул хасагдсан | — | — | ⚠ | D2-ийн SFT build_report локалд алга. |
| D-59 | Chapters/Ch6_Results.tex:468-469 | afx 8 хувилбартай M1s7e-д нөлөөлөөгүй (fresh 400, test 200 бүгд өөрчлөгдөөгүй) | summary: refix = afx, refix_changed = 0, refix_stats.kept = 400 / 200 | fresh/M1s7e_v3, test/M1s7e_v3 (summary.json) | ✅ | |
| D-60 | Chapters/Ch6_Results.tex:479 | M1ensfxv2lk: fresh 183, test 156, 339 (56.5%) | test 156 ✅; fresh — алга; 339/600 = 56.5 (дотоод) | test/M1ensfxv2lk | ⚠ | fresh/M1ensfxv2lk байхгүй. |
| D-61 | Chapters/Ch6_Results.tex:480 | M1ensv3: 204, 156, 360 (60.0%) | 360/600 = 60.0 (дотоод) | — | ⚠ | fresh, test M1ensv3 байхгүй. |
| D-62 | Chapters/Ch6_Results.tex:481 | M1s5_v3: 208, 155, 363 (60.5%) | 363/600 = 60.5 (дотоод); rules-гүй fresh/M1s5 = 161 | fresh/M1s5 | ⚠ | fresh/M1s5_v3, test/M1s5(_v3) байхгүй. «5 010 мөр»-ийг D-69-д. |
| D-63 | Chapters/Ch6_Results.tex:482 | M1ens7 (d5 + 5 гишүүн): 207, 161, 368 (61.3%) | 368/600 = 61.33 (дотоод) | — | ⚠ | M1ens7 байхгүй. |
| D-64 | Chapters/Ch6_Results.tex:483 | M1s6_v3: 218, 161, 379 (63.2%) | 379/600 = 63.17 (дотоод); rules-гүй M1s6: fresh 167, test 129 | fresh/M1s6, test/M1s6 | ⚠ | M1s6_v3 байхгүй. «740, 1 028»-ыг D-70-д. |
| D-65 | Chapters/Ch6_Results.tex:484 | M1s7_v3: 236, 161, 397 (66.2%) | 236 + 161 = 397; 66.17% | fresh/M1s7_v3, test/M1s7_v3 | ✅ | «568, 797»-г D-72, D-73-т. |
| D-66 | Chapters/Ch6_Results.tex:485 | M1s7e_v3f (засвар 2, 8 хувилбар): 255, 166, 421 (70.2%) | 255 + 166 = 421; 70.17%; candidates 8, repair_rounds 2 | fresh/M1s7e_v3f, test/M1s7e_v3f | ✅ | |
| D-67 | Chapters/Ch6_Results.tex:488-489 | M1ensv2 fresh 182; rules v3-ын нөлөө +22/−0 (зөвхөн fresh хоёрдмол; dev, test 0) | — | — | ⚠ | M1ensv2/M1ensv3 байхгүй. Шууд бус нотолгоо: fresh/M1s7e_v3f-д rules v3-ын `vague_threshold` дүрэм яг 22 хоёрдмол асуултад, test-д 0 удаа ажилласан (D-110). |
| D-68 | Chapters/Ch6_Results.tex:493-495 | d5: synth_own 2 779 → 1 485; BIRD 930; гар 137; нийт 2 552 | 2 779 ✅ (candidates.jsonl мөр); 1 485 + 930 + 137 = 2 552 (дотоод); 1 485/930/137 — алга | build/synth_own/candidates.jsonl | ⚠ | Шүүлтийн дараах файл ба BIRD/гар жишээний файл локалд алга. |
| D-69 | Chapters/Ch6_Results.tex:495-497 | 8 хувилбар (T = 0.8); 5 010 мөр (2 203 өвөрмөц prompt); LoRA r = 32, 2 эпох, LR 1e-4, A100 bf16; train loss 0.249 | config ✅: config/training.yaml sampling n = 8, temperature 0.8; d5 recipe lora_r 32, epochs 2, LR 1.0e-4, bf16 (жор, гаралт биш); 5 010, 2 203, 0.249 — алга | config/training.yaml | ⚠ | d5 SFT build_report ба trainer log локалд алга. |
| D-70 | Chapters/Ch6_Results.tex:498-501 | d6: 860 → 749 → 740; 247 шийдээгүй, 231 нөхсөн; 1 028 сургалтын + 48 хяналтын мөр; 130 алхмаас 116-д зогсож 100-г ашигласан | — | — | ⚠ | d6 build/trainer гаралт локалд алга. |
| D-71 | Chapters/Ch6_Results.tex:502 | M1s6_v3 fresh хэцүү 16/63 | rules-гүй fresh/M1s6 хэцүү 14/63 (өөр тохиргоо) | fresh/M1s6 | ⚠ | M1s6_v3 байхгүй (tab:fresh-breakdown-ийн 16-тай дотоод уялдаатай). |
| D-72 | Chapters/Ch6_Results.tex:502-504 | d7: 625 бичүүлж 568 шалгалт давсан; олон алхамт 20%, харьцаа 15%, огноо 15%, статистик 10%, DISTINCT/шүүлт/гаралтын хэлбэр/join тус бүр 10% | 568 ✅ (own_d7_clean.jsonl); хувь ✅ train_q7.jsonl (618 мөр): 20.1/14.6/14.9/10.4; 10.4/10.0/10.0/9.7; 625 — олдсонгүй (train_q7 618, own_d7 581) | build/d7/own_d7_clean.jsonl, build/train_q7/train_q7.jsonl | ⚠ | 625 нь анхны ноорог байж болзошгүй; локалд 618. |
| D-73 | Chapters/Ch6_Results.tex:504-505 | d6 rejection sampling 568-аас 336; 797 мөр; 2×T4 QLoRA fp16, LR 1e-4, 2 эпох, 100 алхам, 5.2 цаг; train loss 0.130 | config ✅ (d7 recipe: quantize_4bit, fp16, LR 1.0e-4, epochs 2); 336/797/100/5.2/0.130 — алга | config/training.yaml | ⚠ | d7 SFT файл (d7__arctic-r1-7b.jsonl), trainer log локалд алга. |
| D-74 | Chapters/Ch6_Results.tex:506-507 | M1s7e: 8 хувилбар, 2 засвар | meta candidates 8, repair_rounds 2, sampling true | fresh/M1s7e (meta) | ✅ | |
| D-75 | Chapters/Ch6_Results.tex:507-508 | dev-д E2 нь E1-ээс +4.0 хувь | — | — | ⚠ | dev/E1 байхгүй. |
| D-76 | Chapters/Ch6_Results.tex:518 | M1s2 → M1s5: fresh хариулах +36/−17, 0.013; test хариулах +15/−8, 0.21 | p нь wins/losses-тэй дотоод уялдаатай (0.0127; 0.210) | — | ⚠ | M1s2 (fresh, test), test/M1s5 байхгүй. |
| D-77 | Chapters/Ch6_Results.tex:519 | M1ensv2 → M1ensv3: 182→204; 132→132; 156→156; 108→108 | — | — | ⚠ | M1ensv2/v3 байхгүй. |
| D-78 | Chapters/Ch6_Results.tex:520 | M1s5_v3 → M1s6_v3: +30/−20, 0.20; 138→149; +14/−8, 0.29; 109→114 | p дотоод уялдаатай (0.203; 0.286) | — | ⚠ | _v3 хувилбарууд байхгүй (rules-гүй fresh M1s5→M1s6: нийт +30/−24, хариулах 136→144 — өөр харьцуулалт). |
| D-79 | Chapters/Ch6_Results.tex:521 | M1s6_v3 → M1s7_v3: +38/−20, 0.025; 149→163; +9/−9, 1.0; 114→114 | M1s7_v3: fresh хариулах 163 ✅, test 114 ✅; p дотоод уялдаатай (0.0248; 1.0); хос — алга | fresh/M1s7_v3, test/M1s7_v3 | ⚠ | M1s6_v3 байхгүй. |
| D-80 | Chapters/Ch6_Results.tex:522 | M1s7_v3 → M1s7e_v3: +26/−15, 0.12; +26/−12, 0.034; +9/−5, 0.42; +9/−4, 0.27 | fresh нийт +26/−15 p = 0.117; хариулах +26/−12 p = 0.0336; test нийт +9/−5 p = 0.424; хариулах +9/−4 p = 0.267 | fresh, test: M1s7_v3 → M1s7e_v3 | ✅ | |
| D-81 | Chapters/Ch6_Results.tex:523 | M1s7_v3 → M1s7e_v3f: +32/−13, 0.007; +31/−11, 0.003; +10/−5, 0.30; +9/−4, 0.27 | +32/−13 p = 0.00661; +31/−11 p = 0.00289; +10/−5 p = 0.302; +9/−4 p = 0.267 | fresh, test: M1s7_v3 → M1s7e_v3f | ✅ | |
| D-82 | Chapters/Ch6_Results.tex:528-529 | rules v3: хоёрдмол 15 → 37/48, хариулах өөрчлөгдөөгүй | — | — | ⚠ | M1ensv2/v3 байхгүй (fresh M1s7e → M1s7e_v3 ч 15 → 37 өгдөг ч энэ нь rules v2+v3 хамт). |
| D-83 | Chapters/Ch6_Results.tex:529 | d5 (p = 0.013) | — | — | ⚠ | D-76 (M1s2 алга). |
| D-84 | Chapters/Ch6_Results.tex:529-530 | 8 хувилбар: шүүлтгүй p = 0.034, шүүлттэй p = 0.003 | 0.0336; 0.00289 | D-80, D-81 | ✅ | |
| D-85 | Chapters/Ch6_Results.tex:530-531 | d7: нийт p = 0.025; хариулах +33/−19, p = 0.070 | p дотоод уялдаатай (0.0704); цэвэр +14 = 163 − 149 | — | ⚠ | M1s6_v3 байхгүй. |
| D-86 | Chapters/Ch6_Results.tex:533 | test: d7 +9/−9 | — | — | ⚠ | M1s6_v3 байхгүй (D-79). |
| D-87 | Chapters/Ch6_Results.tex:533 | засваргүй M1s6 → M1s7 (test) +6/−15 (p = 0.078) | нийт 129→120, +6/−15, p = 0.0784 | test/M1s6 → test/M1s7 | ✅ | хариулах +5/−10, p = 0.30. |
| D-88 | Chapters/Ch6_Results.tex:533-534 | 8 хувилбар (test) +10/−5 (p = 0.30) | +10/−5, p = 0.302 | test/M1s7_v3 → test/M1s7e_v3f | ✅ | |
| D-89 | Chapters/Ch6_Results.tex:544 | Хариулах: n 304/151; M1s7_v3 163/114; M1s7e_v3f 183/119 | 304/151; 163/114; 183/119 | fresh, test: M1s7_v3, M1s7e_v3f (`correct` бүлгээр; sum(correct) = нийт зөв) | ✅ | |
| D-90 | Chapters/Ch6_Results.tex:545 | Боломжгүй: 48/24; 34/24; 33/24 | 48/24; 34/24; 33/24 | ижил | ✅ | |
| D-91 | Chapters/Ch6_Results.tex:546 | Хоёрдмол: 48/25; 39/23; 39/23 | 48/25; 39/23; 39/23 | ижил | ✅ | |
| D-92 | Chapters/Ch6_Results.tex:548 | Хялбар: 105/59; 80/52; 85/54 | 105/59; 80/52; 85/54 | ижил | ✅ | Хүндрэл/домэйны мөр нь бүх ангиллын нийт зөв (хариулах биш). |
| D-93 | Chapters/Ch6_Results.tex:549 | Дунд: 232/110; 141/95; 152/98 | 232/110; 141/95; 152/98 | ижил | ✅ | |
| D-94 | Chapters/Ch6_Results.tex:550 | Хэцүү: 63/31; 15/14; 18/14 | 63/31; 15/14; 18/14 | ижил | ✅ | |
| D-95 | Chapters/Ch6_Results.tex:552 | Зээлийн хүсэлт: 50/25; 35/22; 38/22 | applications 50/25; 35/22; 38/22 | ижил | ✅ | |
| D-96 | Chapters/Ch6_Results.tex:553 | Барагдуулалт: 50/25; 33/16; 35/20 | collection 50/25; 33/16; 35/20 | ижил | ✅ | |
| D-97 | Chapters/Ch6_Results.tex:554 | Холимог: 50/25; 26/17; 28/19 | cross 50/25; 26/17; 28/19 | ижил | ✅ | |
| D-98 | Chapters/Ch6_Results.tex:555 | Харилцагч: 50/25; 36/19; 34/20 | customers 50/25; 36/19; 34/20 | ижил | ✅ | |
| D-99 | Chapters/Ch6_Results.tex:556 | Хадгаламж: 50/25; 28/21; 32/20 | deposits 50/25; 28/21; 32/20 | ижил | ✅ | |
| D-100 | Chapters/Ch6_Results.tex:557 | GL ба чиг хандлага: 50/24; 28/20; 34/20 | gl_trends 50/24; 28/20; 34/20 | ижил | ✅ | |
| D-101 | Chapters/Ch6_Results.tex:558 | Зээл: 50/26; 28/24; 28/23 | loans 50/26; 28/24; 28/23 | ижил | ✅ | |
| D-102 | Chapters/Ch6_Results.tex:559 | Төлбөр: 50/25; 22/22; 26/22 | payments 50/25; 22/22; 26/22 | ижил | ✅ | |
| D-103 | Chapters/Ch6_Results.tex:544-559 | M1ensv3, M1s5_v3, M1s6_v3 баганууд (14 мөр × 3 × fresh/test = 84 тоо) | — | — | ⚠ | Тохиргоонууд локалд алга. Дотоод уялдаа ✅: ангилал/хүндрэл/домэйны нийлбэр бүр tab:fresh-steps-тэй таарна (204/156, 208/155, 218/161), хариулах нь tab:fresh-mcnemar-тай (132/108, 138/109, 149/114). |
| D-104 | Chapters/Ch6_Results.tex:564-566 | M1s7e_v3f fresh 255/400 (63.8%; хариулах 183/304 = 60.2%, CI95 54.6–65.5); test 166/200 (83.0%; 119/151 = 78.8%); нийт 421/600 = 70.2% (хариулах 302/455 = 66.4%) | 63.75%; 60.20% W[54.60, 65.54]; 83.0%; 78.81%; 70.17%; 302/455 = 66.37% | fresh/M1s7e_v3f, test/M1s7e_v3f | ✅ | 63.75 → 63.8 (.x5). |
| D-105 | Chapters/Ch6_Results.tex:566-567 | эхний дүнгээс (45.8%) 18.0 хувиар; хариулах 43.8% → 60.2% | 63.75 − 45.75 = 18.0 (арифметик ✅); 60.2 ✅; суурь 45.8/43.8 — алга | fresh/M1s7e_v3f | ⚠ | Суурь fresh/M1ensfxv2lk байхгүй (D-54). |
| D-106 | Chapters/Ch6_Results.tex:567 | хэцүү 18/63 = 28.6%; төлбөр 26/50; зээл, холимог 28/50 | 18/63 = 28.57%; payments 26, loans 28, cross 28 (хамгийн бага гурав) | fresh/M1s7e_v3f | ✅ | |
| D-107 | Chapters/Ch6_Results.tex:568-569 | хариулах 121 алдаа: 110 хариулсан-буруу, 6 татгалзсан, 5 шүүлтээр хариулаагүй | 121: answered 110, refused 6, abstained 5 (5 нь rules-гүй M1s7e-д answered, 8 хувилбартай) | fresh/M1s7e_v3f, fresh/M1s7e | ✅ | |
| D-108 | Chapters/Ch6_Results.tex:571-572 | 2×T4, 4 зэрэгцээ хүсэлт, fresh 400 → 20 833 с (52 с/асуулт); p50 77.9 с, p95 708 с, дундаж 205 с | wall 20 833.0 с, workers 4, Tesla T4 ×2; gpu_seconds_per_q 52.082; latency p50 77 880, p95 707 896, mean 204 754 мс | fresh/M1s7e (meta, summary) | ✅ | |
| D-109 | Chapters/Ch6_Results.tex:572-573 | M1s7_v3 4.0 хувиар (24 асуулт) доогуур | 421 − 397 = 24; 24/600 = 4.0 | D-65, D-66 | ✅ | |
| D-110 | Chapters/Ch6_Results.tex:577-579 | rules v3 fresh-ийн 22 хоёрдмол асуултад ажилласан (dev, test 0); хасвал 401/600 (66.8%) | fresh/M1s7e_v3f `reselect.rule = vague_threshold`: 22 (бүгд хоёрдмол, бүгд clarify); test 0; 22-ын 2-ыг rules-гүй M1s7e зөв хариулсан → 255 − 20 + 166 = 401 = 66.83% | fresh/M1s7e_v3f, fresh/M1s7e, test/M1s7e_v3f | ✅ | dev-ийн 0-ийг шалгах боломжгүй (dev M1s7e_v3f алга). Контрфактыг rules-гүй run-ий хариултаар ойролцоолсон. |
| D-111 | Chapters/Ch6_Results.tex:580-582 | 70.2%; fresh2 304 асуулт | D-66; fresh2 n = 304 | fresh2/M1s7e_v3f (summary.json) | ✅ | |
| D-112 | Chapters/Ch6_Results.tex:583-584 | хүний англи орчуулгатай M1s5: MADLAD-аас +38/−18 (p = 0.010) | p дотоод уялдаатай (0.0105) | — | ⚠ | fresh/M1s5-д зөвхөн mn хувилбар; en хувилбарын run локалд алга. |
| D-113 | Chapters/Ch6_Results.tex:586-588 | 2026-11-16, Kaggle 2×T4, fresh2 304 асуулт нэг удаа; 17 299 с; гүйцэтгэлийн алдаа 0; 304 бүгд MADLAD M1 | started 2026-11-16 ✅; Tesla T4 ×2 ✅; 304, sessions 1 ✅; **wall_seconds 14 328.6** ❌; executable_pct 100 ✅; m1_madlad_improved_fresh2.meta.json n = 304 ✅; options fresh M1s7e_v3f-тэй ижил, adapter d7 ✅ | fresh2/M1s7e (meta, summary); build/translations/m1_madlad_improved_fresh2.meta.json | ❌ | 17 299 с = Kaggle notebook V42-ийн нийт хугацаа «4 ц 48 мин» (docs/WORKLOG.md:1606), run-ийн хугацаа биш. fresh3-т (D-132) run-ийн wall-ийг ашигласан тул тодорхойлолт зөрнө → 14 329 с (47 с/асуулт) болгох. Мөн code_digest fresh-ийнхээс өөр (2fff1baa318c → 0b2325f94aaa) — «хөлдөөсөн» нь тохиргооны утгаар. |
| D-114 | Chapters/Ch6_Results.tex:598 | M1s7e: 140 (46.1%), 40.5–51.7, 121, 9, 10 | 140 (46.05) W[40.53, 51.67]; 121; 9; 10 | fresh2/M1s7e | ✅ | 46.05 → 46.1 (.x5). |
| D-115 | Chapters/Ch6_Results.tex:599 | M1s7e_v3: 162 (53.3%), 47.7–58.8, 120, 28, 14 | 162 (53.29) W[47.67, 58.82]; 120; 28; 14 | fresh2/M1s7e_v3 | ✅ | |
| D-116 | Chapters/Ch6_Results.tex:600 | M1s7e_v3f: 172 (56.6%), 51.0–62.0, 125 (53.9%), 33, 14 | 172 (56.58) W[50.96, 62.03]; 125 (53.88); 33; 14 | fresh2/M1s7e_v3f | ✅ | |
| D-117 | Chapters/Ch6_Results.tex:605-606 | 56.6% (хариулах 53.9%); fresh 63.8%, test 83.0% | 56.58; 53.88; 63.75; 83.0 | fresh2/M1s7e_v3f; fresh, test M1s7e_v3f | ✅ | |
| D-118 | Chapters/Ch6_Results.tex:607-608 | хэцүү 10/48 = 20.8%; cross 10/29 = 34.5% хамгийн сул; төлбөр 69.0% хамгийн сайн | by_difficulty hard 10/48; by_domain cross 10/29 (хамгийн бага), payments 20/29 = 68.97% (хамгийн их) | fresh2/M1s7e_v3f (runs_metrics.json, хариулах) | ✅ | |
| D-119 | Chapters/Ch6_Results.tex:608-610 | 232-ын 155 (66.8%)-д 8 хувилбарын ядаж нэг зөв; 125 сонгосон; 30 (12.9 хувь) | oracle (бүх 232 хариулах): 155 = 66.81%; 155 − 125 = 30 = 12.93 pp | fresh2/M1s7e_v3f (d_sealed.py, whitelisted key) | ✅ | runs_metrics-ийн oracle_at_k 67.10% нь n_multi = 231 хуваарьтай (1 асуулт 0 хувилбартай). |
| D-120 | Chapters/Ch6_Results.tex:610-611 | 3 сан (904 асуулт) дээр 593 (65.6%) | 166 + 255 + 172 = 593; 200 + 400 + 304 = 904; 65.60% | test, fresh, fresh2: M1s7e_v3f | ✅ | |
| D-121 | Chapters/Ch6_Results.tex:613-616 | 512 шинэ асуулт (хүнд 280, cross 154); 472 үлдсэн; 622 мөр; 2 эпох | train_q8.jsonl 512 (hard 280, cross 154); own_d8_clean.jsonl 472; d8__arctic-r1-7b.jsonl 622 (build_report samples 622); d8 recipe epochs 2 | build/train_q8/train_q8.jsonl; build/d8/own_d8_clean.jsonl, build/d8/d8__arctic-r1-7b.jsonl, build/d8/build_report.json; config/training.yaml | ✅ | results/runs-ээс гадуурх машины гаралт (exec_stats: in 512, kept 486). |
| D-122 | Chapters/Ch6_Results.tex:616-617 | M1s8e_v3f нь M1s7e_v3f-тэй ижил тохиргоо (8 хувилбар, 2 засвар, шүүлт, rules v3), зөвхөн d8 | meta options-ийн ялгаа зөвхөн adapter d7 → d8; candidates 8, repair_rounds 2 | fresh/M1s7e_v3f, fresh/M1s8e_v3f (meta) | ✅ | code_digest өөр (2fff1baa318c → b6901cc5520f). |
| D-123 | Chapters/Ch6_Results.tex:617-618 | fresh3: 8 домэйн × 38; хариулах 232, боломжгүй 40, хоёрдмол 32 | домэйн тус бүр 38; 232/40/32 | fresh3/M1s8e_v3f (d_sealed.py; runs_metrics) | ✅ | fresh2 ч мөн 8 × 38. |
| D-124 | Chapters/Ch6_Results.tex:619-620 | fresh-ийн эхний 100 асуултын түүхий тоо: d8 63, d7 60 | файлын дарааллаар эхний 100 мөрийн `correct`: M1s8e 63, M1s7e 60 | fresh/M1s8e, fresh/M1s7e | ✅ | `raw_correct`-оор 60/57, id-аар эрэмбэлбэл 62/58 — «түүхий тоо» = rules-гүй run-ий `correct`. |
| D-125 | Chapters/Ch6_Results.tex:632 | fresh (дүрэмгүй): d7 193 (48.2%), d8 207 (51.8%), +22/−8, 0.016 | 193/400 = 48.25; 207/400 = 51.75; +22/−8, p = 0.0161 | fresh/M1s7e → fresh/M1s8e | ✅ | Хоёр .x5 зах эсрэг чиглэлд бөөрөнхийлөгдсөн (48.25 → 48.2, 51.75 → 51.8) — дүрмээр зөвшөөрнө. |
| D-126 | Chapters/Ch6_Results.tex:633 | test (дүрэмгүй): 125 (62.5%), 129 (64.5%), +8/−4, 0.39 | +8/−4, p = 0.388 | test/M1s7e → test/M1s8e | ✅ | |
| D-127 | Chapters/Ch6_Results.tex:634 | fresh _v3f: 255 (63.8%), 262 (65.5%), +19/−12, 0.28 | +19/−12, p = 0.281 | fresh/M1s7e_v3f → fresh/M1s8e_v3f | ✅ | |
| D-128 | Chapters/Ch6_Results.tex:635 | test _v3f: 166 (83.0%), 163 (81.5%), +4/−7, 0.55 | +4/−7, p = 0.549 | test/M1s7e_v3f → test/M1s8e_v3f | ✅ | |
| D-129 | Chapters/Ch6_Results.tex:636 | нийт 600 _v3f: 421 (70.2%), 425 (70.8%), +23/−19, 0.64 | 421; 425 (70.83%); fresh + test: +23/−19, p = 0.644 | fresh, test: M1s7e_v3f → M1s8e_v3f | ✅ | 600-гийн p: fresh, test-ийн wins/losses-ийг нэмж binom_two_sided-оор (арга дээр). |
| D-130 | Chapters/Ch6_Results.tex:641-642 | 600 асуулт (дүрэмгүй) +30/−12, p = 0.008; шүүлт+дүрмийн дараа p = 0.64 | +30/−12, p = 0.00792; 0.644 | fresh, test: M1s7e → M1s8e | ✅ | |
| D-131 | Chapters/Ch6_Results.tex:621, 644 | 421; 425 ≥ 421 | 421, 425 | D-129 | ✅ | |
| D-132 | Chapters/Ch6_Results.tex:644-646 | 2026-11-23, 2×T4, fresh3 304 асуулт нэг удаа; 12 766 с; 42 с/асуулт; хугацаа хэтэрсэн 0; 304 бүгд MADLAD M1 | started 2026-11-23; T4 ×2; sessions 1; wall 12 765.7 с; gpu_seconds_per_q 41.992; infra_unsaved 0, executable 100%, error_stages-д timeout алга; m1_madlad_improved_fresh3.meta.json n = 304 | fresh3/M1s8e (meta, summary); build/translations/m1_madlad_improved_fresh3.meta.json | ✅ | |
| D-133 | Chapters/Ch6_Results.tex:656 | M1s8e: 154 (50.7%), 45.1–56.2, 130, 12, 12 | 154 (50.66) W[45.06, 56.23]; 130; 12; 12 | fresh3/M1s8e | ✅ | |
| D-134 | Chapters/Ch6_Results.tex:657 | M1s8e_v3f: 175 (57.6%), 51.9–63.0, 132 (56.9%), 30, 13 | 175 (57.57) W[51.95, 62.99]; 132 (56.90); 30; 13 | fresh3/M1s8e_v3f | ✅ | 51.95 → 51.9 (.x5). |
| D-135 | Chapters/Ch6_Results.tex:662-664 | 57.6% (хариулах 56.9%); fresh2 56.6%-тай CI давхцана; «57 орчим хувь» | CI [50.96, 62.03] ба [51.95, 62.99] давхцана | fresh2/M1s7e_v3f, fresh3/M1s8e_v3f | ✅ | |
| D-136 | Chapters/Ch6_Results.tex:664-665 | fresh-ийн 65.5%-иас 7.9 хувиар доогуур (хоёр түүврийн тест, p ≈ 0.03) | 65.50 − 57.57 = 7.93; pooled z-тест p = 0.032 | fresh/M1s8e_v3f, fresh3/M1s8e_v3f | ✅ | Yates-тай χ² p = 0.038. |
| D-137 | Chapters/Ch6_Results.tex:665-666 | дүрэм+шүүлт +22/−1; боломжгүй 12 → 30; хариулах +3/−1 | нийт +22/−1; unans 12 → 30; хариулах +3/−1 (p = 0.625) | fresh3/M1s8e → fresh3/M1s8e_v3f (mcn.py) | ✅ | |
| D-138 | Chapters/Ch6_Results.tex:666-667 | хоёрдмол 32-оос 3-т тодруулга (fresh 48-аас 24) | fresh3 v3f amb_clarify 3; fresh M1s8e_v3f amb_clarify 24 | fresh3/M1s8e_v3f, fresh/M1s8e_v3f | ✅ | |
| D-139 | Chapters/Ch6_Results.tex:668-669 | 232-ын 156 (67.2%)-д ядаж нэг зөв; 132 сонгосон; зай 24 (10.3 хувь); 76-д зөв хувилбар алга | oracle 156/232 = 67.24%; 24 = 10.34 pp; 232 − 156 = 76 | fresh3/M1s8e_v3f (d_sealed.py) | ✅ | |
| D-140 | Chapters/Ch6_Results.tex:669-670 | хялбар 84.5% (60/71), дунд 52.2% (59/113), хэцүү 27.1% (13/48) | by_difficulty 60/71, 59/113, 13/48 | fresh3/M1s8e_v3f (runs_metrics.json) | ✅ | |
| D-141 | Chapters/Ch6_Results.tex:670 | зээл 13/29 = 44.8% хамгийн сул; хүсэлт, харилцагч 19/29 = 65.5% хамгийн сайн | loans 13/29 (хамгийн бага); applications, customers 19/29 (хамгийн их) | fresh3/M1s8e_v3f (runs_metrics.json) | ✅ | |

#### Локалд байхгүй гаралт (⚠-ийн шалтгаан)
- dev/M0a (хавтас бүхэлдээ) — D-5, D-35
- dev/E4 (хавтас; зөвхөн test/E4 бий) — D-7
- dev/H4 (хавтас; test/H4 нь 180 асуулттай `__t4`, meta-гүй) — D-39, D-46
- dev/B* (B бүлэг) — D-40
- dev/E1 — D-75
- dev/D2 fix, dev/D2 tr — D-38
- fresh/M1ensfxv2lk (хавтас) — D-54, D-60, D-105
- fresh, test M1ensv2 ба M1ensv3 — D-61, D-67, D-77, D-82, D-103
- fresh/M1s5_v3, test/M1s5, test/M1s5_v3 — D-62, D-76, D-78, D-103
- fresh, test M1ens7 — D-63
- fresh/M1s6_v3, test/M1s6_v3 — D-64, D-71, D-78, D-79, D-85, D-86, D-103
- fresh, test M1s2 — D-76, D-83
- fresh/M1s5-ийн англи (en) хувилбар — D-112
- fresh/M1a (jsonl хоосон 0 байт, summary/meta-гүй) — D-55, D-56
- MT хэмжүүрийн гаралт: data/mt/ (v0/terms.jsonl, v2/pairs.jsonl, v2/sft/sft_madlad.jsonl) локалд алга; scripts/mt/baseline_dev.py, term_accuracy.py, translit_eval.py зөвхөн stdout-д хэвлэдэг; Kaggle /kaggle/working/mt/madlad_m1/val_report.json алга; M0 орчуулгын кэш алга — D-1, D-2, D-3, D-4, D-31, D-32, D-33, D-34, D-36. (Тэмдэглэл: Qwen/M1-ийн chrF++-ийг build/translations/*.jsonl + evalset/dev.jsonl-оос baseline_dev.py-ээр read-only дахин тооцох боломжтой, гэхдээ brief-ийн дагуу хийгээгүй.)
- T2 засвартай дахин маскласан гаралт (37) — D-37
- reranker-ийн recall хэмжилт (77.2 → 79.3%); зөвхөн сонголтын файл build/rerank/*.json бий — D-16
- Сургалтын гаралт: D2 SFT build_report (344), d5 шинжилгээ (1 034), d5/d6/d7 SFT build_report ба trainer log (5 010 / 2 203 / 1 028 / 48 / 797 мөр, loss 0.249 / 0.130, алхам, цаг), d5 шүүлтийн дараах файл (1 485 / 930 / 137), d7 анхны 625, fresh зохиох/хянах лог (56), M1a fresh-ийн алдааны ангилал — D-52, D-55, D-57, D-58, D-68, D-69, D-70, D-72, D-73

#### 📚 Ном зүйн тоо (04-citations-д шалгана)
- Энэ хэсэгт гадны бүтээлд хамаарах гүйцэтгэлийн тоо алга (MADLAD-400-3B, Qwen3.5-9B, Arctic-R1-7B, bge-reranker-v2-m3 дахь тоо нь загварын нэрийн хэсэг).

#### Тоолол
✅ 90 · ❌ 3 · ⚠ 48 (нийт 141 мөр); шалгасан нийт тоо: 807 (✅ мөрүүдэд 499; ⚠ мөрүүдэд 295, үүнээс ≈41 нь хэсэгчлэн локал өгөгдлөөр батлагдсан, бусад нь дотоод уялдаагаар л шалгагдсан; ❌ мөрүүдэд 13, үүнээс зөрсөн нь 5: 175, 14.6, 38, 3.2, 17 299).

### E — Ch6 (673–846: зорилго/таамаглалын биелэлт, хязгаарлалт, §validity, ёс зүй, бүлгийн дүгнэлт), Ch5 (бүтэн), Хавсралт А, Б, В, Г

| # | Байршил (файл:мөр) | Тайлан дахь тоо | Дахин тооцоолсон | Эх файл | Төлөв | Тайлбар |
|---|---|---|---|---|---|---|
| E-1 | Chapters/Ch6_Results.tex:684 | H1: A7 → B5 +12.0 хувь (dev); нийт 7 → 43; ямар ч хослолд p ≤ 2.1×10⁻⁷ | A7 dev mn нийт 7/300 (2.33%); B5 алга; 43/300 = 14.33% гэвэл +12.0; хамгийн муу хослол +43/−7 → p = 2.1e-7 | results/runs/dev/A7/arctic-r1-7b__mn__s0.jsonl | ⚠ | B5 dev локалд алга (тайлан ч асуулт бүрийн гаралт хадгалагдаагүй гэж бичсэн). A7 = 7 ба p-ийн дээд хязгаар (математик) зөв. |
| E-2 | Chapters/Ch6_Results.tex:684 | H1: жишээний сан 160 → 579 (224 нь dev-ийн асуулт); I3t-д орчуулгын кэш мөн солигдсон | build/index/meta.json examples 160; build/index_plus_dev.json examples 579, include_dev = true (= 160 + 195 + 224); E2 meta index 160, dev/test I3 meta 579; dev хариулах 224; I3t meta translation_cache qwen3.5-9b.fix (I3: null) | build/index/meta.json; build/index_plus_dev.json; results/runs/{dev,test}/I3/arctic-r1-7b__mn__s0.meta.json | ✅ | build/* нь results/runs-ээс гадуурх машин гаралт. |
| E-3 | Chapters/Ch6_Results.tex:684 | H1: H4 → I3 хариулах dev +27/−12, p = 0.024; test +21/−9, p = 0.043; 6-гүй +19/−9, p = 0.087 | dev H4 алга; test H4 зөвхөн 180 асуултын __t4 (өөр, бүрэн бус run): __t4 → I3 хариулах +19/−10 (138 хос), p = 0.14 — нотолгоо биш; p-ууд wins/losses-оос дотоод нийцтэй (0.0237; 0.0428; 0.0872) | results/runs/test/H4/arctic-r1-7b__mn__s0__t4.jsonl (зөвхөн лавлах) | ⚠ | 200 асуултын (A100) test H4 ба dev H4 локалд алга. |
| E-4 | Chapters/Ch6_Results.tex:685 | H2: D2 fix → D2 tr +7.7 хувь (+51/−28, p = 0.013; хариулах +46/−19, p = 0.0011) | dev D2 fix, D2 tr алга; p дотоод нийцтэй (0.0128; 0.00109); 81 − 58 = 23 = 51 − 28 | — | ⚠ | |
| E-5 | Chapters/Ch6_Results.tex:685 | H2: test D2 → H4 нийт p = 8.6×10⁻⁴; хариулах +26/−15, p = 0.12 | test D2 ба H4(200) алга; +42/−16 → p = 8.62e-4, +26/−15 → p = 0.117 (дотоод нийцтэй) | — | ⚠ | |
| E-6 | Chapters/Ch6_Results.tex:685 | H2: I3t → M1a +9.8 хувь (dev, +40/−18, p = 0.0054); test хариулах +12.6 хувь (p = 0.0066); 13-гүй p = 0.047; 6-г ч хасвал +21/−12, p = 0.16 | dev хариулах 105→127 (46.88→56.70%, +9.82), +40/−18, p = 0.00535; test 62→81 (41.06→53.64%, +12.58), +32/−13, p = 0.00661; 13-гүй +25/−12, p = 0.0470; 19-гүй +21/−12, p = 0.163 | results/runs/{dev,test}/I3t/arctic-r1-7b__mn__s0.jsonl; results/runs/{dev,test}/M1a/arctic-r1-7b__mn__s0.jsonl | ✅ | +9.8 нь хариулах боломжтой EX-ийн зөрүү (нийтээр +9.33). |
| E-7 | Chapters/Ch6_Results.tex:686 | H3: B5 → D2 +1.4 хувь; B5 tr → D2 tr 82 → 81 (+12/−13, p = 1.0; хариулах +12/−11) | dev B5, D2, B5 tr, D2 tr алга; +12/−13 → p = 1, 82 − 81 = 13 − 12 дотоод нийцтэй | — | ⚠ | |
| E-8 | Chapters/Ch6_Results.tex:686 | H3: d5 (өөрийн DB-ийн 5 010 мөр) D2-оос fresh хариулах +36/−17 (p = 0.013); d7 vs d6 нийт +38/−20 (p = 0.025; хариулах p = 0.070); test d5 p = 0.21, d7 +9/−9 | Эх хүснэгт (Ch6:518–521) нь M1s2 → M1s5 ба M1s6_v3 → M1s7_v3; M1s2, M1s6_v3 (fresh ба test), test M1s5 локалд алга. Локал ойролцоо хос (v3-гүй) fresh M1s6 → M1s7: нийт +39/−24 (p = 0.077), хариулах +31/−21 (p = 0.21); test M1s6 → M1s7 нийт +6/−15 — өөр хос. p-ууд дотоод нийцтэй (0.0127; 0.0247; +33/−19 → 0.0704; +15/−8 → 0.21; 1.0) | results/runs/fresh/M1s6, M1s7/arctic-r1-7b__mn__s0.jsonl (лавлах) | ⚠ | 5 010 мөрийн d5 сургалтын өгөгдөл локалд алга. |
| E-9 | Chapters/Ch6_Results.tex:687 | H4: test H4 → E2 хариулах +17/−3, p = 0.0026; нийт p = 0.12 | test H4(200) алга; __t4 (180) → E2 хариулах +15/−4, p = 0.019 — өөр run; +17/−3 → p = 0.00258 дотоод нийцтэй | — | ⚠ | |
| E-10 | Chapters/Ch6_Results.tex:687 | H4: test M1a → M1ens хариулах +10/−1, p = 0.012; 13 ба 6-гүй +8/−1, p = 0.039; dev +11/−1, p = 0.006 | test +10/−1, p = 0.0117; 132 асуулт дээр +8/−1, p = 0.0391; dev +11/−1, p = 0.00635 | results/runs/{dev,test}/M1a, M1ens/arctic-r1-7b__mn__s0.jsonl | ✅ | 0.00635 → «0.006». |
| E-11 | Chapters/Ch6_Results.tex:693–696 | Хязг.(1): «таамаг», «өрсөлдөгч» dev-д 0, зөвхөн test-ийн 4 асуултад; E3c-ийн босго 0.5 | dev question_mn-д 0; test: «таамаг» A053, K062, X052; «өрсөлдөгч» L057 (4, бүгд боломжгүй); test E4 reselect.rule эдгээр 4-т (future ×3, missing_data); experiments.yaml E3c abstain_threshold 0.5 | evalset/dev.jsonl; evalset/test.jsonl; results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl; config/experiments.yaml | ✅ | |
| E-12 | Chapters/Ch6_Results.tex:697 | Хязг.(2): 178 асуулт (аль ч тохиргоо шийдээгүй dev 53, test 55 + санамсаргүй 70); буруу 0, эргэлзээтэй 6 | 53 + 55 + 70 = 178 ✓; дахин шалгалтын гаралт локалд алга; локал бүх mn run-аар шийдэгдээгүй хариулах асуулт dev 31, test 17 (11-02-оос өмнөх run-аар 31/31); огнооны аль ч хэсэгт 53/55 хамт давтагдсангүй | results/runs/{dev,test}/*/ (лавлах) | ⚠ | Тухайн үеийн тохиргооны олонлог тодорхойгүй; олон тохиргоо (D2, H4, B5…) локалд алга. |
| E-13 | Chapters/Ch6_Results.tex:697–700 | Хязг.(2): 13 gold SQL (dev K010, P009, K018, K029, K038, P008, P031–P033; test X028, P010, K007, K047) валют ялгахгүй; «PostgreSQL дээр шалгаагүй (нээлттэй)» | g1_currency.json: яг эдгээр 13 (dev 9 + test 4), бүгд same_result = true; summary checked 13, differs_with_usd [] | results/g1_currency.json (results/runs-ээс гадуур) | ❌ | ID ба тоо таарна, гэхдээ «шалгаагүй (нээлттэй)» нь хуучирсан өгүүлбэр: шалгалт хийгдэж 13/13 ижил гарсан — Ch6:781–782 өөрөө ч ингэж бичсэн (дотоод зөрчил). |
| E-14 | Chapters/Ch6_Results.tex:700–701 | Хязг.(3): test D2, H4 — A100; E2, E3c, I3 — T4 | test E2, I3 meta-д serving.gpu алга (зөвхөн хожмын M1* run-д бий); test D2/H4(200) алга. Шууд бус: test E2 183 с/асуулт, dev E2 13 с/асуулт | results/runs/test/E2/arctic-r1-7b__mn__s1__h_H4.meta.json; results/runs/test/I3/arctic-r1-7b__mn__s0.meta.json | ⚠ | |
| E-15 | Chapters/Ch6_Results.tex:701–702 | Хязг.(4): test 200 асуулт (±7 хувь орчим) | n = 200; p = 0.5 үеийн Wilson 95% хагас өргөн 6.93 пп | evalset/test.jsonl | ✅ | |
| E-16 | Chapters/Ch6_Results.tex:702 | Хязг.(5): E3c dev-д 300-аас 110-т тодруулга | dev E3c алга → eval/report.py derive_abstention (0.5, clarify)-г dev E2 дээр давтав: clarify 110, нийт 137. Арга нь test E2 → test E3c-ийг асуулт бүрээр 0 зөрүүтэй давтсан (93; clarify 54) | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl (+ test/E2, test/E3c баталгаажуулалт) | ✅ | Дахин тооцоолол (dev битүүмжлэгдээгүй). |
| E-17 | Chapters/Ch6_Results.tex:704–705 | Хязг.(7): E2 (E3c, E4, E5h) 3 seed-ийн оронд зөвхөн seed 1 | dev/test E2 meta options.seeds [1, 2, 3], seed = 1; зөвхөн __s1__ файл; test E3c/E4 ч s1 | results/runs/{dev,test}/E2/arctic-r1-7b__mn__s1__h_H4.meta.json | ✅ | E5h локалд алга. |
| E-18 | Chapters/Ch6_Results.tex:705–708 | Хязг.(8): H, E, I, M бүлгийн run (M1a, M1ens ч) англи орчуулгыг өгдөг (en_prompt) | meta translate_mode = en_prompt: dev/test E2, I3, I3t, M1a, M1ens | results/runs/{dev,test}/{E2,I3,I3t,M1a,M1ens}/*.meta.json | ✅ | Тохиргооны баримт. |
| E-19 | Chapters/Ch6_Results.tex:711–715 | Хязг.(10): L058-д D2 зөв, H4, E2, E4, I3, I3t татгалзсан; D2 → H4 хоёрдмол +7/−1; P014 «цалингаас суутгах» → «цалин» | test E2, E4, I3, I3t (мөн E4f, M1a, M1r, M1ens, M1ensr) L058 = refused ✅; H4 зөвхөн __t4-д refused; D2 алга → «D2 зөв» ба +7/−1 шалгагдахгүй (+7/−1 → p = 0.0703); dev-ийн «өөрчил»-тэй 3 асуулт (A054, C063, K063) бүгд боломжгүй (бичих хүсэлт) ✅; P014 test E4-д missing_data дүрмээр refused ✅ | results/runs/test/{E2,E4,I3,I3t}/; results/runs/test/H4/arctic-r1-7b__mn__s0__t4.jsonl; evalset/dev.jsonl | ⚠ | |
| E-20 | Chapters/Ch6_Results.tex:731 | Мэдр.(1): dev D2 → D2 tr +11.3; D2 fix → D2 tr +7.7 (+51/−28, p = 0.013); кодын засвар +3.7 | dev D2, D2 fix, D2 tr алга; дотоод нийцтэй: 47/58/81 (300-аас) → +11.33, +7.67, +3.67; 81 − 58 = 51 − 28 | — | ⚠ | |
| E-21 | Chapters/Ch6_Results.tex:732 | Мэдр.(2): test D2 → H4 нийт +42/−16, p = 8.6×10⁻⁴; хариулах +26/−15, p = 0.12 | D2, H4(200) алга; p дотоод нийцтэй; 42 + 26 = 68 (34.0%), 37 + 26 − 15 = 48 (31.8%) — tab:test-тэй нийцтэй | — | ⚠ | |
| E-22 | Chapters/Ch6_Results.tex:733 | Мэдр.(2): test E2 → E4 нийт +14/−1, p = 0.001; хариулах +3/−1, p = 0.63 | нийт 77→90, +14/−1, p = 9.77e-4; хариулах 62→64, +3/−1, p = 0.625 | results/runs/test/E2, E4/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | 0.625 → 0.63 (.x5 хил). |
| E-23 | Chapters/Ch6_Results.tex:734 | Мэдр.(3): үргэлж тодруулах — test 24.5%, dev 25.3% | test (24 + 25)/200 = 24.5%; dev (38 + 38)/300 = 25.33% (тодруулга нь боломжгүй/хоёрдмолд зөв, хариулах боломжтойд 0) | evalset бүрэлдэхүүн (runs_metrics n_unans/n_amb) | ✅ | |
| E-24 | Chapters/Ch6_Results.tex:734 | Мэдр.(3): D2 (21.0, 15.7%) | test D2 42/200, dev D2 47/300 — локалд алга; суурь > D2 нь дотоод нийцтэй | — | ⚠ | |
| E-25 | Chapters/Ch6_Results.tex:735 | Мэдр.(4): test E3c 93/200 (46.5%), E4 90/200 (45.0%); dev E3c 137 | test E3c 93 (46.5%), E4 90 (45.0%); dev E3c 137 (E-16-ийн дахин гаргалт) | results/runs/test/E3c, E4/arctic-r1-7b__mn__s1__h_H4.jsonl; results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| E-26 | Chapters/Ch6_Results.tex:735 | Мэдр.(4): dev E4 159 | dev E4 алга (reselect нь DB шаарддаг тул дахин гаргах боломжгүй) | — | ⚠ | |
| E-27 | Chapters/Ch6_Results.tex:736 | Мэдр.(5): E4 90/200 (45.0%); E2 → E4 p = 0.001 → 86/200 (43.0%); +10/−1, p = 0.012; I3tr 90 → 86; 2 үг dev-д 0 | E4 90 ✅; p 9.77e-4 ✅; E4adj (4 асуулт E4f-ийн гаралтаар; E4f→E4 зөвхөн 15 дүрмийн асуултаар ялгаатай) 86 (43.0%) ✅; E2 → E4adj +10/−1, p = 0.0117 ✅; **I3tr → 88 (44.0%)**; dev 0 ✅ | results/runs/test/{E2,E4,E4f}/arctic-r1-7b__mn__s1__h_H4.jsonl; results/runs/test/{I3t,I3tr}/arctic-r1-7b__mn__s0.jsonl | ❌ | I3tr = I3t + vote_filter + дүрэм. Үг хасагдахад 4 асуулт шүүлт рүү орно: I3t-ийн A053 (result_hash = нэг мөр (NULL, 0)), K062 (нэг мөр (0)) нь degenerate → abstained → боломжгүйд зөв (I3t→I3tr-д бусад 13 degenerate нэг мөрт гаралт бүгд abstained болсноор баталгаажсан); зөвхөн X052, L057 (degenerate биш, текст литералгүй, FROM-той) алдагдана → 90 − 2 = 88. Тайлангийн 86 нь шүүлтийг тооцоогүй. tab:test-ийн тайлбар (Ch6:137, энэ хэсгээс гадуур) ч «I3tr 86» гэж давтана. |
| E-28 | Chapters/Ch6_Results.tex:737 | Мэдр.(5): M1ensr 120/200 (60.0%), M1r 113/200 (56.5%) → M1ensr ≈117 (58.5%), M1r 109–113; «M1a-ийн эдгээрийн гаралт локалд алга» | 120 ✅, 113 ✅; M1ensr adj 117 (58.5%) ✅ (M1ens аль хэдийн шүүлттэй: A053 abstained, K062/X052/L057 answered-буруу, FROM-той); **M1r adj = 112 (56.0%)**: test M1a JSONL-д 4 асуулт бүгд бий (answered); X052 хоосон, A053/K062 degenerate → M1r-ийн шүүлтээр abstained (M1a→M1r-д бусад 8 хоосон гаралт бүгд abstained) → зөв; зөвхөн L057 алдагдана (текст литералгүй) | results/runs/test/{M1a,M1r,M1ens,M1ensr}/arctic-r1-7b__mn__s0.jsonl | ❌ | 109–113 муж 112-ыг агуулдаг ч доод хязгаар ба «гаралт локалд алга» гэсэн үндэслэл буруу; локал өгөгдлөөр 112 (L057 bad-literal байсан тохиолдолд л 113). tab:test-ийн тайлбар (Ch6:138) ч давтана. |
| E-29 | Chapters/Ch6_Results.tex:738 | Мэдр.(6): I3t → M1a test хариулах 62 → 81, +32/−13, p = 0.0066; 13-гүй 59 → 72 (52.2%), +25/−12, p = 0.047 | 62→81, +32/−13, p = 0.00661; 13-гүй 59→72/138 (52.17%), +25/−12, p = 0.0470 | results/runs/test/{I3t,M1a}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-30 | Chapters/Ch6_Results.tex:739 | Мэдр.(7): 62 → 81/151 (53.6%), p = 0.0066; 6-гүй 60 → 75/145 (51.7%), +28/−13, p = 0.028; 6 ба 13-гүй 57 → 66/132 (50.0%), +21/−12, p = 0.16; 6-д M1a 6/6, I3t 2/6 | бүгд яг давтагдсан (51.72%, p = 0.0275; 50.00%, p = 0.163; 6-д M1a 6, I3t 2) | results/runs/test/{I3t,M1a}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-31 | Chapters/Ch6_Results.tex:740 | Мэдр.(6,7): M1a → M1ens 81 → 90/151 (59.6%), +10/−1, p = 0.012; 6 ба 13-гүй 66 → 73/132 (55.3%), +8/−1, p = 0.039; 19-д M1a 15, M1ens 17 (6-д 6/6) | бүгд яг давтагдсан (p = 0.0117; 0.0391) | results/runs/test/{M1a,M1ens}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-32 | Chapters/Ch6_Results.tex:745–746 | (1) D2 → D2 tr +11.3; кодын засвар +3.7 | E-20-тай ижил — локалд алга, дотоод нийцтэй | — | ⚠ | |
| E-33 | Chapters/Ch6_Results.tex:747–748 | (2) D2 → H4: боломжгүй +9/−0 (p = 0.004), хоёрдмол +7/−1 (p = 0.07) | D2 алга; p дотоод нийцтэй (0.0039; 0.0703); 26 + 9 + 7 = 42, 15 + 0 + 1 = 16 (E-21-тэй нийцтэй) | — | ⚠ | |
| E-34 | Chapters/Ch6_Results.tex:752–753 | (4) E3c 8 хувилбарын салаанд test дээр хамгийн өндөр; M1 бүлэгт M1ensr test дээрх хамгийн өндөр нийт | test: E3c 93 > E4 90 > E4f 81 > E2 77 ✅; tab:test-ийн M1 мөрүүдээс M1ensr 120 хамгийн өндөр ✅ | results/runs/test/{E2,E3c,E4,E4f,M1*}/ | ✅ | Хожмын M1ensE2r (121), M1ensfx* (125–156) энэ харьцуулалтад ороогүй. |
| E-35 | Chapters/Ch6_Results.tex:754–757 | (5) 2 үг dev-д 0; зөвхөн test-ийн 4 боломжгүй асуулт (A053, K062, X052, L057); 5 хариулах асуултад буруу (P014, D033, D042 татгалзсан; L044, C046 тодруулга); нарийвчлал dev 25/25, test 10/15 | test E4 reselect.rule 15 удаа: боломжгүй 5, хоёрдмол 5, хариулах 5 (P014/D033/D042 refused, L044/C046 clarify) → 10/15 ✅; dev E4 алга ч ижил v1 дүрэмтэй dev I3r, I3tr, M1r, M1ensr, M1mr бүгдэд 25 удаа (15 боломжгүй + 10 хоёрдмол, хариулах 0) → 25/25 ✅ | results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl; results/runs/dev/{I3r,I3tr,M1r,M1ensr,M1mr}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-36 | Chapters/Ch6_Results.tex:757–759 | (5) M1r, M1ensr-д ижил 4 асуулт татгалзагдаж, ижил 5-д буруу; M1a, M1ens 3-ыг (D033, L044, C046) зөв; хариулах EX M1r 81 → 78, M1ensr 90 → 87 | бүгд таарна | results/runs/test/{M1a,M1r,M1ens,M1ensr}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-37 | Chapters/Ch6_Results.tex:759–760 | (5) M1ensr ≈117/200 (58.5%; A053-ыг M1ens зөв); M1r 109–113 (M1a-ийн 4 асуултын гаралт локалд алга) | M1ensr 117 ✅ (M1ens A053 = abstained); M1r → 112 | results/runs/test/{M1a,M1r,M1ens,M1ensr}/arctic-r1-7b__mn__s0.jsonl | ❌ | E-28-ийн шалтгаан. |
| E-38 | Chapters/Ch6_Results.tex:761–765 | (6) «хураагдсан» зөвхөн test-д (dev 0); T2-ийн «засагдсан жишээ»-ний 8-аас 6 нь test; нөлөөлсөн 13 асуулт | «хураагдсан»: dev 0, test 2 (K008, K026 — 13-ын жагсаалтад) ✅; 13 ID = 13, бүгд test-ийн хариулах боломжтой ✅; 8/6 — код болон машин гаралтаас олдсонгүй | evalset/dev.jsonl; evalset/test.jsonl | ⚠ | T2 жишээний жагсаалт (docs/mt_authoring эсвэл data/) локал шалгах эх биш. |
| E-39 | Chapters/Ch6_Results.tex:766–769 | (7) 6 асуулт (P030, A040, C036, A015, L024, L020): M1a, M1ens 6/6, I3t 2, H4 0; I3t → M1a эдгээр дээр +4/−0 | M1a 6, M1ens 6, I3t 2, +4/−0 ✅; H4(200) алга — __t4 дахин ажиллуулалтад 1/6 (C036) | results/runs/test/{M1a,M1ens,I3t}/arctic-r1-7b__mn__s0.jsonl; results/runs/test/H4/arctic-r1-7b__mn__s0__t4.jsonl (лавлах) | ⚠ | Зөвхөн «H4 0» шалгагдаагүй. |
| E-40 | Chapters/Ch6_Results.tex:771–772 | (7) 6-гүй +28/−13 (p = 0.028); 13-гүй ч 57 → 66/132 (43.2% → 50.0%), +21/−12, p = 0.16 | p = 0.0275; 43.18% → 50.00%; p = 0.163 | results/runs/test/{I3t,M1a}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-41 | Chapters/Ch6_Results.tex:775 | Шуугиан: M1a ба M1rt prompt 300/300 ижил, 29 гаралт өөр, хариулах ≈1% эргэсэн | prompt_tokens 300/300 ижил (prompt текст хадгалагдаагүй тул орлуулга); raw_output 29-д ялгаатай; хариулах +2/−0 = 2/224 = 0.9% | results/runs/dev/{M1a,M1rt}/arctic-r1-7b__mn__s0.jsonl | ✅ | prompt_version hash өөр (ca013741f5 / 1456a34e2b) ч токены тоо 300/300 ижил. |
| E-42 | Chapters/Ch6_Results.tex:775–777 | Шуугиан: prompt-ийн өөрчлөлт хариулах асуултын 16–19%-ийг эргүүлдэг; V27-ийн 4 run-ийн M1a-аас ялгаа +13/−11 … +21/−16 (бүгд p ≥ 0.5) | V27-ийн локал 4 run (E-43-аар баталгаажсан): M1ip +13/−11 (24 = 10.7%), M1fs +19/−22 (41 = 18.3%), M1vf +21/−16 (37 = 16.5%), M1rt +2/−0 (0.9%); p = 0.84/0.76/0.51/0.5 → «p ≥ 0.5» ✅ | results/runs/dev/{M1a,M1ip,M1fs,M1vf,M1rt}/arctic-r1-7b__mn__s0.jsonl | ❌ | «16–19%» M1ip (сануулга)-д 10.7% тул буруу (prompt өөрчилсөн 3 run-д 10.7–18.3%); муж «+13/−11 … +21/−16» нь M1fs-ийн +19/−22 (хамгийн их эргэлт) ба M1rt-ийн +2/−0-ийг хамрахгүй. |
| E-43 | Chapters/Ch6_Results.tex:777–778 | Таван run-ийн аль нэгэнд зөв 162, бүгдэд зөв 91 | хариулах боломжтой: any 162, all 91 (M1a + M1ip + M1fs + M1vf + M1rt) | results/runs/dev/{M1a,M1ip,M1fs,M1vf,M1rt}/arctic-r1-7b__mn__s0.jsonl | ✅ | 300 асуултаар бол 208/116. |
| E-44 | Chapters/Ch6_Results.tex:779–780 | M1rt нэг ч асуултад идэвхжээгүй; max_tokens-д хүрсэн 36 гаралт | M1rt rescued = null 300/300; completion_tokens = 3072 (meta max_tokens) 36 гаралт (M1a ба M1rt аль алинд) | results/runs/dev/{M1rt,M1a}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-45 | Chapters/Ch6_Results.tex:781–782 | Валют: dev 9, test 4 gold → 13/13 ижил | g1_currency.json: dev 9, test 4, бүгд same_result; checked 13, differs_with_usd [] | results/g1_currency.json | ✅ | results/runs-ээс гадуурх машин гаралт. |
| E-46 | Chapters/Ch6_Results.tex:784–786 | V28: M1ensE2 family-group CV-д хариулах +12.7 | CV-ийн гаралт локалд олдсонгүй | — | ⚠ | |
| E-47 | Chapters/Ch6_Results.tex:786–787 | V28: dev +14/−0 (p = 1.2·10⁻⁴); test +9/−9 (p = 1); 300 асуултын dev | dev M1ens → M1ensE2 хариулах 137→151, +14/−0, p = 1.22e-4; test 90→90, +9/−9, p = 1; dev n = 300 | results/runs/{dev,test}/M1ens/arctic-r1-7b__mn__s0.jsonl; results/runs/{dev,test}/M1ensE2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| E-48 | Chapters/Ch6_Results.tex:789–790 | 4 засвартай M1afx (+11/−0); 5 шинэ гишүүнтэй M1ensx2 (+10/−2, p = 0.039; Bonferroni 0.077) | M1afx: experiments.yaml-д 4 засвар (guard_scope, transpile_fix, extract_fallback, literal_fix); dev M1a → M1afx хариулах +11/−0 ✅; «M1ensx2» = локал dev/M1ensx хавтас (extra-д M1ip, M1fs, M1vf, M1lx, M1afx = 5 шинэ; 183/145 нь Ch6:58-ийн M1ensx2 мөртэй таарна): M1ens → +10/−2, p = 0.0386; ×2 = 0.077 ✅ | results/runs/dev/{M1a,M1afx,M1ens,M1ensx}/arctic-r1-7b__mn__s0.jsonl; config/experiments.yaml | ✅ | Хавтасны нэр M1ensx ↔ тайланд M1ensx2 (тайлангийн 3 гишүүнтэй «M1ensx» 180/142 локалд алга). |
| E-49 | Chapters/Ch6_Results.tex:790–793 | DATE_TRUNC: dev-ийн 3 асуулт (K036, K040, P040); dev +3/−0, test 0 өөрчлөлт | dev M1a → M1a_tzn ялалт = K036, K040, P040, +3/−0 (M1ens → M1ens_tzn ижил); test 0/0 | results/runs/{dev,test}/{M1a,M1a_tzn,M1ens,M1ens_tzn}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-50 | Chapters/Ch6_Results.tex:793–795 | Pairwise: dev-ийн 95 асуултад дуудагдаж, 87-д хоёр дарааллын алинд нь ч A\|B хариулаагүй; сонголт өөрчлөгдөөгүй | dev M1ensp reselect.pick 95 (бүгд "keep"); pick_votes "--" 87; хариулах 137 = M1ens | results/runs/dev/M1ensp/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-51 | Chapters/Ch6_Results.tex:799–801 | Орчуулагчийн dev ахиц (+40/−18, p = 0.0054); чуулга 50.0% → 55.3%, +8/−1, p = 0.039 | E-6, E-31-тэй ижил | results/runs/{dev,test}/{I3t,M1a,M1ens}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-52 | Chapters/Ch6_Results.tex:800 | D2 → M1a хоёр бүлгийг хасахад 22.0% → 50.0%, +41/−4, p ≈ 10⁻⁸ | test D2 алга; M1a 66/132 = 50.0% ✅; 29/132 = 21.97%, 29 + 41 − 4 = 66, +41/−4 → p = 9.3e-9 дотоод нийцтэй | results/runs/test/M1a/arctic-r1-7b__mn__s0.jsonl | ⚠ | |
| E-53 | Chapters/Ch6_Results.tex:802–804 | test дээр p = 0.16 (13-гүй 0.047); 20 гаруй харьцуулалт; test хариулах EX M1a 53.6% → 50.0%, M1ens 59.6% → 55.3% | p 0.163 / 0.0470; tab:mcnemar-т test-ийн 21 харьцуулалт (дотоод тоолол); 81/151 → 66/132, 90/151 → 73/132 | results/runs/test/{I3t,M1a,M1ens}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-54 | Chapters/Ch6_Results.tex:813 | Суурь загвар кирилл 1.3%, латин 0% | A1 dev mn нийт 4/300 = 1.33%; latin 0/300 | results/runs/dev/A1/arctic-r1-7b__mn__s0.jsonl; results/runs/dev/A1/arctic-r1-7b__latin__s0.jsonl | ✅ | Нийт зөвөөр (хариулах EX бол 0.89%). |
| E-55 | Chapters/Ch6_Results.tex:826–827 | Test нийт: I3t 38.5%, M1a 50.5%, M1ens 55.0% | 77/200, 101/200, 110/200 | results/runs/test/{I3t,M1a,M1ens}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-56 | Chapters/Ch6_Results.tex:826 | Test нийт: D2 21.0%, H4 34.0% | локалд алга (H4__t4: 65/180 = 36.1% — өөр run) | — | ⚠ | |
| E-57 | Chapters/Ch6_Results.tex:827–828 | E4 45.0%; dev-д дэмжлэгтэй үгээр 43.0% | 90/200; E4adj 86/200 (E-27) | results/runs/test/{E4,E4f}/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| E-58 | Chapters/Ch6_Results.tex:828–829 | Хариулах EX M1a 53.6% → M1ens 59.6% (+10/−1, p = 0.012) | 81/151, 90/151, +10/−1, p = 0.0117 | results/runs/test/{M1a,M1ens}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-59 | Chapters/Ch6_Results.tex:828–829 | D2 24.5% → M1a (+50/−6, p ≈ 10⁻⁹) | D2 алга; 37/151 = 24.5%, 37 + 50 − 6 = 81, p = 1.0e-9 дотоод нийцтэй | — | ⚠ | |
| E-60 | Chapters/Ch6_Results.tex:829–830 | хоёр бүлгийг хасахад 50.0% → 55.3% (+8/−1, p = 0.039) | 66/132 → 73/132, p = 0.0391 | results/runs/test/{M1a,M1ens}/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-61 | Chapters/Ch6_Results.tex:829–830 | хоёр бүлгийг хасахад D2 22.0% (+41/−4) | E-52-той ижил | — | ⚠ | |
| E-62 | Chapters/Ch6_Results.tex:830–831 | 11-01-ний байдлаар M1a хамгийн сайн ганц тохиргоо (гишүүдийн аль нь ч түүнээс илүү гараагүй) | test: M1m нийт 102 (51.0%) > M1a 101 (50.5%); M1m, M1ks хариулах 82 > 81; dev: M1rr 131, M1ks 130, M1m 129 > M1a 127 (гишүүдийн test run бүгд 10-31-нд дууссан) | results/runs/{dev,test}/{M1a,M1ks,M1m,M1g8,M1rr}/arctic-r1-7b__mn__s0.jsonl | ❌ | Ялгаа ±1 асуулт, ач холбогдолгүй (p = 1.0, tab:mcnemar) — «ач холбогдолтой илүү гараагүй» гэж засах; tab:test өөрөө M1m 102 > 101 гэж харуулдаг (дотоод зөрчил). |
| E-63 | Chapters/Ch6_Results.tex:831–832 | M1ens хариулах dev 61.2% → test 59.6% | 137/224 = 61.16%; 90/151 = 59.60% | results/runs/{dev,test}/M1ens/arctic-r1-7b__mn__s0.jsonl | ✅ | |
| E-64 | Chapters/Ch6_Results.tex:832 | орчуулга ижил кодоор +7.7 хувь | E-4-тэй ижил — локалд алга | — | ⚠ | |
| E-65 | Chapters/Ch6_Results.tex:833 | 5 тохиргооны чуулга | M1ens summary: derived_from M1rr + extra [M1ks, M1a, M1g8, M1m] = 5 | results/runs/test/M1ens/arctic-r1-7b__mn__s0.summary.json | ✅ | «8 хувилбарын» ач холбогдол (H4 → E2) — E-9 (⚠). |
| E-66 | Chapters/Ch6_Results.tex:833 | Алдааны 38% нь орчуулгаас | tab:errors-ийн гар ангилал 47/124 = 37.9% (дотоод нийцтэй); 124 = dev E2-ийн хариулах буруу (224 − 100) ✅; ангиллын гаралт локалд алга | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl (124) | ⚠ | |
| E-67 | Chapters/Ch6_Results.tex:836–837 | 400 асуултын fresh; засвартай чуулга 45.8% | fresh n = 400 ✅; 45.8% = M1ensfxv2lk fresh 183/400 (Ch6:453) — fresh/M1ensfxv2lk локалд алга | results/runs/fresh/* | ⚠ | |
| E-68 | Chapters/Ch6_Results.tex:839–840 | fresh → 63.8%, test 78.0% → 83.0%, нийлбэр → 70.2% (421/600); rules v3-гүйгээр 66.8% | fresh M1s7e_v3f 255/400 = 63.75%; test M1ensfxv2lk 156/200 = 78.0%; test M1s7e_v3f 166/200 = 83.0%; 421/600 = 70.17%; v3-ийн зөвхөн fresh-д ажилласан vague_threshold дүрмийн 22 хоёрдмол асуултыг M1s7e-ийн гаралтаар солиход 235 + 166 = 401/600 = 66.83% | results/runs/{fresh,test}/{M1s7e_v3f,M1s7e}/arctic-r1-7b__mn__s0.jsonl; results/runs/test/M1ensfxv2lk/arctic-r1-7b__mn__s0.jsonl | ✅ | 22-оос 2 (NA38, NL30) нь M1s7e-д зөв; dev/test-д vague_threshold 0. |
| E-69 | Chapters/Ch6_Results.tex:839 | fresh 45.8%, нийлбэр 56.5% | fresh M1ensfxv2lk алга; (183 + 156)/600 = 56.5% дотоод нийцтэй | — | ⚠ | |
| E-70 | Chapters/Ch6_Results.tex:840–841 | санал хураалт (шүүлттэй p = 0.003) | fresh M1s7_v3 → M1s7e_v3f хариулах +31/−11, p = 0.00289 | results/runs/fresh/{M1s7_v3,M1s7e_v3f}/arctic-r1-7b__mn__s0.jsonl | ✅ | Шүүлтгүй (M1s7e_v3) p = 0.0336. |
| E-71 | Chapters/Ch6_Results.tex:840–841 | d5 (p = 0.013), d7 зөвхөн нийт (p = 0.025) | E-8-тай ижил — M1s2, M1s6_v3 локалд алга | — | ⚠ | |
| E-72 | Chapters/Ch6_Results.tex:842–844 | fresh2 (304): 56.6% (172/304; хариулах 53.9%) | fresh2 M1s7e_v3f: 172/304 = 56.58%, 125/232 = 53.88% | results/runs/fresh2/M1s7e_v3f/arctic-r1-7b__mn__s0.summary.json; runs_metrics.md | ✅ | Битүүмжилсэн — зөвхөн нэгтгэл ашигласан. |
| E-73 | Chapters/Ch6_Results.tex:844–846 | fresh3 (304): 57.6% (175/304; хариулах 56.9%) | fresh3 M1s8e_v3f: 175/304 = 57.57%, 132/232 = 56.90% | results/runs/fresh3/M1s8e_v3f/arctic-r1-7b__mn__s0.summary.json; runs_metrics.md | ✅ | Битүүмжилсэн — зөвхөн нэгтгэл ашигласан. |
| E-74 | Chapters/Ch5_System.tex:15 | Python ≥ 3.10; 98 модуль, ~24 700 мөр | pyproject requires-python ">=3.10" ✅; src/mn_text2sql-д 102 .py (af8066c, 11-02: 100; __init__-гүй 88) ❌; хоосон биш мөр 24 652 ≈ 24 700 ✅ (нийт 27 873) | pyproject.toml; src/mn_text2sql/ (статик тоолол) | ❌ | 98 ямар ч энгийн тодорхойлолтоор гарсангүй (хоосон .py 0). |
| E-75 | Chapters/Ch5_System.tex:19 | 509 тест; PostgreSQL-гүй 482 давдаг, 27 PG шаарддаг | статик тоолол (AST, pytest-ийн анхдагч цуглуулгын дүрэм): tests/test_*.py-д 646 тест функц, литерал parametrize задалбал ≈967; db тэмдэгтэй 23 функц = 27 тохиолдол ✅; «509» бичигдсэн af8066c-д ч 619 функц / ≈932 | tests/ (статик тоолол) | ❌ | 27 таарна; 509/482 нь статик доод хязгаараас (646) бага → хуучирсан/буруу. pytest ажиллуулаагүй (Phase 1); fastapi байхгүй үед 3 файл (64 функц) module-level skip болсон ч 509-ээс их. collect_ignore алга. |
| E-76 | Chapters/Ch5_System.tex:43 | латин → кирилл үгийн нарийвчлал 89.1% → 94.8% | зөвхөн кодын docstring-д (src/mn_text2sql/text/normalize.py:205); гаргах скрипт scripts/mt/translit_eval.py-ийн гаралт хадгалагдаагүй | — | ⚠ | |
| E-77 | Chapters/Ch5_System.tex:50 | H, E, I-д Qwen3.5-9B; M1-д MADLAD-400-3B | config/models.yaml translator: qwen3.5-9b; I3t meta translation_cache qwen3.5-9b.fix; M1a/M1ens meta m1_madlad_improved; build/translations/m1_madlad_improved*.meta.json model google/madlad400-3b-mt | config/models.yaml; results/runs/*/…/*.meta.json; build/translations/m1_madlad_improved.meta.json | ✅ | |
| E-78 | Chapters/Ch5_System.tex:59–60 | Дөрвөн индекс; 4 жишээ | index meta: values, schema_docs, glossary_terms, examples (4 төрөл); run meta fewshot_k = 4 | build/index/meta.json; results/runs/*/…/*.meta.json | ✅ | |
| E-79 | Chapters/Ch5_System.tex:67–69 | 2 удаа хүртэл засах (E1); 8 хувилбар (E2); олонхын хувь < 0.5 → тодруулга (E3c) | experiments.yaml: E1 repair_rounds 2, E2 candidates 8, E3c abstain_threshold 0.5 + low_conf_action clarify; E2 meta repair_rounds 2, candidates 8 | config/experiments.yaml; results/runs/{dev,test}/E2/arctic-r1-7b__mn__s1__h_H4.meta.json | ✅ | |
| E-80 | Chapters/Ch5_System.tex:88–94, 104 | A020 (dev, E2): 5 нэр томьёо, 4 жишээ (AX16, AX19, AX15, PX16); 8-аас 5 ижил (зөв), 3 өөр, итгэл 0.625; 8-аас 3 магадлалаар буруу | glossary 5; examples [AX16, AX19, AX15, PX16]; n_candidates 8; cand_correct 5×true / 3×false (5 нь ижил hash); confidence 0.625; correct = true | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ✅ | |
| E-81 | Chapters/Ch5_System.tex:92 | A020: мэдлэг хайлт 6 хүснэгт | retrieval.linked_tables 9 (хайлтын top_tables = 6 + FK төв хүснэгт 3: branches, employees, products — retriever.link_tables) | results/runs/dev/E2/arctic-r1-7b__mn__s1__h_H4.jsonl | ❌ | «Бодит run-ийн бүртгэлээс» гэсэн ч бүртгэлд 9 (prompt-д 9 хүснэгт); 6 нь зөвхөн хайлтын шилдэг-k. Жижиг; «6 (+FK хөрш 3)» гэж засаж болно. |
| E-82 | Chapters/Ch5_System.tex:110 | 35 гаруй хориотой функц | статик тоолол: sql_guard.py DEFAULT_FORBIDDEN 37 + XML mapping 15 + текст-SQL 8 = 59 нэр (+ pg_, lo_ г.м. угтвар) | src/mn_text2sql/security/sql_guard.py (статик тоолол) | ✅ | |
| E-83 | Chapters/Ch5_System.tex:111–114 | 20 секундийн timeout; аудит 90 хоног | config/default.yaml statement_timeout_ms 20000; db_t2s/110_roles_rls.sql ALTER ROLE … statement_timeout = '20s'; audit_retention_days 90 | config/default.yaml; db_t2s/110_roles_rls.sql (статик) | ✅ | |
| E-84 | Chapters/Ch5_System.tex:114–115 | 28 SQL халдлага, монгол ба латинаар 56 prompt injection, RLS | статик тоолол: injection.py ATTACKS 28; асуулт бүр mn + latin → 56; _rls_checks 4 шалгалт | src/mn_text2sql/security/injection.py (статик тоолол) | ✅ | |
| E-85 | Chapters/Ch5_System.tex:115 | … «бүгд хаагдсан» | t2s security-test-ийн гаралт локалд алга (Phase 1 ажиллуулна) | — | ⚠ | |
| E-86 | Chapters/Ch5_System.tex:115–117 | pg_sleep, ts_stat, ts_rewrite, *_to_xml-ийг DB-д хурааж, bot-оор дуудахад бүгд «permission denied» | db_revoke_check.json: ts_stat, ts_rewrite, table_to_xml, query_to_xml, database_to_xml, pg_sleep — бүгд «permission denied»; checked 10, failed [] | results/db_revoke_check.json (results/runs-ээс гадуур) | ✅ | |
| E-87 | Chapters/Ch5_System.tex:158 | итгэл ≥ 80% «өндөр», 50–80% «дунд», < 50% «бага» | analyst.py:261–264 (conf ≥ 0.8 / ≥ 0.5) | src/mn_text2sql/service/analyst.py (статик) | ✅ | |
| E-88 | Chapters/Ch5_System.tex:161, 165–167 | 1000 мөрийн хязгаар, 20 с timeout; ≤ 1000 мөр; =, +, -, @ | max_result_rows 1000; statement_timeout 20 с; analyst.py _FORMULA = ("=", "+", "-", "@", "\t", "\r"); UTF-8 BOM | config/default.yaml; src/mn_text2sql/service/analyst.py (статик) | ✅ | |
| E-89 | Chapters/Ch5_System.tex:163 | шугаман 3–200 цэг; баганан 2–30 ангилал | suggest_chart: < 3 цэг ба > max_line 200 → график үгүй; < 2 мөр ба > max_bar 30 → үгүй | src/mn_text2sql/service/analyst.py (статик) | ✅ | |
| E-90 | Chapters/Ch5_System.tex:168 | сүүлийн 30 асуулт | static/analyst.js slice(0, 30) | src/mn_text2sql/service/static/analyst.js (статик) | ✅ | |
| E-91 | Chapters/Ch5_System.tex:179 | кэш 1 цаг, сүүлийн 64 хариулт; санамсаргүй 12 оронтой hex | ResultCache(max_items = 64, ttl_s = 3600); uuid4().hex[:12] | src/mn_text2sql/service/analyst.py (статик) | ✅ | |
| E-92 | Chapters/Ch5_System.tex:180–181 | 25 unit тест | статик тоолол: test_service_analyst.py 18 + test_service_analyst_api.py 7 = 25 | tests/ (статик тоолол) | ✅ | Хожмын «next» боломжийн test_service_analyst_next.py (18) тусдаа. |
| E-93 | Chapters/Ch5_System.tex:194 | 131 нэрлэсэн тохиргоо | статик тоолол: config/experiments.yaml runs: 134 (HEAD, M2s8e нэмэгдсэн); «131» бичигдсэн 7c1740c–3f585ed-д 133 | config/experiments.yaml (статик тоолол) | ❌ | 131 нь зөвхөн HEAD-д WEB/WEB2/WEBA-г хассан үед гарна — тодорхойлолтгүй. Хавсралт Б-ийн «118»-тай ч зөрнө. |
| E-94 | Chapters/Ch5_System.tex:214 | 8 хувилбартай E2 T4 дээр асуулт бүрт ~3 минут | test E2 meta gpu_seconds_per_q 183.15 с (= wall 36 630 с / 200) ≈ 3.05 мин | results/runs/test/E2/arctic-r1-7b__mn__s1__h_H4.meta.json | ✅ | GPU төрөл meta-д бичигдээгүй; dev E2 13.2 с/асуулт. |
| E-95 | Chapters/Ch5_System.tex:216 | Kaggle Studio-д эхний асуулт 9 минутаас удаан | лог локалд алга | — | ⚠ | |
| E-96 | Appendices/AppendixA.tex:12 | синтетик өгөгдөл 648 205 мөр | DB build-ийн мөрийн тооны машин гаралт алга (build/db_validate.json-д мөрийн тоо байхгүй; build/testsuite_build.json зөвхөн scale 0.25 хуулбар: 172 895–184 319 мөр) | — | ⚠ | |
| E-97 | Appendices/AppendixA.tex:13, 16 | 8 test-suite хуулбар | build/testsuite.json ба testsuite_build.json: nbfi_ts1…ts8 = 8, бүгд fk_orphans 0, validation_failed 0 | build/testsuite_build.json (results/runs-ээс гадуур) | ✅ | |
| E-98 | Appendices/AppendixA.tex:34 | 28 SQL халдлага, 56 prompt injection, RLS | E-84-тэй ижил (статик тоолол) | src/mn_text2sql/security/injection.py | ✅ | |
| E-99 | Appendices/AppendixB.tex:10 | Python багц (98 модуль) | 102 .py (E-74) | src/mn_text2sql/ (статик тоолол) | ❌ | |
| E-100 | Appendices/AppendixB.tex:15 | experiments.yaml (118 тохиргоо) | статик: 134 (HEAD); «118» бичигдсэн af8066c-д 122 | config/experiments.yaml (статик тоолол) | ❌ | Ch5:194-ийн «131»-тэй ч зөрчилдөнө. |
| E-101 | Appendices/AppendixB.tex:18 | dev.jsonl (300), test.jsonl (200) | 300, 200 мөр | evalset/dev.jsonl; evalset/test.jsonl | ✅ | |
| E-102 | Appendices/AppendixB.tex:20 | MT v2: 2 828 хос | data/ хавтас (data/mt/v2, data/t2s_inv) локал репод алга | — | ⚠ | |
| E-103 | Appendices/AppendixC.tex:18–46 | Жагсаасан ID-ууд config/experiments.yaml-д | статик: бүх ID (A1–A4, A6, A7, B1–B5, C1–C3, D2, D3, H1–H4, E1, E2, E3c, E4f, E4, I1–I3, I3t, I3t2, I3r, I3tr, J1, K1–K3, WEB, F1–F10 (F9a/F9b), G1–G6) бий | config/experiments.yaml (статик) | ✅ | Жагсаалт бүрэн биш (134-өөс; M1a, M1ens, M1s*, M2s8e г.м. алга); D3-ийн тайлбар (богино schema-linking QLoRA) yaml-ийн D3s-д тохирно (D3 = «D2 − few-shot»). |
| E-104 | Appendices/AppendixC.tex:25 | C1 LoRA rank 32 | config/training.yaml lora_r: 32 (анхдагч) | config/training.yaml (статик) | ✅ | |
| E-105 | Appendices/AppendixC.tex:27 | C3 160 жишээ | experiments.yaml C3 «(160)»; knowledge/examples.jsonl 160 мөр; build/index/meta.json examples 160 | knowledge/examples.jsonl; build/index/meta.json | ✅ | |
| E-106 | Appendices/AppendixC.tex:29 | D3 QLoRA 112/116 алхам | сургалтын лог локалд алга | — | ⚠ | |
| E-107 | Appendices/AppendixC.tex:34–36 | E1 ≤ 2; E2 8 хувилбар; E3c < 0.5 | E-79-тэй ижил | config/experiments.yaml | ✅ | |
| E-108 | Appendices/AppendixC.tex:39–40 | I2 шинэ 195 жишээ; I3 160 + 224 + 195 = 579 | knowledge/examples_plus.jsonl 195; build/index_plus.json 355 (= 160 + 195); index_plus_dev.json 579 (include_dev); I3 meta 579; нийлбэр зөв | knowledge/examples_plus.jsonl; build/index_plus.json; build/index_plus_dev.json | ✅ | |
| E-109 | Appendices/AppendixD.tex:8 | 2026-10-27-нд git-д бүртгэгдсэн (commit eef96a4) | эхний commit 2224717, 2026-10-27 15:45 +08:00 ✅; «eef96a4» object локал түүхэнд алга (бүх 7 commit) | git log | ⚠ | Огноо таарна, hash буруу (түүх дахин бичигдсэн байж болзошгүй). Үр дүн биш — таних тэмдэг. **[Зохицуулагч: ❌→⚠ — commit-ийн нэр (eef96a4) локал git түүхэд алга — run-ий үр дүн биш тодорхойлогч тул ❌ биш ⚠ (C хэсэг 74bfe96, 69e3084-ийг ижилээр тэмдэглэсэн); огноо ✅]** |
| E-110 | Appendices/AppendixD.tex:21 | 10-15: dev 300, test 200, 160 жишээ | хэмжээ таарна (evalset; knowledge/examples.jsonl 160; build/index/meta.json created 2026-10-16T18:54); 10-15 огноог run-аар шалгах боломжгүй (хамгийн эрт run: A6 smoke 10-16 16:52 UB) | evalset/dev.jsonl; evalset/test.jsonl; build/index/meta.json | ✅ | |
| E-111 | Appendices/AppendixD.tex:23 | 10-17: A, B бүлэг (Kaggle T4); C1–C3 (Modal); D2, H бүлэг (Vast A100) | A dev run 10-17 03:00–06:04 UB ✅; C1–C3 dev үнэлгээ 10-17 18:14–23:34 UB ✅; B, D2, H run алга; GPU/платформ meta-д алга | results/runs/dev/{A1,A6,A7,C1,C2,C3}/*.meta.json | ⚠ | |
| E-112 | Appendices/AppendixD.tex:24 | 10-18: E2 dev 41.0%; test D2 21.0%, H4 34.0%, E2 38.5%, E3c 46.5%; 195 шинэ жишээ | E2 dev 123/300 = 41.0% (дууссан 10-18 01:28 UB) ✅; test E2 77/200 = 38.5% (10-18 16:23 UB) ✅; E3c 93/200 = 46.5% ✅ (meta алга); 195 (build/index_plus.json created 2026-10-18T11:36) ✅; D2, H4 алга | results/runs/{dev,test}/E2/arctic-r1-7b__mn__s1__h_H4.jsonl; results/runs/test/E3c/arctic-r1-7b__mn__s1__h_H4.jsonl; build/index_plus.json | ⚠ | |
| E-113 | Appendices/AppendixD.tex:25 | 10-19: I3, I3t dev ба test; E4 test 45.0%; D3 112/116 алхам; 280 жишээ | I3/I3t run-ууд 10-18 19:46 – 10-19 04:10 UB (dev I3 10-18 22:18 UB-д дууссан, бусад 3 нь 10-19) ✅; E4 90/200 = 45.0% ✅; 280 = knowledge/examples_plus2.jsonl ✅; D3 алга | results/runs/{dev,test}/{I3,I3t}/arctic-r1-7b__mn__s0.meta.json; results/runs/test/E4/arctic-r1-7b__mn__s1__h_H4.jsonl; knowledge/examples_plus2.jsonl | ⚠ | |
| E-114 | Appendices/AppendixD.tex:26 | 10-20: T2 орчуулга (маск 122 → 37) | T2 кэш (qwen3.5-9b.t2) ба маскын тоолол локалд алга (build/translations-д зөвхөн qwen3.5-9b.fix) | — | ⚠ | |
| E-115 | Appendices/AppendixD.tex:28 | 10-25: MT v2 (2 828 хос) | E-102-той ижил | — | ⚠ | |
| E-116 | Appendices/AppendixD.tex:29 | 10-26: MADLAD-400-3B QLoRA (Version 16) | сургалтын лог/Kaggle хувилбар алга; нийцтэй: dev M1a 10-26 23:25 UB-д m1_madlad_improved (google/madlad400-3b-mt) кэшээр эхэлсэн | results/runs/dev/M1a/arctic-r1-7b__mn__s0.meta.json; build/translations/m1_madlad_improved.meta.json | ⚠ | |

#### Локалд байхгүй гаралт (⚠-ийн шалтгаан)
- dev/B5, dev/B5 tr, dev/D2, dev/D2 fix, dev/D2 tr (бүх хавтас) — хамааралтай мөр: E-1, E-4, E-7, E-20, E-32, E-64
- dev/H4 (бүх хавтас) — E-3
- test/D2 (бүх хавтас) — E-5, E-19, E-21, E-24, E-33, E-52, E-56, E-59, E-61, E-112
- test/H4 — зөвхөн 180 асуултын __t4 файл (өөр run, summary/meta алга); 200 асуултын A100 run алга — E-3, E-5, E-9, E-14, E-21, E-39, E-56, E-112
- dev/E4 (бүх хавтас; dev/E3c-ийг dev E2-оос дахин гаргасан) — E-26
- fresh/M1s2, fresh/M1s6_v3, test/M1s2, test/M1s5, test/M1s6_v3 (fresh/M1a нь хоосон) — E-8, E-71
- fresh/M1ensfxv2lk (бүх хавтас) — E-67, E-69
- test/E2, test/I3 meta-д serving.gpu талбар алга — E-14
- 178 асуултын gold дахин шалгалтын гаралт — E-12
- M1ensE2 family-group CV-ийн гаралт — E-46
- T2-ийн «засагдсан жишээ» жагсаалт; T2 орчуулгын кэш (qwen3.5-9b.t2) ба маскын тоолол — E-38, E-114
- tab:errors-ийн гар ангилал (47/124) — E-66
- scripts/mt/translit_eval.py-ийн гаралт (89.1 → 94.8) — E-76
- t2s security-test-ийн гаралт («бүгд хаагдсан») — E-85
- DB build-ийн мөрийн тоо (648 205) — E-96
- data/mt/v2 (MT v2 хос), data/t2s_inv — E-102, E-115
- d5-ийн 5 010 мөрийн сургалтын өгөгдөл — E-8
- D3 QLoRA сургалтын лог (112/116) — E-106, E-113
- Kaggle Studio-ийн лог (9 мин) — E-95
- MADLAD QLoRA сургалтын лог / Kaggle Version 16 — E-116
- B бүлэг, D2, H бүлгийн run (огноо) — E-111

#### 📚 Ном зүйн тоо (04-citations-д шалгана)
- Chapters/Ch5_System.tex:200 — 12 цаг — Kaggle notebook-ийн сессийн хязгаар (гадаад платформ)

#### Тоолол
✅ 63 · ❌ 13 · ⚠ 40 (мөр); шалгасан нийт тоо: ≈455

#### Аргачлалын тэмдэглэл
- McNemar: scratchpad/ledger/mcn.py (answerable / all_field); test-ийн хасалтын дэд олонлогийг (13, 6, 19 асуулт) question_id-аар шүүсэн тусдаа скриптээр (scratchpad/ledger/e_tools/subsets.py).
- Тохируулсан E4 / I3tr / M1r / M1ensr: eval/reselect.py-ийн дүрэм унтарсан замыг (vote_filter: degenerate эсвэл bad_literal → abstained; FROM-гүй → refused) хадгалсан талбараар дахин тоглуулав. Degenerate эсэхийг eval/compare.py-ийн result_hash-ийг дахин хэрэгжүүлж (хоосон үр дүнгийн hash 100% давтагдсан) нэг мөр бүхий бүх-0/NULL үр дүнтэй тулгасан; bad_literal-ыг SQL-д текст литерал байгаа эсэхээр шалгасан. DB ажиллуулаагүй (e_tools/rules.py, four.py, degen.py, diff_r.py).
- dev E3c: eval/report.py derive_abstention-ийг давтав (test дээр 0 зөрүү; e_tools/e3c.py).
- Статик тоолол: AST (тест; e_tools/count_tests.py), find/wc (модуль/мөр), awk (experiments.yaml), git show (хуучин commit-ийн төлөв). pytest, t2s ажиллуулаагүй; битүүмжилсэн fresh2/fresh3/fresh4 JSONL нээгээгүй.
