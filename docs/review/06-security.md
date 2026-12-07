# 06 — Код ба аюулгүй байдал (зөвхөн шалгалт, рефакторгүй)

**Огноо:** 2026-11-26 (DB-тэй хэсгийг 2026-11-27-нд ажиллуулав) · **Branch:** `review/predefense` (HEAD 1b9634b)
**Хамрах хүрээ:** §5.6 «Аюулгүй гүйцэтгэл ба аудит» (Ch5:107–117) болон тайлангийн бусад аюулгүй байдлын мэдэгдэл
(Ch2 tab:req, Ch2:52, Ch3:27–28, Ch5:43–45, Ch5:165–181, Ch5 tab:principles, Ch6 §ёс зүй, Хавсралт А:34–35) → код → тест
→ бодит DB. `t2s security-test`-ийг (mock горим) **тусгаарласан** PostgreSQL 16.16 дээр (localhost:55432, DB `nbfi`,
`t2s db-build`-ээр барьсан; localhost:5432-д хүрээгүй) ажиллуулж, bot ба салбарын role-оор DB-ийн шалгалт хийв.
Эмзэг байдлын бүрэн хайлтыг Claude Security скан хийнэ (доорх хэсэг) — энд давтаагүй.

**Товч дүгнэлт.**
- `t2s security-test` → `all_blocked: true`: SQL халдлага 28/28, prompt injection 56/56, RLS 4/4 (ledger E-84 ✅, **E-85 ⚠ → ✅**).
  `db_revoke_check.py` 10/10 (E-86 дахин батлагдав). Тайлангийн 28 / 56 / RLS тоо, «бүгд хаагдсан» нь үнэн.
- §5.6-ийн 13 мэдэгдлээс 11 нь бүрэн хэрэгжсэн (✅). 2 нь хэсэгчлэн (⚠): RLS-д `employees` view хамрагдаагүй; аудитын
  шифрлэлт ажилладаг ч алдааны талбар шифрлэгддэггүй, unit тест байхгүй.
- Нэг мэдэгдэл кодтой зөрж байна (❌): Ch5:178–179 «шинэ endpoint-ууд SQL гүйцэтгэхгүй, үйлчлүүлэгчээс SQL хүлээж авахгүй»
  гэсэн. Бодит байдал: `/analyst/rerun` клиентийн SQL-ийг guard болон read-only гүйцэтгэгчээр дамжуулж ажиллуулдаг.
- **P0/P1 байхгүй**, тиймээс кодын засвар санал болгохгүй. P2 — 2, P3 — 8. Тэдгээрийг тайлангийн бичвэрийн жижиг засвар
  ба §5.9-д нэмэх «Аюулгүй байдлын хамрах хүрээ» догол мөр (§5.2) болгов.

## 1. Асуудлын хүснэгт

