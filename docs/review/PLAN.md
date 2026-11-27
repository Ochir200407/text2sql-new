# Урьдчилан хамгаалалтын засварын төлөвлөгөө (3–4-р үе шат)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Зорилго:** `docs/review/REPORT.md`-ийн P1 (18) ба сонгосон P2/P3 асуудлыг 2026-12-16-ны Дүгнэлтээс өмнө тайлан,
хавсралт, демод засаж, 12-23-ны урьдчилан хамгаалалтад бэлдэх.

**Архитектур:** Засвар бүр нь шалгалтын тайлангуудад (`docs/review/01…09-*.md`) аль хэдийн бичигдсэн diff-ийг одоогийн
`.tex`-тэй тулгаж НЭГ файлын бүсээр нэгтгэсэн жижиг diff болно. Diff бүрийг эзэмшигч баталсны дараа хэрэглэж, PDF-ийг
compile хийж, тооны шалгагчийг (`ledger_check.py`) ажиллуулж, тусдаа commit болгоно. Тайлангийн давхардсан diff-ийг
(жишээ нь хураангуйд 01, 02, 03, 04-ийн diff) нэг даалгаварт нэгтгэнэ.

**Технологи:** LaTeX (MUSTThesis.cls, pdflatex + biber, `report_diplom/build.sh`), Python 3.12 stdlib (шалгах хэрэгсэл),
pytest (кодын засвар), git (`review/predefense` branch).

**Spec:** `docs/review/REPORT.md` (+ `00-number-ledger.md` ба `01`–`09` тайлан — diff-ийн эх сурвалж), `claude_check.md`.

## Global Constraints

- Туршилт хөлдөөсөн: GPU, сургалт, `t2s eval/reselect/derive-abstain/judge` ажиллуулахгүй; тоог «сайжруулах» гэж тааруулахгүй.
- fresh2, fresh3, fresh4-ийн асуултын текстийг нээж уншихгүй, тайлан/зураг/слайдад оруулахгүй.
- Тоо, ишлэл, үр дүнг хэзээ ч зохиохгүй; шинэ тоо бүр ledger-ийн мөр эсвэл `results/runs`-аас дахин тооцоолсон эх сурвалжтай.
- `.tex`-ийг бүхэлд нь дахин бичихгүй. Өөрчлөлт бүр → diff санал → эзэмшигчийн зөвшөөрөл → жижиг commit.
- Ажил зөвхөн `review/predefense` branch-д; `main` руу шууд commit хийхгүй.
- Байршуулах (HF Hub, GitHub-ийн нийтийн тохиргоо г.м.) ба төлбөртэй үйлдлийн өмнө заавал асууна.
- Тайлан, тэмдэглэл монгол хэлээр `docs/review/`-д.
- DB-тэй команд бүрт `T2S_ADMIN_DSN=postgresql://postgres@localhost:55432/postgres` (5432 бол өөр төслийн DB).
- `commit-commands`, `pr-review-toolkit` plugin суугаагүй → энгийн `git commit` (attribution мөртэй) ба `/code-review`-ээр орлуулна.

## Review Focus

1. **Давхардсан diff:** өөр тайлангийн diff нэг мөрийг хоёр дахь удаагаа өөрчлөхөд текст давхардаж эвдэрнэ → diff бүрийг
   одоогийн файлтай тулгаж нэгтгэнэ; `ledger_check.py`-ийн `conflict` төлөв (хуучин ба шинэ мөр хоёулаа байх/хоёулаа алга) үүнийг барина (Task 1).
2. **Нэг тоо олон газар:** тоог нэг газар засаад Хураангуй/Ch6/Дүгнэлт/слайдад хуучнаар нь үлдээх (жишээ нь «131» 4 газар,
   «хамгийн сайн ганц тохиргоо M1a» 5 газар) → claim бүр бүх байршлаа жагсаана; Task 20 слайдыг ч шалгана.
3. **LaTeX эвдрэл:** шинэ хүснэгт, `sidewaysfigure`, кирилл бичвэр, урт мөр compile-ийг эвдэх → засвар бүрийн дараа
   `build.sh`, фатал алдаа 0, хуудасны тоо суурьтай харьцуулна (Task 0-ийн суурь).
4. **Хураангуй 1 хуудаснаас хэтрэх:** шинэ хураангуй compile хийсний дараа 1 хуудаст багтах ёстой → Task 5-д PDF-ийн хуудсыг шалгана.
5. **Битүүмжилсэн текст алдагдах:** шинэ зураг, хүснэгт, HF нөөцөд fresh2/3/4-ийн асуулт орох → Task 14 (зураг CX11 — few-shot
   сангийнх), Task 19 (хасах жагсаалт), Task 20 (слайд)-д тусгай шалгалт.

---

## Бүх `.tex` даалгаварт нийтлэг алхам (T-алхам)

Даалгавар бүр «Эх diff», «Claim», «Шалгуур»-аа жагсаана; алхмууд нь:

- [ ] **T1: Нэгтгэсэн diff бэлтгэх** — эх diff-үүдийг одоогийн файлтай тулгаж `docs/review/diffs/<TNN>.diff` (unified, `git apply --check` давна).
- [ ] **T2: Эзэмшигчид танилцуулах, зөвшөөрөл хүлээх** (Төмөр дүрэм 3). Татгалзвал засаж T1 руу.
- [ ] **T3: Хэрэглэх** — `git apply docs/review/diffs/<TNN>.diff`.
- [ ] **T4: Compile** — `cd report_diplom && bash build.sh` → «фатал алдаа 0», undefined reference 0; хуудасны тоо `docs/review/build-baseline.txt`-тай зөрвөл тайлбарлана.
- [ ] **T5: Тооны шалгалт** — `python -I -X utf8 docs/review/tools/ledger_check.py --task <TNN>` → тухайн даалгаврын claim бүгд `fixed`, бусад нь `conflict` биш, `runs snapshot: unchanged`.
- [ ] **T6: Commit** — `git add report_diplom/... docs/review/diffs/<TNN>.diff docs/review/tools/claims.json && git commit -m "report(<TNN>): <товч>"`.

---

### Task 0: Compile хийх орчин ба суурь

**Шийдвэр:** MiKTeX суулгах (эзэмшигчийн зөвшөөрөл; `winget install MiKTeX.MiKTeX`, дараа нь biber ба шаардлагатай багцыг автоматаар).
**Files:** Create `docs/review/build-baseline.txt`

- [ ] **Step 1:** Суулгасны дараа `pdflatex --version` ба `biber --version` ажиллана.
- [ ] **Step 2:** `cd report_diplom && bash build.sh` → `out/main.pdf` үүснэ, фатал алдаа 0.
- [ ] **Step 3:** Хуудасны тоо (`Text2SQL_diplom_tailan.pdf`-тэй ижил 84 байх ёстой), warning-ийн тоо, undefined reference-ийн тоог `build-baseline.txt`-д бичнэ. Зөрвөл засвар эхлэхээс өмнө эзэмшигчид мэдэгдэнэ.
- [ ] **Step 4:** Commit `docs(review): compile baseline`.

### Task 1: Дахин ажиллуулдаг тооны шалгагч

**Files:** Create `docs/review/tools/ledger_check.py`, `docs/review/tools/claims.json`, `docs/review/tools/runs_snapshot.json`

**Interfaces:**
- Produces: `claims.json` — жагсаалт `{"id": "L07a", "task": "T03", "file": "report_diplom/Chapters/Ch4_Model.tex", "old": "<засахаас өмнөх яг текст>", "new": "<батлагдсан шинэ текст эсвэл null>", "ledger": ["B-82"]}`.
- Produces: `python -I -X utf8 docs/review/tools/ledger_check.py [--task TNN] [--selftest]`; гаралтын мөр бүр `<id> <open|fixed|conflict|pending> <file>`, эцэст нь `runs snapshot: unchanged|CHANGED`; `--task`-тай үед тухайн даалгаврын claim бүгд `fixed` биш бол exit 1.
- Төлөв: `open` = old байгаа, new алга/null; `fixed` = old алга, new байгаа; `conflict` = хоёулаа байгаа эсвэл new тодорхой боловч хоёулаа алга; `pending` = new null ба old алга.