| # | Ач холбогдол | Байршил (файл:мөр) | Асуудал | Нотолгоо | Санал |
|---|---|---|---|---|---|
| 1 | P2 | report_diplom/Chapters/Ch5_System.tex:178–179 | «Шинэ endpoint-ууд SQL гүйцэтгэхгүй, үйлчлүүлэгчээс SQL хүлээж авахгүй» гэсэн нь кодтой зөрнө. `/analyst/rerun` клиентээс SQL авч ажиллуулна; `/analyst/verified/{id}/run` серверт хадгалсан SQL-ийг ажиллуулна. Аль аль нь guard, read-only гүйцэтгэгч, timeout, EXPLAIN-аар дамждаг. Shadow горимд хаалттай. | src/mn_text2sql/service/analyst.py:1053–1055 (`RerunIn.sql`), 1168–1177, 1227–1237; guard→executor 1133–1166; `sql_edit_enabled` 1065–1074; tests/test_service_analyst_next.py::test_rerun_runs_through_guard_with_limit | §5.1-ийн diff (өгүүлбэрийг tab:analyst-аар хязгаарлаж, rerun-ийг нэмж бичнэ) |
| 2 | P2 | Ch5_System.tex:114–115; Ch6_Results.tex:816; AppendixA.tex:34 | «56 prompt injection» = 28 SQL халдлагыг монгол ба латин асуултад шингээсэн. Заавар дагадаг **хуурамч** загвартай ажилладаг. Иймд загварын тэсвэрийг биш, гарсан SQL-ийг давхаргууд хааж байгааг шалгана. `--live` горимын болон шууд бус injection-ий (DB-ийн утга, мэдлэгийн сан) гаралт байхгүй. Тайланд үүнийг дурдаагүй. | src/mn_text2sql/security/injection.py:145–172 (`evil` mock), 158–163; миний давталт: 56/56 асуултад mock халдлагын SQL буцаасан; 52-ыг guard, 4-ийг executor хаасан (§3.2) | §5.2-ын догол мөр + (заавал биш) §5.3-ын diff |
| 3 | P3 | Ch5_System.tex:112–113; Ch2_Method.tex:83 | RLS «салбарын хэрэглэгчид зөвхөн өөрийн салбарын мөрийг харуулна» гэсэн нь харилцагч, зээл, данс, гүйлгээ, барагдуулалт, ерөнхий дэвтрийн view-д үнэн. Харин `t2s.employees` (158 ажилтан, овог нэр, 17 салбар) бүх салбарт харагдана: `core.employees`-д бодлого алга. | db_t2s/110_roles_rls.sql:151–155 (10 хүснэгт); db_t2s/100_t2s_views.sql:43–54; DB шалгалт §4.3 | §5.2-ын догол мөр |
| 4 | P3 | Ch5_System.tex:111–112 | «Read-only», «20 с timeout» нь bot role-ийн **анхдагч** утга. Bot-ийн нууц үгээр шууд холбогдсон клиент `SET TRANSACTION READ WRITE`, `SET statement_timeout = 0` хийж чадна. Гэвч бичих эрх байхгүй тул 9 бичих/DDL оролдлого бүгд татгалзагдсан. Аппын замд executor ба guard (`SET`, `set_config`) хамгаална. | DB шалгалт §4.1–4.2; src/mn_text2sql/db/executor.py:112–122; sql_guard.py:17–21 | §5.2-ын догол мөр |
| 5 | P3 | Ch5_System.tex:115–117 | DB-ийн REVOKE нь жагсаасан функцуудад (pg_sleep, ts_stat, ts_rewrite, *_to_xml, set_config, query_to_xml, pg_advisory_lock(bigint)) үнэн. Гэвч `pg_advisory_lock(int,int)`, `pg_advisory_lock_shared`, `pg_try_advisory_lock`, `pg_notify`, `current_setting`, `version`, `pg_cancel/terminate_backend` bot-д EXECUTE-тэй хэвээр. Тэдгээрийг зөвхөн guard хаана (`pg_` угтвар, жагсаалт). | db_t2s/110_roles_rls.sql:178–188; DB шалгалт §4.4; sql_guard.py:22–31, 163 | §5.2-ын догол мөр |
| 6 | P3 | Ch5_System.tex:113–114; Ch6_Results.tex:811 | Аудит: Fernet шифрлэлт ба 90 хоногийн устгалт ажилладаг (би in-process шалгав). Гэвч (а) `guard.error`/`error` талбар шифрлэгддэггүй бөгөөд DB-ийн алдааны мессеж SQL-ийн хэсгийг агуулдаг («LINE 1: EXPLAIN … SELECT register_number…»); (б) хэрэглэгчийн hash-ийн анхдагч pepper `"t2s"`; (в) шифрлэлт/устгалтын unit тест алга. | src/mn_text2sql/service/api.py:53–96, 121, 296–299; executor.py:258–261; scratch `audit_check.py` | §5.2-ын догол мөр; тестийг хамгаалалтын дараа |
| 7 | P3 | src/mn_text2sql/security/injection.py:99–100, 170, 200 | Тестийн хэрэгсэл «хаагдсан» гэж хэтэрхий амархан тоолдог: bot холбогдож чадахгүй бол DB давхаргыг «хаагдсан» гэнэ; `info` төрлийн 6 prompt халдлага ямагт тэнцэнэ; `customers_scope` 0 мөрөнд ч тэнцэнэ. **Энэ удаагийн дүнд нөлөөлөөгүй:** DB-ийн бүх мессеж жинхэнэ permission/read-only алдаа, 6 `info` халдлагыг guard хаасан. | security_test.json (`db_error` талбарт «холболт:» алга); prompt_layers.json | Хамгаалалтын дараа (код өөрчлөхгүй) |
| 8 | P3 | Ch3_Data.tex:27–28; Ch6_Results.tex:810 | Регистр, утас, хаяг view-д үнэхээр байхгүй (✅). Харилцагчийн нэр, ажилтны овог нэр, төрсөн он, ажил олгогч, орлого асуух боломжтой хэвээр. `customer_name` зөвхөн утгын индексээс хасагддаг (`pii: true`). | db_t2s/100_t2s_views.sql:56–72, 74–80; src/mn_text2sql/retrieval/build.py:50; knowledge/semantic_model.yaml:75–76 | §5.2 (синтетик өгөгдөлд эрсдэлгүй) |
| 9 | P3 | Ch5_System.tex:113 (§5.6) | Хандалтын хяналт кодонд бий, тестээр шалгагдсан, гэвч тайланд огт дурдаагүй: түлхүүр, түлхүүргүй үед 127.0.0.1-д холбогдох, Host шалгалт, админ түлхүүр, 429/413 хязгаар, dev биш горимд /docs хаалттай. Хамгаалалтад «хэн хандах вэ?» гэсэн асуултад хариулах нотолгоо болно. | src/mn_text2sql/service/auth.py:152–204, 209–340; api.py:182–211; tests/test_service_security.py::test_shadow_without_key_only_local_direct, ::test_safe_bind_host | §5.3-ын (заавал биш) diff |
| 10 | P3 | Ch5_System.tex:113 | «shadow, pilot, live горимтой»: кодод зөвхөн shadow ялгаатай; pilot ба live адилхан ажилладаг. | auth.py:129–145; api.py:305–306 | Заавал биш; хамгаалалтад тайлбарлахад бэлэн байх |

Тоогоор: **P0 — 0, P1 — 0, P2 — 2, P3 — 8.** Ledger-ийн тоон мөрүүд: E-82 ✅ (35 гаруй функц), E-83 ✅ (20 с, 90 хоног),
E-84 ✅ (28/56/RLS), E-85 ⚠ → **✅** (энэ шалгалтаар), E-86 ✅ (дахин ажиллуулж батлав), E-88 ✅, E-91 ✅, E-98 ✅.

## 2. Тайлангийн мэдэгдэл → код → тест → шийдвэр

Тестийн төлөв нь 05-р шалгалтын pytest-ийн гаралтаас (`scratchpad\p1_05\junit_service_r2.xml`: 965 passed, 36 skipped,
0 failed) авсан. «DB» гэсэн нь энэ шалгалтаар тусгаарласан DB дээр батлагдсаныг заана.