- [ ] **Step 1: `--selftest`-ийн тохиолдлуудыг бичих** — түр хавтсанд 1 `.tex` ба 4 claim үүсгэж `open`, `fixed`, `conflict`, `pending`-ийг тус бүр зөв ангилж байгааг assert хийнэ; snapshot-ыг нэг талбараар өөрчилсөн хуулбарт `CHANGED` гэж мэдэгдэнэ.
- [ ] **Step 2:** `python -I -X utf8 docs/review/tools/ledger_check.py --selftest` → функц байхгүй тул FAIL.
- [ ] **Step 3:** Хэрэгжүүлэх. Snapshot: `recompute.py results/runs <tmp>`-ийн гаралтаас мөр бүрийн `split, config, stem, n, ans_ok, unans_ok, amb_ok, overall_ok`-ийг одоогийн утгаар `runs_snapshot.json`-д хадгална (нэг удаа, `--write-snapshot`).
- [ ] **Step 4:** `--selftest` PASS.
- [ ] **Step 5:** `claims.json`-д ledger §3-ийн 19 асуудлын 32 мөрийн `old` текстийг (байршил бүрээр) `new: null`-тэй бөглөнө; ажиллуулахад 32-оос багагүй `open`, `conflict` 0.
- [ ] **Step 6:** Commit `docs(review): re-runnable number ledger check`.

### Task 2: Эзэмшигчийн шийдвэр (ажил эхлэхээс өмнө нэг удаа)

- [ ] **D1** DB схемийн жинхэнэ эх сурвалж ба лиценз (Task 8).
- [ ] **D2** «Анхны» мэдэгдлийн хэлбэр: 04 §7-ийн нарийсгасан хувилбар уу, өөр үг үү (Task 8).
- [ ] **D3** Хүний шалгалтыг 12-09 хүртэл хоёр үнэлэгч бөглөх эсэх (Task 16).
- [ ] **D4** Adapter-уудыг HF-ийн хувийн repo-д нөөцлөх эсэх, хэн ажиллуулах (Task 19).
- [ ] **D5** MiKTeX суулгах зөвшөөрөл (Task 0); **D6** Зураг 5.1-ийн хувилбар A эсвэл B (Task 14); **D7** M2s8e (MT M2) run-ийг тайланд дурдах эсэх; **D8** GitHub repo-г (private) комисст хуваалцах эсэх — `docs/WORKLOG.md`-д эмзэг хоёр бичлэг бий (REPORT P1 #18).
Хариултыг `docs/review/DECISIONS.md`-д огноотой бичнэ.

### Task 3: Тооны өндөр ач холбогдолтой 4 засвар (ledger §3 #1–4)

**Эх diff:** ledger-д diff алга → T1-д шинээр бичнэ. **Claim:** #1 (D-27, E-62, A-60, A-80, A-84), #2 (B-82), #3 (D-41), #4 (D-43).
**Шийдсэн утга:** #1 «статистикийн хувьд M1a-аас ялгаатай гишүүн алга (бүх p ≥ 0.14)» гэж бичих, «хамгийн сайн» гэдгийг «dev-ээр сонгосон» болгох; #2 C3 → `29 (9.7\%) & 24`; #3 E2 мөр → test E2 (T4) 183 с/асуулт, dev 300-д ≈15.3 цаг, «хэмжсэн: test/E2 meta» тэмдэглэл; #4 M1a → ≈27 с/асуулт, dev 300 ≈ 2.2 цаг.
**Шалгуур:** T-алхам; `--task T03` бүх claim `fixed`.

### Task 4: Тооны үлдсэн жижиг засвар (ledger §3 #8–#19, бусад даалгаварт ороогүй нь)

**Claim ба утга:** #7 нэр томьёо «45 (+52 нэмэлт)» → «45 (өргөтгөсөн хувилбарт 52, +7)» (B-26); #8 I3tr 90 → 88 (44.0%) (C-73, E-27); #9 M1r «109–113» → «112», «M1a гаралт локалд алга» хасах (E-28, E-37); #10 «шалгаагүй (нээлттэй)» → «PostgreSQL дээр шалгасан, 13/13 ижил» (E-13); #11 «16–19%» → «11–18%» (E-42); #12 «17–24%» → «17–21%» (C-171); #13 17 299 с → 14 329 с (D-113); #15 «98 модуль» → «≈100 модуль» (E-74, E-99); #16 «+1.4» → «+1.3» (B-85, B-109, A-39, A-47); #17 C1/C3 GPU «A100» → баганын утгыг «сургалт/үнэлгээ» гэж тодорхойлох (B-81); #18 0.023 → 0.022 (C-101); #19 «6 хүснэгт» → «6 хүснэгт (+3 FK төв)» (E-81).
**Шалгуур:** T-алхам; `--task T04`.

### Task 5: Нэг гол тоо, шошго, нэг хуудасны хураангуй

**Эх diff:** `02-narrative.md` §2.4 (Ch2, Ch3, Ch6, Conclusion) ба §3 (Abstract); үүнд нэгтгэх: `01` §2.1-ийн Abstract хэсэг, §2.7, §2.10; `03` §1.7 Abstract:45; `04` §7 Abstract:50–51; ledger #6 («28 хүснэгт» → «28 view бүхий text2sql давхарга», A-1).
**Шийдсэн утга:** гол тоо — fresh3 M1s8e_v3f хариулах EX 56.9% (132/232), нийт зөв 57.6%; fresh2 53.9% / 56.6%; шошго: «урьдчилан бүртгэсэн» (test 55.0%), «хөгжүүлэлтийн (өөдрөг)» (70.2%, test 83.0%), «битүүмжилсэн» (fresh2, fresh3). Хураангуйд ≤3 тохиргооны нэр, ≤6 тоо, p-гүй.
**Шалгуур:** T-алхам + PDF-д хураангуй 1 хуудас; `--task T05`. Дараалал: Task 6, 7, 8-аас ӨМНӨ (хураангуйг нэг удаа өөрчилнө).

### Task 6: 68%-ийн зорилтын тодорхойлолт

**Эх diff:** `01` §2.1 (Intro:60, Ch6:473; Abstract хэсэг нь Task 5-д орсон). **Утга:** «fresh+test (600) дээрх нийт зөв 68% (408/600), 2026-11-06-нд тавьсан; хөгжүүлэлтийн 70.2%-д хүрсэн, битүүмжилсэн fresh2/fresh3 (56.6/57.6%) ба гол хэмжүүрээр хүрээгүй».
**Шалгуур:** T-алхам.

### Task 7: Системийн тайлбарыг эцсийн тохиргоотой нийцүүлэх

**Эх diff:** `01` §2.9 (Ch2:32) + Зураг 2.1 (`Ch2_Method.tex` ≈l.20–45, «LoRA (D2)» → «LoRA (d7/d8)»), Ch2:50–58, ХавВ-д M1s2 тодорхойлолт.
**Баримт (run meta):** M1s7e_v3f/M1s8e_v3f — `schema_linking: true`, `top_tables: 6`, adapter d7/d8, 8 хувилбар, тодруулга rules v3-аар (`rule_clarify: true`), `clarify_threshold: null`.
**Шалгуур:** T-алхам.

### Task 8: Схемийн эх сурвалж ба «анхны» мэдэгдэл — D1, D2 шаардлагатай

**Эх diff:** `04` §7 (Ch3:15, ХавБ:22, Ch1:188–189), `01` §2.7-ийн Ch1/Intro/Ch3 хэсэг. **Шалгуур:** T-алхам; [40]-ийн 150 кейсийг дурдсан байх.

### Task 9: Хавсралт В, Г ба тохиргооны тоо

**Эх diff:** `01` §2.2 (Ch4:67–68 + Ch5:194, Concl:65, ХавБ:62 → «130 гаруй»), §2.3 (ХавВ-д 17 мөр, ХавА:45), §2.4 (ХавГ-д 13 огноотой мөр, eef96a4 → 2224717). **Claim:** ledger #5. **Шалгуур:** T-алхам; `--task T09`.

### Task 10: Статистикийн дүгнэлтийг зөөлрүүлэх

**Эх diff:** `03` §1.7 (Ch6:678 Holm-ын багана, Ch6:800–801, Ch6:830, Concl:30, Concl:66); `01` §2.11 (Concl:66 — давхцлыг нэг болгох).
**Утга:** бохирдолгүй дэд олонлог дээр «засваргүй p = 0.039, Holm-оор 0.078 — ач холбогдолгүй»; H3 «fresh-д хэсэгчлэн (in-sample) дэмжлэгтэй, ижил кодын гол шалгалт p = 1.0».
**Шалгуур:** T-алхам.

### Task 11: Тестийн тоо, Хавсралт А

**Эх diff:** `05` §1.4 (Ch5:19, ХавА:10–16, 45–46, 47), `07` §2.3 (ХавА:36 `T2S_ADMIN_DSN`). **Утга:** «1001 тест; PostgreSQL-гүй 965 давж, 36 алгасагдана (27 нь DB)». **Claim:** ledger #14. **Шалгуур:** T-алхам; `--task T11`.

### Task 12: «Хязгаарлалт» ба аюулгүй байдлын тайлбар

**Эх diff:** `06` §5.1 (Ch5:177–181), §5.2 (Ch5:218–220 догол мөр: mock prompt injection, `employees` view, pepper-ийн анхдагч утга), §5.3 (заавал биш); `09` F4 (LLM-ээр бичигдсэн өгөгдөл); `05` P1-4 (commit мөрдөлт — дүн бүрийн Kaggle кодын хувилбар t2s-code-d6 v7/v9/v16).
**Шалгуур:** T-алхам.

### Task 13: AI ашиглалтын тодорхойлолт ба 09-ийн бусад diff

**Эх diff:** `09` §5 (Ch6:818–819 — **эзэмшигч өөрийн хувь нэмрийн placeholder-ийг бөглөнө**, Ch6:697, 607, 703, 662). **Шалгуур:** T-алхам; placeholder үлдээгүй байх (`grep -n "{{" report_diplom -r` хоосон).

### Task 14: Зураг 5.1 — D6 шаардлагатай

**Эх diff:** `07` §2.3 (A: `sidewaysfigure`, `studio-1440x900@2x.png`, `width=0.88\textheight`; B: хоёр хэсэгтэй), `01` §2.8.
**Files:** Copy `docs/review/assets/studio-1440x900@2x.png` → `report_diplom/Figures/studio.png`.
**Шалгуур:** T-алхам + PDF дээр зургийн бичиг ≥5 pt (07-ийн тооцоогоор); caption-д CX11 нь few-shot сангийнх гэж бичсэн.

### Task 15: Демогийн кодын засвар

**Files:** Modify `src/mn_text2sql/service/static/builder.html:1010, 1222–1223, 1263`, `src/mn_text2sql/service/flow.py:646–647` (`inspect_prompt`), `:1062–1063` (`work` доторх алдааны мессеж), `tests/test_service_analyst.py:6–8`, `tests/test_service_analyst_next.py:7–10`, `pyproject.toml` (`service` extra-д `openpyxl>=3.1`), `.gitignore` (`*.egg-info/`); Test: `tests/test_flow.py`.
**Эх diff:** `07` §3.6 (a)–(e), `05` §1.4 (test skip).

- [ ] **Step 1: Failing тест** — `test_flow_ui_demo_allows_bm25_fallback`: `cli.main(["flow-ui", "--demo", …])`-ийг uvicorn-ийг mock хийж дуудахад `os.environ["T2S_ALLOW_BM25_FALLBACK"] == "1"` (`setdefault` — эзэмшигч тохируулсан утгыг дарахгүй); `test_inspect_prompt_labels_bm25_when_embedder_missing`: `embedding_model` meta-тай боловч `embedder is None` retriever-тэй stub pipe-д `inspect_prompt(...)["search"] == "BM25 (embedding ачаалагдаагүй)"`; `test_job_error_without_audit_points_to_terminal_log`: audit-гүй builder app-д runner алдаа өгөхөд job-ийн `error`-д «audit log» байхгүй, «терминал» байна.
- [ ] **Step 2:** `pytest tests/test_flow.py -k "embedder_missing or terminal_log" -q` → FAIL.
- [ ] **Step 3:** `src/mn_text2sql/cli.py`-ийн `flow-ui` салаанд `--demo` үед `os.environ.setdefault("T2S_ALLOW_BM25_FALLBACK", "1")` (REPORT P1 #15: embedding-гүй машинд демо унахгүй); (d), (e)-г хэрэгжүүлэх; (a)–(c) JS засвар; test skip; pyproject; .gitignore.
- [ ] **Step 4:** `pytest -m "not db" -q` → 0 failed (суурь: 965 passed).
- [ ] **Step 5:** Демо шалгалт — `T2S_ADMIN_DSN=… T2S_ALLOW_BM25_FALLBACK=1 python -m mn_text2sql flow-ui --demo --port 8090`, dev C002 асуухад статус «🟡 Демо хариу» ба анхааруулга харагдана (07-ийн Playwright скриптээр screenshot).
- [ ] **Step 6:** Commit `fix(demo): label demo answers, honest search label and error copy`.

### Task 16: Хүний шалгалтын үр дүн — D3 «тийм» бол

**Эх diff:** `08` §6 (Ch3:158 дараа, Ch3:91/155/177–178, Ch6:697, Ch6:782 дараа; заавал биш Ch6:820–821, Concl:116).
- [ ] **Step 1:** Хоёр үнэлэгчийн экспорт `docs/review/human/<rater>.json` (12-09 хүртэл).
- [ ] **Step 2:** `python -I -X utf8 docs/review/tools/agreement.py docs/review/human/A.json docs/review/human/B.json` → `{{…}}` placeholder-ийн утгууд.
- [ ] **Step 3:** Утгыг diff-д орлуулж T-алхмуудыг гүйцэтгэнэ. D3 «үгүй» бол энэ даалгавар хасагдана.

### Task 17: P2-ийн үлдэгдэл (хугацаа байвал, дарааллаар)

**Эх diff:** гол үр дүнгийн хүснэгт ба толь (`02` §2–3-ийн LaTeX хүснэгт, Ch6 эхэнд); товчилсон үгс (`01` §2.6); төлөвлөгөөний хүснэгт (`01` §2.5 — Plan-Review.tex гарын үсэгтэй бол өөрчлөхгүй, зөвхөн §6.6-д тайлбар); `01` §2.12; 83.0 → 56.6-ийн зөрүүний тайлбар (`09` §5 Ch6:607, `02` P1-7). Тус бүр тусдаа T-алхам.

### Task 18: Ном зүй (P3)

**Эх diff:** `04` §7-ийн `references.bib` (XiYan → TKDE, Somov → AAAI-25, Dialect2SQL → WACL-4, Reward-SQL/IndicDB хувилбар, QuickSight URL, sqlglot 30.17.0), Ch1:46–47, 54–56, 75–76, Ch2:170–172. **Шалгуур:** T-алхам + biber алдаагүй, ном зүй 59 хэвээр.

### Task 19: HF нөөцлөл — D4 «тийм» бол

**Эх:** `05-repro.md` §2 (2 хувийн repo, ≈1.8 GB, `hf` командууд, хасах жагсаалт). Эзэмшигч `hf auth login` хийсний дараа:
- [ ] **Step 1:** Kaggle-аас adapter-уудыг тусдаа хоосон хавтсанд татаж SHA256SUMS үүсгэх (d7/d8-ийн мэдэгдэж буй sha256-тай тулгах).
- [ ] **Step 2:** fresh2/3/4 ба битүүмжилсэн run JSONL-ийг хассан эсэхийг `find`-аар шалгах.
- [ ] **Step 3:** **Upload-ийн өмнө дахин асуух**, дараа нь `hf upload … --private`; `hf download` + `sha256sum -c`-ээр баталгаажуулах.

### Task 20: Слайд, демо давтлага (12-17 – 12-22)

- [ ] **Step 1:** `report_diplom/build_pptx_v4.py` → `build_pptx_v5.py` (гол тоо Task 5-ийн утгаар, Зураг 5.1-ийн шинэ хувилбар, хөгжүүлэлт/битүүмжилсэн ялгаа); `python report_diplom/build_pptx_v5.py` → `Text2SQL_hamgaalalt_v5.pptx`; слайдын тоо бүрийг ledger-тэй тулгах, fresh2/3 асуулт агуулаагүйг шалгах.
- [ ] **Step 2:** `07-demo.md` §4-ийн 5 минутын скриптийг 2 удаа давтаж хугацааг бичих; нөөц бичлэгийг эзэмшигч хийнэ.
- [ ] **Step 3:** `09-defense.md`-ийн 15 асуулт ба cheat sheet-ийг Task 3–13-ийн дараах шинэ утгаар шинэчлэх.

### Task 21: Эцсийн шалгалт (12-15 – 12-16)

- [ ] **Step 1:** `bash report_diplom/build.sh` → фатал 0; `ledger_check.py` → `conflict` 0, ledger §3-ийн бүх claim `fixed`.
- [ ] **Step 2:** `pytest -m "not db" -q` → 0 failed.
- [ ] **Step 3:** Ажлын модыг commit хийсний дараа `/claude-security`-ээр `src/mn_text2sql/security`, `service`-ийг дахин скан (өмнөх скан бүрэн биш байсан).
- [ ] **Step 4:** `/code-review`-ээр branch-ийг хянуулах; эзэмшигч зөвшөөрвөл `main` руу PR (attribution-тэй).

---

## Хуваарь

| Хугацаа | Даалгавар |
|---|---|
| 11-27 – 12-03 | Task 2 (шийдвэр), 0, 1, 3, 4, 5, 6, 7, 8, 19 |
| 12-04 – 12-10 | Task 9, 10, 11, 12, 13, 14, 15; хүний шалгалтын бөглөлт (D3) |
| 12-11 – 12-16 | Task 16, 17, 18, 21 → **12-16 Дүгнэлт** |
| 12-17 – 12-23 | Task 20 → **12-23 урьдчилан хамгаалалт** |