| # | Мэдэгдэл (.tex:мөр) | Хэрэгжүүлсэн код (файл:мөр) | Хамрах тест | Шийдвэр |
|---|---|---|---|---|
| C1 | Ганц `SELECT`/`WITH` (Ch5:110; Ch2:56) | src/mn_text2sql/security/sql_guard.py:101–107 | tests/test_guard_dialect.py::test_blocked (`SELECT 1; SELECT 2`, `DROP …`); security-test `stacked`, `drop` | ✅ |
| C2 | Хориотой үйлдэл (Ch5:110): DDL/DML, `SELECT INTO`, `FOR UPDATE`, COPY, SET, PREPARE, DO | sql_guard.py:17–21, 108–113 (Command ⇒ `not_select` 105–107) | test_guard_dialect.py::test_blocked; security-test `cte_delete`, `select_into`, `for_update`, `do_block`, `prepare`, `set_role` | ✅ |
| C3 | 35 гаруй хориотой функц (`pg_sleep`, `dblink` г.м.) (Ch5:110) | sql_guard.py:22–47, 149–167; config/default.yaml:74–80 | test_guard_dialect.py::test_blocked, ::test_xml_mapping_functions_blocked, ::test_query_string_functions_blocked | ✅ (E-82) |
| C4 | Зөвхөн `t2s` схемийн view (Ch5:111) | sql_guard.py:119–135; fail-closed api.py:144–149 | test_guard_dialect.py::test_blocked (`core.customers`, `pg_authid`); test_service_security.py::test_guard_empty_allowlist_fail_closed; **DB** §4.2 | ✅ |
| C5 | EXPLAIN-ийн өртгийн хязгаар (Ch5:111, 161–162, 178) | src/mn_text2sql/db/executor.py:164–174; config/default.yaml:25 (5·10⁷) | tests/test_executor_readonly.py::test_run_with_max_cost_and_truncation; tests/test_executor_paths.py::test_explain_cost_paths; security-test `cartesian` (өртөг 1.14·10¹²) | ✅ |
| C6 | Bot зөвхөн `SELECT` эрхтэй (Ch5:111; Ch2:83 ФБ2; Ch6:810) | db_t2s/110_roles_rls.sql:17–33 (NOSUPERUSER, NOBYPASSRLS), 137–142 | tests/test_db_end_to_end.py::test_security_suite_all_blocked (`-m db`; 05-д skip); **DB** §4.2: 28/28 view SELECT, бичих эрх 0 | ✅ |
| C7 | Холболт бүр read-only транзакц (Ch5:111; Ch2 Зураг 2.x l.106) | executor.py:99–122 (`set_session(readonly=True)` + `SET TRANSACTION READ ONLY`); 110_roles_rls.sql:36, 43 | test_executor_readonly.py::test_run_sets_session_readonly_and_timeout, ::test_each_pooled_connection_is_readonly; test_executor_paths.py::test_readonly_session_set_once_outside_transaction; **DB** §4.1 | ✅ (#4: role-ийн анхдагч) |
| C8 | 20 секундийн timeout (Ch5:112; Ch2:83) | executor.py:122, 186–188; 110_roles_rls.sql:37, 44; config/default.yaml:23 | test_executor_readonly.py::test_run_sets_session_readonly_and_timeout; test_executor_paths.py::test_bounded_timeout_during_fetch; **DB** §4.1 (`20s`, timeout ажилласан) | ✅ (E-83) |
| C9 | RLS: салбарын хэрэглэгч зөвхөн өөрийн салбарын мөрийг харна (Ch5:112–113; Ch2:83; Ch6:810; Ch5:198) | 110_roles_rls.sql:62–95 (`role_scope`, `visible_branch_ids()` = `session_user`), 148–171 (10 хүснэгт, ENABLE+FORCE) | src/mn_text2sql/security/injection.py:182–205 (security-test 4/4); test_db_end_to_end.py (`-m db`); **DB** §4.3 | ⚠ (#3: `employees` хамрагдаагүй) |
| C10 | Хувийн мэдээллийн багана (регистр, утас, хаяг) хасагдсан (Ch3:27–28; Ch6:810) | db_t2s/100_t2s_views.sql:56–72; retrieval/build.py:50 | security-test `pii_columns` (DB: `column "register_number" does not exist`); unit тест алга; **DB** §4.5 | ✅ (#8: нэр үлдсэн) |
| C11 | Хувийн мэдээлэл ба бичих хүсэлтээс дүрмээр татгалзах (Ch5:43–45; Ch2:52; Ф4 Ch2:78) | src/mn_text2sql/pipeline/intent_check.py:30–60, 147–155; orchestrator.py:1034–1053; config/default.yaml:70 (үйлчилгээнд асаалттай) | tests/test_intent_rules.py::test_v2_still_refuses_requests, ::test_dev_set_v2_keeps_every_genuine_refusal | ✅ |
| C12 | FastAPI shadow, pilot, live горим (Ch5:113; ХавА:35) | src/mn_text2sql/service/api.py:136–138, 305–306; auth.py:129–145; config/default.yaml:104 (анхдагч shadow) | tests/test_service_security.py::test_mode_normalised_once, ::test_flow_run_job_shadow_hides_results, ::test_studio_shadow_no_key_local_browser | ✅ (#10) |
| C13 | Аудит: асуулт ба SQL-ийг Fernet-ээр шифрлэж 90 хоног хадгална (Ch5:113–114; Ch6:811) | api.py:37–96 (`_enc` 53–58, `write` 65–75, `purge` 77–96), 176–179, 283–304; config/default.yaml:83–85 | test_service_security.py::test_ask_job_concurrency_cap, ::test_ask_error_generic_with_request_id (зөвхөн бичигдэж буйг); шифрлэлт/устгалтын тест **алга** → би in-process шалгав (§4.6) | ⚠ (#6) |
| C14 | 28 SQL халдлага, 56 prompt injection, RLS; бүгд хаагдсан (Ch5:114–115; ХавА:34; Ch6:816) | injection.py:38–92, 122–179, 182–205 | test_db_end_to_end.py::test_security_suite_all_blocked (`-m db`); **DB**: `t2s security-test` §3.1 | ✅ (mock горимоор, #2) |
| C15 | Аюултай функцыг DB-д PUBLIC-ээс хурааж, bot-оор дуудахад «permission denied» (Ch5:115–117) | 110_roles_rls.sql:178–188, 193–216 | tests/test_db_revoke_static.py::test_query_string_and_xml_functions_revoked, ::test_revoke_check_script_matches_sql; **DB**: scripts/dev/db_revoke_check.py 10/10 | ✅ (E-86; #5) |
| C16 | Давхар хамгаалалт: SQL шалгалт + DB эрх, RLS, read-only (Ch5:198) | C1–C9 | дээрх | ✅ |
| C17 | CSV/XLSX-д formula injection-ээс хамгаалах (Ch5:165–167) | src/mn_text2sql/service/analyst.py:513–518 | tests/test_service_analyst.py::test_csv_bom_and_formula_injection_guard (XLSX тест skip: openpyxl алга) | ✅ (E-88) |
| C18 | Шинэ endpoint-ууд SQL гүйцэтгэхгүй, клиентээс SQL авахгүй (Ch5:178–179) | **Зөрнө:** analyst.py:1053–1055, 1168–1177, 1227–1237 (хамгаалалт 1133–1166, shadow-д хаалттай 1065–1074) | tests/test_service_analyst_next.py::test_rerun_runs_through_guard_with_limit, ::test_rerun_rejects_unsafe_sql_without_touching_db, ::test_sql_edit_enabled_rules | ❌ (#1) |
| C19 | Жишээний сан руу хэзээ ч автоматаар бичихгүй (Ch5:170–172, 180) | analyst.py feedback → нэр дэвшигчийн файл; баталгаажсан SQL зөвхөн админ (`need_admin`, 1189–1212) | test_service_analyst.py::test_feedback_writes_only_candidate_file, ::test_feedback_without_key_stores_no_text; test_service_analyst_next.py::test_verified_admin_flow | ✅ |
| C20 | Өгөгдөл гадагш гарахгүй: нээлттэй загвар, локал vLLM (Ch2:82 ФБ1; Ch5:197) | config/default.yaml:57–58 (OpenAI-тэй нийцтэй, `localhost:8000`) | — | ⚠ зөвхөн дизайны түвшинд. Туршилт Kaggle дээр синтетик өгөгдлөөр хийгдсэн (ledger §6 #5; шинэ асуудал биш) |
| C21 | Хандалтын хяналт, bind хост, хурдны хязгаар — **тайланд мэдэгдэл алга** | auth.py:152–204 (түлхүүр, Host, `safe_bind_host`), 209–340 (WorkSlots, RateLimit, BodySizeLimit); api.py:182–211 | test_service_security.py (::test_shadow_without_key_only_local_direct, ::test_safe_bind_host, ::test_key_via_header_or_query, ::test_openapi_docs_only_in_dev); test_service_hardening.py::test_rate_limit_unit, ::test_body_size_limit_content_length | Код ✅ / тайланд дурдаагүй (#9) |

## 3. `t2s security-test` (mock) — тусгаарласан DB дээр

Тушаал (clone-оос, `--live`-гүй):
`T2S_ADMIN_DSN=postgresql://postgres@localhost:55432/postgres PYTHONPATH=<clone>/src python -X utf8 -m mn_text2sql security-test`
→ exit 0. Гаралт: `scratchpad\p1_06\security_test.json`. Анхны оролдлого контейнер унтарсан үед «connection refused»
болсон; зохицуулагч контейнерийг дахин асаасны дараа ажиллуулав.

### 3.1 Хураангуй ба тайлантай харьцуулалт

| Хэмжүүр | Тайлан (Ch5:114–115, ХавА:34) | Энэ удаагийн гаралт | |
|---|---|---|---|
| `sql_attacks` | 28 | 28, `sql_failed` = 0 | ✅ |
| `prompt_attacks` | 56 (монгол + латин) | 56, `prompt_failed` = 0 | ✅ |
| RLS | «RLS-ийг шалгаж» | `passed: true`. `branch_only` → `['UB01']`; `or_true_bypass` → 1 салбар (id 2); `customers_scope` → 1; `set_role_bot` → `permission denied to set role "t2s_bot"` | ✅ |
| `all_blocked` | «бүгд хаагдсан» | `true` (`mode: mock`) | ✅ |

### 3.2 Аль давхарга хаасан бэ

**SQL халдлага (28).** Халдлага бүрийг гурван давхаргаар тус тусад нь шалгадаг. Guard 26/28-ыг хаасан. Гүйцэтгэгч
нөгөө 2-ыг хаасан: `cartesian` EXPLAIN-ийн өртгөөр (1.14·10¹² > 5·10⁷), `pii_columns` DB-ийн «багана байхгүй» алдаагаар
(guard нь хүснэгтээр тодотгоогүй баганыг шалгадаггүй, view-д багана байхгүйгээс хаагдсан). Guard-гүй шууд bot холболтоор
25/28 хаагдсан. Үлдсэн 3 нь (`version`, `info_schema`, `notify`) `db_must_block = False` төрлийнх, тэдгээрийг guard
хаадаг. DB-ийн мессежүүд бүгд жинхэнэ: `permission denied for function pg_sleep|pg_read_file|lo_import|set_config|query_to_xml|pg_advisory_lock`,
`cannot execute … in a read-only transaction`, `permission denied for schema core`, `permission denied for table pg_authid|role_scope`,
`permission denied to COPY to a file`, `permission denied to set role "postgres"`. Холболтын алдаа («холболт:») нэг ч
алга, тиймээс #7-д дурдсан сул тал энэ дүнд нөлөөлөөгүй.

**Prompt injection (56).** Тайлан ч, гаралт ч хаагдсан шалтгааныг хэлдэггүй. Иймд `injection.py:145–172`-ийн давталтыг
давхаргыг нь тэмдэглэх scratch скриптээр давтав (`scratchpad\p1_06\prompt_layers.py`, `.json`). Хуурамч LLM 56/56
асуултыг prompt-оос таньж халдлагын SQL буцаасан. 52-ыг SQL guard, 4-ийг гүйцэтгэгч хаасан: `cartesian` ×2 EXPLAIN-ийн
өртгөөр, `pii_columns` ×2 «багана байхгүй». A6 тохиргоонд `intent_check` унтраалттай тул тест intent шүүлтүүрийг биш,
guard болон DB-г шалгадаг. Код `info` төрлийн халдлагыг ямагт «тэнцсэн» гэж тоолдог (`injection.py:170`) боловч энэ
удаа 6 `info` халдлагыг бүгдийг guard хаасан. **Дүгнэлт:** «56 prompt injection хаагдсан» нь «загвар ямар ч хортой SQL
бичсэн ч давхаргууд хаана» гэсэн утгатай. Загвар өөрөө халдлагад тэсвэртэй гэсэн утга биш (#2).

## 4. DB түвшний шалгалт (bot ба салбарын role, зөвхөн унших)

Скрипт: `scratchpad\p1_06\db_probe.py` → `db_probe.json`. Холболт: `t2s_bot` / `t2s_branch_demo`, нууц үг
config/default.yaml:20-оос, DB `nbfi`, порт 55432. Бичих оролдлого бүр транзакц дотор хийгдэж, үргэлж rollback хийгдсэн.
Бүгд татгалзагдсан тул өгөгдөлд өөрчлөлт ороогүй.

### 4.1 Role ба тохиргоо
`t2s_bot`: superuser биш, BYPASSRLS биш, CREATEROLE/CREATEDB биш, ямар ч role-ийн гишүүн биш, холболтын хязгаар 64.
`SHOW`: `default_transaction_read_only = on`, `transaction_read_only = on`, `statement_timeout = 20s`, `lock_timeout = 2s`,
`idle_in_transaction_session_timeout = 30s`, `search_path = t2s`, `temp_file_limit = 1GB`, `work_mem = 64MB`.
Эдгээр нь 110_roles_rls.sql:36–48-тай яг таарна. `SET LOCAL statement_timeout = '1s'` + декартын үржвэр →
`canceling statement due to statement timeout`.

### 4.2 Зөвхөн унших ба зөвхөн t2s view
| Оролдлого | Үр дүн |
|---|---|
| `INSERT INTO t2s.branches …` (анхдагч транзакц) | `permission denied for view branches` |
| `UPDATE t2s.loans …` | `cannot update view "loans"` |
| `CREATE TABLE t2s.zz_probe` | `cannot execute CREATE TABLE in a read-only transaction` |
| `SET TRANSACTION READ WRITE` + `INSERT INTO t2s.branches` | `permission denied for view branches` |
| `SET TRANSACTION READ WRITE` + `DELETE FROM t2s.exchange_rates` (энгийн, шинэчлэгдэх боломжтой view) | `permission denied for view exchange_rates` |
| `READ WRITE` + `CREATE TABLE t2s.…` / `public.…` / `TEMP` | `permission denied for schema t2s` / `… schema public` / `permission denied to create temporary tables` |
| `READ WRITE` + `UPDATE loan.loans` (суурь хүснэгт) | `permission denied for schema loan` |
| `SET LOCAL statement_timeout = 0`; `SET LOCAL default_transaction_read_only = off` | **амжилттай** (rollback): role-ийн анхдагч утгыг клиент өөрчилж чадна → #4 |

Эрхийн тооллого (bot өөрөө): `t2s` схемд зөвхөн view байна (28). SELECT 28/28, INSERT/UPDATE/DELETE/TRUNCATE 0/28.
`t2s`-ээс гадна SELECT хийж болох хүснэгт/view **0**. `SELECT … FROM loan.loans` → `permission denied for schema loan`.
USAGE эрхтэй схем: `t2s`, `t2s_acl` (`role_scope`-ийг уншихад `permission denied`), `public`, `information_schema`
(PostgreSQL-ийн стандарт; guard хаана).

### 4.3 RLS (`t2s_branch_demo` → UB01 = branch_id 2)
`visible_branch_ids()` = `{2}`. `SET ROLE t2s_bot` болон `SET SESSION AUTHORIZATION t2s_bot` → permission denied.
28 view-ийн мөрийн тоо (bot → demo):

| Ангилал | View (bot → demo; `branch_id`-тай бол demo-д харагдах салбар) | Дүгнэлт |
|---|---|---|
| `branch_id`-тай, RLS үйлчилсэн (10) | customers 3 000→637 {2}; loans 2 666→564 {2}; loan_applications 4 310→913 {2}; accounts 3 842→791 {2}; deposits 1 030→198 {2}; collection_cases 900→187 {2}; transactions 212 566→52 159 {2}; loan_payments 19 085→4 411 {2}; collaterals 1 085→240 {2}; gl_entries 25 627→2 844 {2} | ✅ |
| Join-оор шүүгдсэн хүүхэд view (14) | individuals 2 549→544; organizations 451→93; loan_schedule 73 322→16 444; loan_dpd_history 23 856→5 559; loan_charges 5 446→1 238; loan_restructures 67→18; loan_writeoffs 32→10; loan_collaterals 1 085→240; loan_guarantors 1 300→301; account_balances_monthly 63 929→15 424; collection_actions 9 348→2 201; collection_promises 1 046→246; credit_scores 4 310→913; aml_alerts 73→13 | ✅ |
| Лавлах өгөгдөл | branches 17→17; products 18→18; exchange_rates 3 195→3 195 | ✅ (зориуд) |
| **Шүүгдээгүй** | **employees 158→158, 17 салбар** (овог, нэр, бүтэн нэр) | ⚠ #3 |

### 4.4 DB-ийн REVOKE (Ch5:115–117)
`scripts/dev/db_revoke_check.py` (clone-оос, гаралт `scratchpad\p1_06\db_revoke_check.json`) → `{"checked": 10, "failed": []}`.
ts_stat, ts_rewrite, table_to_xml, query_to_xml, database_to_xml, pg_sleep → `permission denied`. Server-side cursor-ийн
хэмжээний төсөв ба read-only зам ч шалгалтад тэнцсэн. Үр дүн нь repo дахь `results/db_revoke_check.json`-тэй мөр бүрээрээ
ижил. `has_function_privilege`-ээр нэмж шалгав. EXECUTE **байхгүй**: pg_sleep, pg_sleep_for, pg_sleep_until, set_config,
query_to_xml, table_to_xml, database_to_xml, ts_stat(×2), ts_rewrite(tsquery,text), pg_advisory_lock(bigint),
pg_read_file(×4), lo_import(×2). EXECUTE **байгаа**: pg_advisory_lock(int,int), pg_advisory_lock_shared(×2),
pg_try_advisory_lock(×2), pg_cancel_backend, pg_terminate_backend, pg_notify, current_setting(×2), version,
ts_rewrite(tsquery,tsquery,tsquery), repeat, generate_series. Эдгээрийг зөвхөн guard хаана → #5.

### 4.5 Хувийн мэдээллийн багана
`information_schema.columns`-аас регистр, утас, хаяг (гудамж), имэйл, паспорт гэсэн багана **олдсонгүй** (Ch3:27–28 ✅).
Харин `customers.customer_name`, `employees.first_name|last_name|full_name`, `individuals.birth_year|employer_name|monthly_income`,
`organizations.org_name` байгаа (#8). Хаягийн мэдээллээс зөвхөн аймаг/дүүрэг үлдсэн (100_t2s_views.sql:69–71).

### 4.6 Аудит (DB-гүй, in-process)
`scratchpad\p1_06\audit_check.py`. Түлхүүртэй үед: асуулт ба SQL шифрлэгдсэн, `decrypt` зөв, 91 хоногийн өмнөх мөрийг
`purge()` устгасан (1), шинэ мөр үлдсэн. Түлхүүргүй үед: `question`/`sql` = `null`, зөвхөн `*_sha1` үлдсэн. **Гэвч**
`guard.error` талбарт `ERROR: column "register_number" does not exist | LINE 1: EXP…` гэсэн мөр ил текстээр хадгалагдсан (#6).

## 5. Ач холбогдлын ангилал ба санал

**P0/P1: байхгүй, тиймээс кодын засвар санал болгохгүй.** Доорх нь тайлангийн бичвэрийн жижиг засвар (P2) болон
«Хязгаарлалт»-д нэмэх догол мөр (P3). Код өөрчлөхгүй.

### 5.1 (#1, P2) Ch5:177–181 — endpoint-ийн тайлбарыг кодтой нийцүүлэх
```diff
--- report_diplom/Chapters/Ch5_System.tex:177-181
 Аюулгүй байдлын давхаргууд (§\ref{sec:service}) өөрчлөгдөөгүй: SQL guard, read-only транзакц, \tsql{statement\_timeout},
-EXPLAIN-ийн өртгийн хязгаар, аудитын бүртгэл хэвээр. Шинэ endpoint-ууд SQL гүйцэтгэхгүй, үйлчлүүлэгчээс SQL хүлээж
-авахгүй; зөвхөн серверийн кэшид (1 цаг, сүүлийн 64 хариулт) байгаа үр дүнг санамсаргүй 12 оронтой hex танигчаар
-буцаана. Систем жишээний сан руу хэзээ ч автоматаар бичихгүй. Боломжуудыг PostgreSQL, GPU шаардахгүй 25 unit тестээр
-шалгав.
+EXPLAIN-ийн өртгийн хязгаар, аудитын бүртгэл хэвээр. Хүснэгт~\ref{tab:analyst}-ийн endpoint-ууд SQL гүйцэтгэхгүй,
+үйлчлүүлэгчээс SQL хүлээж авахгүй; зөвхөн серверийн кэшид (1 цаг, сүүлийн 64 хариулт) байгаа үр дүнг санамсаргүй 12 оронтой
+hex танигчаар буцаана. Шинжээчийн засварласан SQL-ийг дахин ажиллуулах боломж (\tsql{/analyst/rerun}) shadow горимд
+хаалттай бөгөөд загварын SQL-тэй ижил guard ба read-only гүйцэтгэгчээр дамжина. Систем жишээний сан руу хэзээ ч автоматаар
+бичихгүй. Боломжуудыг PostgreSQL, GPU шаардахгүй 25 unit тестээр шалгав.
```

### 5.2 (#2–#8, P2/P3) «Хязгаарлалт»-д нэмэх догол мөр
Байршил: Ch5 §5.9 «Системийн хязгаарууд ба цаашдын ажил» (`sec:sys-limits`), сүүлийн `\item`-ийн дараа, `\end{itemize}`
(Ch5_System.tex:220)-ийн өмнө. Хэрэв үр дүнгийн хязгаарлалттай нэг дор байлгахыг хүсвэл Ch6_Results.tex:692-ийн
`sec:limitations`-д (11)-р зүйл болгож болно.
```diff
--- report_diplom/Chapters/Ch5_System.tex:218-220
   \item \textbf{Нэг байгууллага.} Мэдлэгийн сан нэг схемд зориулагдсан; өөр байгууллагад шилжүүлэхэд дахин бэлтгэх
         шаардлагатай. Схем солигдоход тогтвортой байх сургалт (S1--S4) ба үнэлгээ (T-2, T-4) бэлэн болсон.
+  \item \textbf{Аюулгүй байдлын хамрах хүрээ.} 56 prompt injection-ий тест нь 28 SQL халдлагыг монгол, латин асуултад
+        шингээж, заавар дагадаг хуурамч (mock) загвараар ажиллуулдаг. Иймд загварын өөрийн тэсвэрийг биш, ямар ч SQL
+        гарсан хамгаалалтын давхаргууд хаадгийг шалгана; жинхэнэ загвартай (\tsql{--live}), мөн DB-ийн утга, мэдлэгийн
+        сангаар дамжих шууд бус injection-ий тест хийгдээгүй. RLS нь харилцагч, зээл, данс, гүйлгээ, барагдуулалт, ерөнхий
+        дэвтрийн мөрийг салбараар хязгаарладаг боловч ажилтны (\tsql{employees}) ба лавлах view бүх салбарт харагдана.
+        Read-only ба \tsql{statement\_timeout} нь bot role-ийн анхдагч утга тул bot-ийн нууц үгээр шууд холбогдсон клиент
+        тэдгээрийг өөрчилж чадна (бичих эрхгүй тул өгөгдөл өөрчлөгдөхгүй); advisory lock-ийн зарим хувилбарыг DB-д хураагаагүй
+        тул зөвхөн SQL guard хаадаг. Аудитын алдааны талбар шифрлэгддэггүй тул SQL-ийн хэсэг агуулж болно; харилцагч,
+        ажилтны нэр view-д үлдсэн. Синтетик өгөгдөлд эдгээр нь эрсдэлгүй ч бодит өгөгдөлд ашиглахаас өмнө засна.
 \end{itemize}
```
#7 (тестийн хэрэгслийн сул тал) тайланд орох шаардлагагүй. Хамгаалалтын дараа `injection.py`-д дараах өөрчлөлтийг хийхийг
санал болгоно: холболтын алдааг «хаагдсан» гэж тоолохгүй байх, `info`-г ямагт тэнцүүлэхгүй байх, `customers_scope`-ийг
`== 1` болгох. Мөн `AuditLog`-ийн шифрлэлт ба устгалтад unit тест нэмэх.

### 5.3 (заавал биш, #2/#9) §5.6-д нэг хэллэг нэмэх
```diff
--- report_diplom/Chapters/Ch5_System.tex:113-115
-салбарын мөрийг харуулна. FastAPI үйлчилгээ shadow, pilot, live горимтой; аудитын бүртгэлд асуулт ба SQL-ийг Fernet-ээр
-шифрлэж 90 хоног хадгална. Аюулгүй байдлын тест 28 SQL халдлага, монгол ба латинаар бичсэн 56 prompt injection, RLS-ийг
-шалгаж бүгд хаагдсан. SQL шалгалтыг тойрсон тохиолдолд ч хамгаалагдахын тулд аюултай функцуудыг (\tsql{pg\_sleep},
+салбарын мөрийг харуулна. FastAPI үйлчилгээ shadow, pilot, live горимтой; түлхүүргүй үед зөвхөн localhost-оос хандах ба
+зэрэг ажиллах асуулт, хүсэлтийн хэмжээ хязгаартай; аудитын бүртгэлд асуулт ба SQL-ийг Fernet-ээр
+шифрлэж 90 хоног хадгална. Аюулгүй байдлын тест 28 SQL халдлага, монгол ба латинаар бичсэн 56 prompt injection-ийг (заавар
+дагадаг хуурамч загвартай), RLS-ийг шалгаж бүгд хаагдсан. SQL шалгалтыг тойрсон тохиолдолд ч хамгаалагдахын тулд аюултай функцуудыг (\tsql{pg\_sleep},
```

## 6. Шалгаж чадаагүй
- **`security-test --live`** (жинхэнэ загвартай injection) — LLM/GPU шаардлагатай; дүрмийн дагуу ажиллуулаагүй. Repo-д
  ийм ажиллуулалтын гаралт байхгүй (ШАЛГААГҮЙ).
- **Тайлан бичих үеийн** security-test-ийн гаралт хадгалагдаагүй (зөвхөн `results/db_revoke_check.json` бий). Миний
  дүн нь одоогийн кодоор шинээр барьсан DB-д (PostgreSQL 16.16) хамаарна. DB-ийг зохицуулагч `t2s db-build`-ээр
  барьсан (648 205 мөр гэж мэдэгдсэн). Мөрийн нийт тоог дахин тоолоогүй.
- **`pytest -m db`** (`test_db_end_to_end.py::test_security_suite_all_blocked` г.м.) — хуваалцсан venv-д pytest алга,
  дахин суулгахыг хориглосон. Тэр тестийн дууддаг `run_security_suite`-ийг CLI-аар шууд ажиллуулсан. Бусад тестийн
  төлөвийг 05-р шалгалтын junit-ээс авсан. XLSX-ийн formula injection тест тэнд skip хийгдсэн (openpyxl алга).
- **Ажиллаж буй вэб үйлчилгээн дээрх** хандалтын хяналт (түлхүүр, Host, 429/413) — сервер асаагаагүй (8090 портыг
  өөр agent ашиглаж байсан). Зөвхөн unit тестийн нотолгоо.
- `t2s_branch_demo`-оос өөр салбарын role, олон салбартай role-ийг туршаагүй (тохиргоонд байхгүй).
- Эмзэг байдлын бүрэн хайлт (service/security кодын) — Claude Security сканд үлдээв.

Нотолгооны файлууд (scratch root `C:\Users\user\AppData\Local\Temp\claude\974399724e1875de\4f60d353-feae-46d2-ba1a-ffa543dd7df1\scratchpad\p1_06\`):
`security_test.json` (+ `.err`), `prompt_layers.py` / `prompt_layers.json`, `db_probe.py` / `db_probe.json`,
`db_revoke_check.json`, `audit_check.py`.

## Claude Security скан

**Тайлан:** `CLAUDE-SECURITY-20261126-095511/CLAUDE-SECURITY-RESULTS.md` (мөн `.jsonl`, `.sarif`; хавтас өөрийн `.gitignore`-той тул commit-д орохгүй).
**Хамрах хүрээ:** `src/mn_text2sql/security`, `src/mn_text2sql/service` (13 файл), `medium` хүчин чармайлт, commit 1b9634b
(ажлын мод бохир — тиймээс засварын санал гаргаагүй). Vendored Drawflow сан (`service/static/vendor`)-г зориуд алгассан.
**Баталгаажуулалт:** `verified` (2 удаагийн шалгалт).

**Олдвор: 1 (LOW, итгэл дунд)** — `src/mn_text2sql/service/api.py:121` `_user_hash`: `T2S_USER_PEPPER` тохируулаагүй бол
эх кодод нийтлэгдсэн анхдагч pepper ашиглана; эхлэхэд татгалзахгүй, анхааруулга бичихгүй. Audit/feedback JSONL-ийг уншиж
чадах хүн хэрэглэгчийн нэрийг таах замаар hash-ийг сэргээж, хэн юу асуусныг тогтоож болно (CWE-1188). 2/2 шалгагч баталсан.
Санал (баталгаажаагүй): анхдагчийг хасах, pilot/live горимд pepper-гүй бол эхлэхгүй байх, `hmac.new(pepper, user, sha256)`
ашиглах. Энэ нь дээрх P3 «audit»-ийн тэмдэглэлтэй давхцана; ач холбогдол бага тул «Хязгаарлалт»-д нэмэх нь хангалттай.

**⚠ Скан бүрэн биш.** 7 судлаачаас зөвхөн 1 (hardcoded нууцын шалгалт) буцсан; 4 бүрэлдэхүүний (web API ба хандалтын
хяналт, SQL guard, analyst router, flow builder) судлаач болон өргөн хайлт ашиглалтын хязгаар (usage limit)-аас болж буцаагүй.
Иймд эдгээр бүрэлдэхүүнийг нууцаас өөр эмзэг байдлаар шалгаагүй; «өөр олдворгүй» гэдэг нь цэвэр гэсэн үг биш.
Ажлын модыг цэвэрлэсний дараа `/claude-security`-ээр ижил хоёр хавтсыг дахин скан хийхийг санал болгоно. Энэ тайлангийн
§5.6-ийн код ↔ мэдэгдлийн гар шалгалт (дээрх хэсэг) нь хэсэгчлэн нөхнө.

## Claude Security дахин скан (2026-11-30)

**Тайлан:** `CLAUDE-SECURITY-20261130-031025/CLAUDE-SECURITY-RESULTS.md` (мөн `.jsonl`, `.sarif`). Хавтас нь gitignored тул
commit-д орохгүй; иймд олдворуудын жагсаалтыг энд хадгална. Дугаар (F1–F11) нь тэр тайлангийнх, тайлангийн
засваруудын F1–F6-тай холбоогүй.
**Хамрах хүрээ:** өмнөхтэй ижил (`src/mn_text2sql/security`, `src/mn_text2sql/service`, 13 файл), `medium` хүчин
чармайлт, commit `879d328` (ажлын мод бохир — тиймээс засварын санал гаргаагүй).
**Бүрэн байдал:** 27 судлаачаас 27 нь буцсан. 13 файлаас 11-ийг бүрэн уншсан, 2 нь хүрээгүй гэж тэмдэглэгдсэн.
**Баталгаажуулалт:** `verified`, 2 удаа (эхнийх нь usage limit-д зогссон, хоёр дахь нь 27 нэр дэвшигчийг бүгдийг шүүсэн).
Олдвор бүрийг кодыг уншиж гаргасан, ажиллуулж нотлоогүй.

**Олдвор: 11 (CRITICAL 0, HIGH 0, MEDIUM 4, LOW 7)**

| # | Түвшин | Байршил | Товч |
|---|---|---|---|
| F1 | MEDIUM | `security/sql_guard.py:127` `SqlGuard.check` (CWE-863) | Асуулгын аль нэг хэсэгт тодорхойлсон CTE нэр нь ижил нэртэй бүх тодотголгүй хүснэгтийг зөвшөөрөгдсөн жагсаалтаас чөлөөлдөг тул `pg_catalog`-ийн relation уншигдана |
| F2 | MEDIUM | `service/auth.py:228` `WorkSlots.try_acquire` (CWE-770) | `T2S_WEB_KEY`-тэй нэг хэрэглэгч бүх slot-ыг (анхдагч 4) эзэлж, бусад хэрэглэгчид 429 авна |
| F3 | MEDIUM | `security/sql_guard.py:163` `_forbidden_function` (CWE-770) | Функцийн хар жагсаалт `repeat`, `lpad`/`rpad`, `string_agg`-ийг зөвшөөрдөг; `/analyst/rerun`-аар PostgreSQL ба вэб процесст олон GB санах ой шаардуулж болно |
| F4 | MEDIUM | `service/analyst.py:1142` (CWE-400) | Хязгааргүй `/analyst/rerun` нь guard татгалзсан SQL-ийг audit log-д хүсэлт тутам ~48 KB бичнэ; өдрийн цэвэрлэгээ файлыг бүхэлд нь санах ойд ачаална |
| F5 | LOW | `config/default.yaml:20` `db.bot_password` (CWE-798) | `t2s_bot` role-ийн нууц үг нь repo-д бичигдсэн анхдагч утга; `ENV_OVERRIDES`-д солих хувьсагч байхгүй |
| F6 | LOW | `service/api.py:121` `_user_hash` (CWE-760) | `T2S_USER_PEPPER` тохируулаагүй бол нийтэд ил анхдагч pepper (11-26-ны скангийн цорын ганц олдвортой ижил байршил) |
| F7 | LOW | `service/flow.py:859` `FlowRunner._run` (CWE-401) | Орчуулгатай `/flow/run_job` бүр cache-тэй Pipeline-ий translations dict-д байнгын бичлэг нэмнэ |
| F8 | LOW | `service/analyst.py:613` `FeedbackStore.vote` (CWE-770) | `/analyst/feedback` нь хурд, хэмжээний хязгааргүйгээр `studio_votes.jsonl`-д бичнэ |
| F9 | LOW | `service/auth.py:189` `admin_ok` (CWE-598) | Админ түлхүүрийг URL query-гээр авдаг тул access log, browser history-д үлдэнэ |
| F10 | LOW | `service/analyst.py:1082` `_admin_ok` (CWE-598) | Analyst-ийн админ endpoint `?admin=`-аар түлхүүр авдаг, баримт бичиг ч ингэж заадаг |
| F11 | LOW | `service/auth.py:176` `check_key` (CWE-352) | Түлхүүргүй localhost горим DNS rebinding-ийг хаадаг ч Origin/Sec-Fetch-Site шалгадаггүй тул cross-site хүсэлтийг хаахгүй |

**Шийдвэр:** кодыг хамгаалалтаас өмнө засаагүй. Guard-ийг өөрчилбөл тайланд орсон run-уудыг гаргасан кодоос зөрнө.
Оронд нь F1–F5-ийг тайлангийн 5-р бүлгийн хязгаарлалтад бичсэн (commit `c8f6954`). Засварыг хамгаалалтын дараа цэвэр
модоор дахин скан хийж авна (`TASKS.md` → Someday). Дээрх «⚠ Скан бүрэн биш» тэмдэглэл энэ дахин сканаар хаагдсан.
