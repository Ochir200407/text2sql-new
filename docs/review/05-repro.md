# 05 — Давтагдах байдал ба нөөцлөл

> **Огноо:** 2026-11-26 (дуусгасан 2026-11-27) · **Branch:** `review/predefense` (HEAD `1b9634b`)
> **Хамрах хүрээ:** (1) Хавсралт А-ийн дагуу цэвэр орчинд суулгаж PostgreSQL-гүй pytest; (2) эцсийн adapter, Kaggle-ийн
> гаралтын байршил ба хувийн HF repo-д нөөцлөх төлөвлөгөө; (3) `results/runs`-ийн 122 run файлын meta-ийн бүрэн байдал.
> **Мөрдсөн дүрэм:** туршилт, GPU, `t2s` DB команд ажиллуулаагүй; `localhost:5432`-д хүрээгүй (pytest-ийн DSN-ийг хаалттай
> порт `127.0.0.1:1` руу чиглүүлсэн); fresh2/fresh3/fresh4-ийн асуулт ба JSONL-ийг нээгээгүй (зөвхөн meta/summary);
> HF/Kaggle-д нэвтрээгүй, **юу ч байршуулаагүй, repo үүсгээгүй** — §2-ын төлөвлөгөөг эзэмшигч батлахыг хүлээж байна.

## Товч дүгнэлт

- Хавсралт А-ийн `pip install -e .` 34 с-д амжилттай суусан ч pytest суулгадаггүй. `.[dev]` нэмэхэд pytest цуглуулгын
  2 алдаагаар тасарна (`pydantic` алга). `.[dev,service]` орчинд **1 001 тест цуглуулж, 965 давж, 36 алгассан (27 нь DB), 0
  унасан** (pytest 9.2.0, 136 с). Тайлангийн «509 / 482 / 27»-аас зөвхөн 27 таарна (ledger §3 #14 баталгаажсан).
- Эцсийн adapter-ууд (d2, d5–d8, MADLAD M1/M2) **локалд огт байхгүй**, зөвхөн Kaggle-ийн хувийн dataset ба notebook-ийн
  Output-д хадгалагдаж байна. `results/`, `build/`, `data/` нь gitignore-д орсон бөгөөд зөвхөн энэ компьютерт байна. Тиймээс
  ганц цэг унахад бүх зүйл алдагдах эрсдэлтэй.
- 122 run файлаас 119 нь meta-тай. Seed, opts_hash, eval_set, DB fingerprint, prompt_version бүх meta-д бий. Харин git commit
  0/119, `code_digest` 32/119, serving/GPU 48/119, орчуулгын кэшийн sha1 32/87 run-д л бий. Эцсийн дүн бүрийг WORKLOG-оор
  Kaggle-ийн кодын багцын хувилбартай холбож болно. Гэвч hash-аар аль ч git commit-той холбогдохгүй.

## Олдворууд

| # | Ач холбогдол | Байршил (файл:мөр) | Асуудал | Нотолгоо | Санал |
|---|---|---|---|---|---|
| 1 | **P1** | report_diplom/Chapters/Ch5_System.tex:19 | «509 тест, PostgreSQL-гүй 482 давдаг, 27 PG шаарддаг» гэсэн тоо хуучирсан (ledger §3 #14, E-75) | `.[dev,service]` орчин, HEAD 1b9634b: 1 001 цуглуулсан, 965 давсан, 36 алгассан (27 DB + 9 бусад), 0 унасан (§1.2) | §1.4-ийн diff |
| 2 | **P1** | report_diplom/Appendices/AppendixA.tex:10 | Хавсралт А-д зөвхөн `pip install -e .` бичигдсэн бөгөөд pytest-ийн тушаал огт алга. Ингэж суулгавал pytest суухгүй. `.[dev]` нэмэхэд цуглуулга тасарна | `No module named pytest`; `.[dev]` → `Interrupted: 2 errors during collection` (analyst.py:1044 `from pydantic import …`) | `pip install -e ".[dev,service,embed]"` болон `python -m pytest -q` мөрийг нэмэх (§1.4) |
| 3 | **P1** | docs/WORKLOG.md:96, 118, 1419, 1469, 1761–1776, 2046; .gitignore:2–8 | Эцсийн adapter (d2, d5, d6, d7, d8, MADLAD M1/M2) ба кодын багцууд зөвхөн Kaggle-ийн хувийн dataset/Output-д, run-ий гаралт ба `data/` зөвхөн энэ зөөврийн компьютерт байна. Хоёр дахь нөөц алга. Өмнөх сессүүдийн scratchpad-ийн хуулбарууд (up13, up22, v42, v51) аль хэдийн устсан | `build/`-д `*.safetensors` 0 ширхэг, `adapters/` хавтас алга; `git ls-files results build data` → 0; Temp-д зөвхөн up26 ба v55dl үлдсэн (§2.1) | Эзэмшигчийн зөвшөөрлөөр хувийн HF repo-д нөөцлөх (§2.3). Үүнийг 12-16-аас өмнө хийх |
| 4 | **P1** | results/runs/*/*/*.meta.json; src/mn_text2sql/eval/runner.py:68–84, 105–118; Ch5_System.tex:199 | Аль ч run git commit-тай hash-аар холбогдохгүй. `code_version.commit` 119/119 run-д `null`. 19 өөр `tree_sha1` ба 6 өөр `code_digest` утгын аль нь ч 7 commit-ийн утгатай таарахгүй. Эцсийн кодыг зөвхөн Kaggle-ийн `t2s-code-d6` v7/v9/v16 хувилбараас олж болно. V55-ын run-ий digest `f83ecb073c82` нь тэр кодын багцын (v19/v20) өөрийн digest `f3e8e39e2389`-тэй ч таарахгүй байна | §3.3: commit бүрийг `git archive`-аар задалж `code_digest`-ийг дахин тооцоолсон (тооцооллыг жинхэнэ функцээр баталгаажуулсан) | Кодын багцын хувилбаруудыг нөөцлөх (§2.3). Хавсралт А-д «дүн → Kaggle хувилбар → кодын багц → digest → adapter SHA256» хүснэгт нэмэх (§1.4, diff Г) |
| 5 | P2 | report_diplom/Appendices/AppendixA.tex:39–47 | Kaggle-ийн үе шатын жагсаалт e2test…web дээр зогссон. Эцсийн бүх дүнг гаргасан `d6eval`, `d7` (fresh2: `kaggle_overrides_d7f2.env`), `d8` (fresh3: `kaggle_overrides_f3final_d8.env`), `mt2` үе шат алга | scripts/server/run_plan_l4.sh:1640, 1690, 1984, 2067 | §1.4, diff В |
| 6 | P2 | AppendixA.tex:15; src/mn_text2sql/retrieval/embed.py:52–61 | Тайлбарт «BM25 + BGE-M3» гэсэн ч `pip install -e .`-д sentence-transformers ордоггүй. Тэгэхэд `index-build` зөвхөн анхааруулга гаргаад BM25 индекс үүсгэдэг. Энэ нь туршилтынхаас өөр индекс | `get_embedder` ImportError-ыг барьж `None` буцаадаг; run-ий meta-д `embedder: BAAI/bge-m3` | `.[embed]` суулгахыг заах (diff Б) |
| 7 | P2 | results/runs/**/*.meta.json (`vllm_args`, `serving`, `model_revision`, `caches`) | Meta-ийн утга буруу эсвэл дутуу. `vllm_args` 119/119 run-д models.yaml-ийн анхдагч `bfloat16` бичигдсэн. Гэтэл 48 T4 run-д бодит утга нь `--dtype half` (ledger §6 #5). 10-31-ээс өмнөх 71 run-д GPU/dtype огт бичигдээгүй. `model_revision` 100/119 run-д `main` (pin хийгээгүй). Орчуулгын кэшийн sha1 55/87 run-д алга, үүнд урьдчилан бүртгэсэн M1ens-ийн гишүүд ч орно | §3.1. HF API (нийтийн): Arctic `main` = `2d73facaf…` (2025-05-29-өөс хойш өөрчлөгдөөгүй), тиймээс жин нь ижил | Тайланд «T4 fp16» гэж тодорхой бичих (Ch6:700–701). Хамгаалалтын дараа models.yaml-д revision-ийг commit-оор pin хийх |
| 8 | P2 | src/mn_text2sql/eval/reselect.py:364–367; src/mn_text2sql/eval/report.py:395–410 | GPU-гүй үүсгэсэн 70 run (гол `*_v3f` бүгд ордог) эх run-ийн meta-г хуулдаг тул reselect алхмын код, огноо, DB бичигддэггүй. `derive-abstain` meta огт бичдэггүй, тиймээс test/E3c meta-гүй. Мэдэгдэж буй: test/H4 зөвхөн `__t4`, fresh/M1a 0 байт | §3.2 | Хязгаарлалт хэсэгт нэг өгүүлбэр нэмэх. Код (хамгаалалтын дараа): derived meta-д `derived_at`, `code_digest`, `db_snapshot` нэмэх |
| 9 | P2 | git `origin/main` (1b9634b); evalset/fresh2.jsonl, fresh3.jsonl, fresh4.jsonl | Битүүмжилсэн гурван сан git-д commit хийгдэж GitHub-ийн `origin/main` руу push хийгдсэн. Repo-ийн нийтэд харагдах эсэхийг шалгаагүй. fresh4 нь хэмжилтээсээ (V56, 11-26) өмнө, 11-25-нд push хийгдсэн | `git cat-file -e origin/main:evalset/fresh{2,3,4}.jsonl` → гурвуулаа бий. Commit 7c1740c (fresh2/3) нь fresh3-ийн хэмжилтийн дараа хийгдсэн | Эзэмшигч GitHub repo private эсэхийг шалгана. HF нөөцөд git түүхийг оруулахгүй (§2.4) |
| 10 | P3 | results/runs/dev/A1/*.meta.json (4 хувилбар), dev/A6/…mn__s0.meta.json | `started` = `finished`, `wall_seconds` 0, `questions_this_run` 0. Хоосон resume сесс meta-г дарж бичсэн тул үүсгэсэн огноо ба орчин алдагдсан | §3.1 | Хязгаарлалт эсвэл Хавсралт Г-д «A1-ийн meta дарагдсан» гэж тэмдэглэх |
| 11 | P3 | pyproject.toml:42; tests/conftest.py:13–25 | Marker-ийн тайлбарт `T2S_TEST_DSN` гэж бичсэн ч conftest `T2S_ADMIN_DSN`-ийг ашигладаг. `T2S_TEST_DSN` кодонд хаана ч хэрэглэгдэхгүй | grep | Тайлбарыг засах (§1.4, diff Д) |
| 12 | P3 | tests/test_service_analyst.py:8; tests/test_service_analyst_next.py:10; tests/test_flow_limits.py:248–249; pyproject.toml:25; .gitignore | Service-ийн 3 файл `importorskip("fastapi")` хийдэг. Харин 2 файл болон `test_flow_limits[False]` pydantic-ийг шууд импортлодог. `openpyxl` ямар ч extra-д зарлагдаагүй (3 тест алгасагдана). `*.egg-info` нь .gitignore-д алга, тиймээс Хавсралт А-ийн дагуу суулгахад `src/mn_text2sql.egg-info/` үлдэнэ | §1.3 | diff Д (кодын санал, хамгаалалтын дараа) |
| 13 | P3 | энэ компьютер (Windows 11, Smart App Control = Enforce) | Шинээр суулгасан scipy 1.18.1-ийн DLL-ийг эхний ачааллад «Application Control policy has blocked this file» гэж хориглосон. Үүнээс McNemar-ын 3–4 тест унасан, дахин ажиллуулахад давсан. Кодын алдаа биш. Харин хамгаалалтын демод шинэ venv-ээр `t2s compare` ажиллуулбал мөн ингэж унаж болзошгүй | `VerifiedAndReputablePolicyState = 1`. scipy 1.16.3 ба 1.15.3 хоригдоогүй | Демогийн venv-ийг урьдчилан бэлтгэж, нэг удаа `import scipy.stats` ажиллуулж шалгах |
| 14 | P3 | Ch6 (fresh2-ийн хэсэг); docs/WORKLOG.md:1597–1598, 1808–1810 | fresh2-ийн run-д fresh/test-ийн M1s7e-ээс өөр код ажилласан (digest `0b2325f94aaa` = t2s-code-d6 v9, нөгөөд нь `2fff1baa318c` = v7). WORKLOG-д «MINOR засвар» гэж бичигдсэн ч тайланд дурдагдаагүй | §3.3 | Validity хэсэгт нэг өгүүлбэр нэмэх |
| 15 | P3 | scripts/notebook/bootstrap.sh:58; build/pip_versions.txt | Kaggle дээрх үндсэн хамаарлууд (numpy, scipy, rapidfuzz, psycopg2, fastapi) `>=`-ээр суудаг. `pip_versions.txt`-д зөвхөн GPU-ийн сангууд бичигддэг | — | `pip freeze`-ийг run бүрийн build-д хадгалах (хамгаалалтын дараа) |

Тоолол: **P0 0 · P1 4 · P2 5 · P3 6.**

## 1. Цэвэр суулгалт ба pytest

### 1.1 Арга

- `git clone` хийж HEAD `1b9634b`-ийг scratch хавтсанд татсан (commit хийгээгүй өөрчлөлт ба `results/`, `build/`, `data/` ороогүй).
  `python -m venv` (Python 3.12.10, Windows 11) үүсгээд clone дотор Хавсралт А-д бичсэнээр яг `pip install -e .` ажиллуулсан.
  Үүний дараа `.[dev]`, тэгээд `.[dev,service]` нэмж суулгасан.
- DB-ийн хамгаалалт: `T2S_TEST_DSN` тохируулаагүй (кодонд ч хэрэглэгддэггүй). Conftest DB-тэй эсэхийг `T2S_ADMIN_DSN`-ээр
  шийддэг тул `T2S_ADMIN_DSN=postgresql://postgres@127.0.0.1:1/postgres` (хаалттай порт) болгосон. Ингэснээр `DB_OK=False`
  болж, санамсаргүй холболт байсан ч `localhost:5432` (өөр төслийн DB) биш хаалттай порт руу очно. Тестүүдэд «5432» огт алга.
  DB ашигладаг db-тэмдэггүй тестүүд `bot_dsn`-ийг monkeypatch хийдэг.
- Тушаал: `python -m pytest -ra -p no:cacheprovider --junitxml=…`. Тестүүд clone-д `src/mn_text2sql.egg-info/`-ээс өөр
  файл үлдээгээгүй.

### 1.2 Үр дүн

| Орчин | Суулгалт | Цуглуулсан | Давсан | Алгассан | Унасан | Алдаа | Хугацаа |
|---|---|---|---|---|---|---|---|
| A | `pip install -e .` (Хавсралт А) | — | — | — | — | `No module named pytest` | суулгалт 34 с |
| B | + `.[dev]` (pytest 9.2.0) | тасарсан | 0 | 3 | — | 2 (цуглуулга) | 14 с, rc 2 |
| B′ | B + `--continue-on-collection-errors` | 880 | 837 | 36 | 5 | 2 | 129 с |
| C1 | `.[dev,service]`, 1-р ажиллуулалт | 1 001 | 962 | 36 | 3 | 0 | 131 с |
| **C2** | `.[dev,service]`, 2-р ажиллуулалт | **1 001** | **965** | **36** | **0** | **0** | **136 с** (rc 0) |

Гол хувилбарууд: numpy 2.5.5, scipy 1.18.1, sqlglot 30.17.0, psycopg2-binary 2.9.13, fastapi 0.165.0, pydantic 2.14.4.
Ганц анхааруулга нь Starlette-ийн `httpx` deprecation.

**C2-т алгассан 36 тест:** 27 нь DB-ийн тест (test_agent 11, test_d3 7, test_db_end_to_end 4, test_refusal 3, test_reselect 2).
Энэ нь тайлангийн 27-той таарна. 3 нь `openpyxl` суугаагүйгээс. 3 нь git-д ороогүй гаралт шаарддаг
(test_ingest.py:333 `results/sensitivity`, :344 `results/` test run, test_synth_own.py:153 `build/synth_own`). 2 нь Windows-ийн
хязгаарлалт (symlink, FIFO). 1 нь нөхцөлт (test_executor_paths.py:246).

### 1.3 Унасан ба алдаатай тест бүрийн шалтгаан

| Тест | Орчин | Шалтгаан | Ангилал |
|---|---|---|---|
| tests/test_service_analyst.py, tests/test_service_analyst_next.py (цуглуулга) | B, B′ | `src/mn_text2sql/service/analyst.py:1044` нь `from pydantic import …`-ийг модулийн түвшинд импортлодог. pydantic зөвхөн `[service]`-ээр (fastapi-тай хамт) суудаг. Эдгээр 2 файлд `importorskip` алга | Тестийн бодит алдаа (хамаарлын зарлал ба skip-ийн зөрүү) |
| test_flow_limits.py::test_run_records_served_model_and_warns[False] | B′ | flow.py:861-ийн `from .analyst import build_extras` → pydantic | Мөн адил |
| test_ingest::test_metrics_mcnemar_p_keeps_full_precision; test_text_options_metrics::test_mcnemar_and_curve; test_thesis_bench::test_compare_report (B′-д + …multi_seed…) | B′, C1 | `ImportError: DLL load failed … An Application Control policy has blocked this file` (scipy `_gufuncs`, `_comb`, `_qhull`, `_bglu_dense`). Smart App Control эхний ачаалалд хориглосон, C2-т бүгд давсан | Орчин (энэ компьютер) |
| `results/`, `build/`, `data/` дутсанаас унасан тест | — | **0.** Эдгээр тест унахгүй, алгасагддаг | — |

**Хавсралт А хангалттай юу?** Үгүй. Тест ажиллуулахад дор хаяж `pip install -e ".[dev,service]"` хэрэгтэй (эсвэл
`pip install -r requirements.txt` + `pip install -e .`). README.md:122 нь pytest-ийг дурддаг ч суулгах тушаал заадаггүй.

### 1.4 Санал болгож буй засвар (.tex-д зөвхөн санал)

**А. Тестийн тоо**

```diff
--- report_diplom/Chapters/Ch5_System.tex:19
-Нэгжийн ба интеграцийн 509 тест (pytest) бий; PostgreSQL-гүй орчинд 482 нь давдаг, үлдсэн 27 нь PostgreSQL шаарддаг.
+Нэгжийн ба интеграцийн 1\,001 тест (pytest, 70 файл) бий; PostgreSQL-гүй орчинд 965 нь давж, 36 нь алгасагдана
+(27 нь PostgreSQL, 9 нь сонголттой багц, үйлдлийн систем эсвэл git-д ороогүй гаралт шаарддаг).
```

(Тоо нь HEAD 1b9634b-ийнх. Тайланг илгээхээс өмнө тест нэмэгдвэл `python -m pytest -q`-оор дахин тоолно.)

**Б. Орчин бэлтгэх**

```diff
--- report_diplom/Appendices/AppendixA.tex:10-16
-pip install -e .
+pip install -e ".[dev,service,embed]"   # тест, Studio, BGE-M3; GPU: requirements-gpu.txt
 export T2S_ADMIN_DSN=postgresql://postgres@localhost:55432/postgres
 t2s db-build            # схем + синтетик өгөгдөл (648 205 мөр), t2s view
 t2s testsuite-build     # 8 test-suite хуулбар
 t2s knowledge-check     # мэдлэгийн сан <-> DB-ийн нийцэл
-t2s index-build         # BM25 + BGE-M3 индекс
+t2s index-build         # BM25 + BGE-M3 индекс ([embed]-гүй бол зөвхөн BM25)
 t2s check-gold --testsuite  # dev + test gold SQL, 8 хуулбар дээр ч
+python -m pytest -q     # 1 001 тест; DB-гүй үед 27 нь алгасагдана
```

**В. Эцсийн дүнг гаргасан Kaggle үе шат**

```diff
--- report_diplom/Appendices/AppendixA.tex:45-46
 STAGE=t2s_inv   bash scripts/server/run_plan_l4.sh   # S1-S4 өгөгдөл, сургалт, T-2/T-4
+STAGE=d6eval    bash scripts/server/run_plan_l4.sh   # d5/d6 → M1s5, M1s6 (fresh, test)
+STAGE=d7        bash scripts/server/run_plan_l4.sh   # d7 QLoRA → M1s7e; fresh2: kaggle_overrides_d7f2.env
+STAGE=d8        bash scripts/server/run_plan_l4.sh   # d8 QLoRA → M1s8e; fresh3: kaggle_overrides_f3final_d8.env
+STAGE=mt2       bash scripts/server/run_plan_l4.sh   # MADLAD-400-3B M2 орчуулагч
 STAGE=web       bash scripts/server/run_plan_l4.sh   # Studio + загвар + tunnel
```

**Г. Гарал үүслийн хүснэгт (Хавсралт А-ийн төгсгөлд, AppendixA.tex:47-ийн дараа)**, мөн Ch5:199-ийн мөр

```diff
--- report_diplom/Appendices/AppendixA.tex:47
 \end{lstlisting}
+
+\textbf{Эцсийн дүнгийн гарал үүсэл} (run-ий meta, docs/WORKLOG.md):
+\begin{tabularx}{\textwidth}{lllX}
+\toprule
+Дүн & Kaggle хувилбар & Кодын багц (\tsql{code\_digest}) & Загвар \\
+\midrule
+test 55.0\% (M1ens) & V26 & text2sql v31 (tree \tsql{5429dc1c}) & d2 \\
+fresh 63.8\%, test 83.0\% & V39 & t2s-code-d6 v7 (\tsql{2fff1baa318c}) & d7, SHA256 \tsql{c1574aff…} \\
+fresh2 56.6\% & V42 & t2s-code-d6 v9 (\tsql{0b2325f94aaa}) & d7 \\
+fresh3 57.6\% & V51 & t2s-code-d6 v16 (\tsql{b6901cc5520f}) & d8, SHA256 \tsql{29aad77f…} \\
+\bottomrule
+\end{tabularx}
--- report_diplom/Chapters/Ch5_System.tex:199
-Давтагдах байдал & Run бүрт үнэлгээний сан, DB, prompt, тохиргооны hash; ижил \tsql{t2s eval} команд \\
+Давтагдах байдал & Run бүрт үнэлгээний сан, DB, prompt, тохиргоо, кодын hash; adapter-ийн SHA256; ижил \tsql{t2s eval} команд \\
```

**Д. Код ба тохиргоо (.tex биш; хамгаалалтын дараа хийж болно)**

```diff
--- tests/test_service_analyst.py:6-8   (test_service_analyst_next.py:7-10 ч мөн адил)
 import pytest
 
+pytest.importorskip("pydantic")   # [service] extra-гүй орчинд цуглуулга тасрахгүй
 from mn_text2sql.service import analyst as A
--- pyproject.toml:25,42
-service = ["fastapi>=0.110", "uvicorn>=0.29", "cryptography>=42"]
+service = ["fastapi>=0.110", "uvicorn>=0.29", "cryptography>=42", "openpyxl>=3.1"]
-    "db: PostgreSQL шаардлагатай тест (T2S_TEST_DSN орчны хувьсагч)",
+    "db: PostgreSQL шаардлагатай тест (T2S_ADMIN_DSN-ээр холбогдох DB; tests/conftest.py)",
--- .gitignore:8
 adapters/
+*.egg-info/
```

## 2. Artifact-уудын бүртгэл ба HF нөөцлөлийн төлөвлөгөө

### 2.1 Эцсийн artifact хаана байна

| Artifact | Ашигласан дүн | Байршил (WORKLOG) | Локалд | Хэмжээ | Бүртгэсэн хэш |
|---|---|---|---|---|---|
| Arctic-Text2SQL-R1-7B (суурь) | бүх run | HF `Snowflake/Arctic-Text2SQL-R1-7B` (нийтийн), `main` = `2d73facaf7e1…` | — | ~15 GB | HF commit (meta-ийн эхний 19 run-д) |
| LoRA **d2** | E, I, M1a, M1ens (test 55.0%) | Kaggle dataset `t2s-adapter-d2` (16 × 9.5 MB `t2s_adapter_d2.zip.partNN` + `SHA256.txt`; :118); Modal volume `t2s-work:/inputs/d2` (:1283) | алга | ≈152 MB | SHA256.txt (Kaggle) |
| LoRA **d5** (эцсийн), **d6** (checkpoint-100) | M1s5, M1s6; d7/d8-ийн гинжийн суурь | `t2s-adapter-d5d6` (33 хэсэг + `SHA256_d5d6.txt`, fp16; :1419) | алга | ≈314 MB | SHA256_d5d6.txt |
| LoRA **d7** | M1s7e_v3f: fresh 63.8, test 83.0, fresh2 56.6 | `adapters_out/d7__arctic-r1-7b`: `t2s-v8-output` v5 (= V37 Output), v6; notebook Output V50, V55 (:1469, :1726, :2044) | алга | 323 MB (:1469) | `adapter_model.safetensors` sha256 `c1574aff…bbca03e8` (config/kaggle_overrides*.env) |
| LoRA **d8** | M1s8e_v3f: fresh3 57.6, M2s8e | `adapters_out/d8__arctic-r1-7b`: `t2s-v8-output` v6 (= V49 Output), Output V50, V55 (:1761–1776) | алга | ≈323 MB (d7-той ижил r = 32 жор, тооцоо) | sha256 `29aad77f…f4bb` |
| LoRA C1–C3 (нэмэлт) | tab:bc-group | `t2s-adapters` v7 (47 × 9.5 MB; :96); Modal `t2s-work:adapters` | алга | ≈446 MB | — |
| MADLAD-400-3B **M1** (`mt/madlad_m1`) | бүх M1* run | V16-д сургасан; `t2s-v8-output` v2 (V19), v4 (V26 Output) (:732, :1250) | алга (зөвхөн `build/translations` кэш) | ШАЛГААГҮЙ | **бүртгэгдээгүй** (translation meta-д зөвхөн `/kaggle/working/mt/madlad_m1` зам) |
| MADLAD-400-3B **M2** (`mt/madlad_m2`) | M2s8e (тайланд ороогүй) | V53 Output → `t2s-v8-output` v7 (mt/ 396.7 MB; :2046) | алга | ≤ 396.7 MB | бүртгэгдээгүй |
| Reranker `rr_bge_ft` (нэмэлт) | M1rr (M1ens-ийн гишүүн) | `t2s-v8-output` v4 (V26 Output), V33 Output 2.6 GB (:1299) | сонголтын кэш `build/rerank/*.json` (4 файл) бий, жин алга | ШАЛГААГҮЙ | — |
| Кодын багц | бүх run | Kaggle `text2sql` v8–v34, `t2s-code-d6` v1–v20 | зөвхөн v19 = `C:\Users\user\Downloads\archive.zip` (sha256 `49f9f427…`) ба v20 = өмнөх сессийн scratchpad `…\8ffd3699-…\scratchpad\up26_out\t2s_code.zip` (`99a52667…`, Temp, түр) | ~9 MB/хувилбар | — |
| Run-ий гаралт | бүх дүн | notebook Output бүрийн `t2s_results.zip` | `results/` 174 MB; `Downloads\t2s_results.zip` (V55, 41.9 MB, sha256 `a1d1281b…`); өмнөх сессийн scratchpad `v55dl` (246 MB, Temp) | | — |
| `data/` (MT v0/v2/v3, t2s_inv, thesis) | §3.3, M1/M2 сургалт, 08-human-check (`human_review.html`) | кодын багц | **репод алга.** Зөвхөн `Downloads\archive.zip` дотор (20.7 MB) | 20.7 MB | `MANIFEST.json` |
| Сургалтын өгөгдөл | d3, d7, d8 | `t2s-train-d3` (SHA256 82829e18…; :342); `t2s-v8-output` (d7_train, d8_train) | `build/train_q7`, `train_q8`, `build/d7`, `build/d8` (d8 SFT 13.8 MB, `INPUT_SHA` 3da8ac31…) | | бий |

**Эцсийн дүнг гаргасан Kaggle notebook хувилбар** (кодын dataset): V26 — M1 гэр бүлийн test (text2sql v31); V39 — M1s7e
fresh/test (t2s-code-d6 v7); V42 — fresh2 (v9); V49/V50 — d8 SFT ба fresh/test (v14/v15); V51 — fresh3 (v16); V53 — M2
сургалт; V55 — M2s8e fresh/test (v19). WORKLOG-ийн commit хийгдээгүй бичлэгийн дагуу V56 (fresh4, M2s8e; v20) 11-26-нд
эхэлсэн. Түүний гаралт `results/runs`-д алга. Дуусмагц нөөцөд нэмнэ. Vast A100 үеийн гаралт аль хэдийн алдагдсан (ledger §4.1(а)).

### 2.2 Эрсдэл

Kaggle-ийн бүртгэлд нэвтрэх эрх алдагдах, эсвэл dataset устах тохиолдолд d2–d8 ба M1/M2-ыг сэргээх боломжгүй болно. Modal-ын
кредит дууссан (WORKLOG:1396) тул `t2s-work` volume ч найдваргүй. Энэ зөөврийн компьютер гэмтвэл `results/` ба `data/` алдагдана
(GitHub-д байхгүй). Өмнөх сессүүдийн scratchpad (up13, up22, v42, v51) аль хэдийн устсан.

### 2.3 Хувийн HF repo-д нөөцлөх төлөвлөгөө (`hf` CLI) — **ЭЗЭМШИГЧИЙН ЗӨВШӨӨРЛИЙГ ХҮЛЭЭЖ БАЙНА**

> claude_check.md-ийн 5-р дүрмийн дагуу би HF-д нэвтрээгүй, repo үүсгээгүй, юу ч байршуулаагүй. Доорх тушаалуудыг эзэмшигч
> өөрөө, батласны дараа ажиллуулна. `<hf-user>` ба `<kaggle-user>` нь орлуулга.

**Repo-ийн бүтэц** (хоёулаа private):

```
<hf-user>/t2s-thesis-adapters        (type: model, private)
  README.md            суурь загвар + revision, гинж d2→d5→d6→d7(→d8), SHA256, лиценз
  SHA256SUMS
  arctic-r1-7b/{d2,d5,d6,d7,d8}/{adapter_config.json,adapter_model.safetensors}
  arctic-r1-7b/{c1,c2,c3}/…           (сонголттой)
  madlad400-3b-mt/{m1,m2}/…           (+ t2s_meta.json)
<hf-user>/t2s-thesis-artifacts       (type: dataset, private)
  README.md, SHA256SUMS, MANIFEST.md  (дүн → Kaggle V → кодын багц → code_digest → adapter SHA256; §1.4 Г)
  results/runs/{dev,test,fresh}/**                     бүгд
  results/runs/{fresh2,fresh3}/*/*.{summary,meta}.json  зөвхөн нэгтгэл, JSONL-гүй
  results/{REPORT.md,REPORT.json,db_revoke_check.json,g1_currency.json}
  build/**              (*fresh2*, *fresh3*, *fresh4* хассан)
  data/**               (archive.zip-ээс, evalset-гүй)
  code/t2s-code-d6_v{07,09,16,19}.zip  (evalset/fresh2–4-ийг хасаж дахин багцалсан)
```

**Тушаалууд** (Git Bash; staging хавтас нь репоос гадуур байна):

```bash
# 0) CLI (тусдаа venv)
python -m venv ~/hfenv && ~/hfenv/Scripts/python -m pip install -U huggingface_hub   # `hf` командыг өгнө
export PATH=~/hfenv/Scripts:$PATH

# 1) Kaggle-ээс татах (эзэмшигч; ~/.kaggle/kaggle.json хэрэгтэй)
kaggle datasets download <kaggle-user>/t2s-adapter-d2   -p dl/d2   --unzip
kaggle datasets download <kaggle-user>/t2s-adapter-d5d6 -p dl/d5d6 --unzip
kaggle datasets download <kaggle-user>/t2s-v8-output    -p dl/v8out_latest --unzip   # одоогийн хамгийн сүүлийн = v7 (mt/madlad_m2)
#   v4 (mt/madlad_m1), v6 (adapters_out/d7, d8)-ыг Kaggle UI-аас (Data → Versions → Download), эсвэл notebook Output V55-аас.
(cd dl/d2   && cat t2s_adapter_d2.zip.part*   > d2.zip   && echo "$(cut -d' ' -f1 SHA256.txt)  d2.zip"        | sha256sum -c)
(cd dl/d5d6 && cat t2s_adapter_d5d6.zip.part* > d5d6.zip && echo "$(cut -d' ' -f1 SHA256_d5d6.txt)  d5d6.zip" | sha256sum -c)
echo "c1574aff0a0991b29b69ea558d5c5660395268ad5128248810532151bbca03e8  <d7>/adapter_model.safetensors" | sha256sum -c
echo "29aad77f4a96583db6fb2d16c11dbf01fe51fee71d1c251fc0de91c74c10f4bb  <d8>/adapter_model.safetensors" | sha256sum -c

# 2) Staging
REPO=/c/Users/user/Desktop/claude/text2sql-new; ST=~/t2s_backup
mkdir -p $ST/adapters $ST/artifacts/code
cp -r $REPO/results $ST/artifacts/results
find $ST/artifacts/results/runs/fresh2 $ST/artifacts/results/runs/fresh3 -name '*.jsonl' -delete
cp -r $REPO/build $ST/artifacts/build
find $ST/artifacts/build \( -name '*fresh2*' -o -name '*fresh3*' -o -name '*fresh4*' \) -delete
python -I -c "import zipfile,sys; z=zipfile.ZipFile(sys.argv[1]); [z.extract(m, sys.argv[2]) for m in z.namelist() if m.startswith('data/') and '..' not in m]" "C:/Users/user/Downloads/archive.zip" "$ST/artifacts"
#   кодын багц бүрээс битүүмжилсэн санг хасах:
python -I -c "import zipfile,sys; s,d=sys.argv[1:3]; zi=zipfile.ZipFile(s); zo=zipfile.ZipFile(d,'w',zipfile.ZIP_DEFLATED); [zo.writestr(i, zi.read(i)) for i in zi.infolist() if not i.filename.startswith(('evalset/fresh2','evalset/fresh3','evalset/fresh4','results/runs/fresh2','results/runs/fresh3'))]; zo.close()" src.zip $ST/artifacts/code/t2s-code-d6_v19.zip
#   adapter-уудыг $ST/adapters/arctic-r1-7b/<d>/ ба madlad400-3b-mt/<m>/ руу хуулна
(cd $ST/adapters && find . -type f ! -name SHA256SUMS -exec sha256sum {} + > SHA256SUMS)
(cd $ST/artifacts && find . -type f ! -name SHA256SUMS -exec sha256sum {} + > SHA256SUMS)
find $ST -type f | grep -Ei 'fresh[234]' | grep -Ev '\.(summary|meta)\.json$'   # ХООСОН байх ёстой
grep -rIl -E 'hf_[A-Za-z0-9]{20,}|"key" *:|KAGGLE_KEY|BEGIN (RSA|OPENSSH) PRIVATE' $ST   # ХООСОН байх ёстой

# 3) Repo үүсгэх ба байршуулах (эзэмшигч батласны дараа)
hf auth login                 # write эрхтэй token; токеныг файл ба репод бичихгүй
hf auth whoami
hf repos create <hf-user>/t2s-thesis-adapters  --type model   --private
hf repos create <hf-user>/t2s-thesis-artifacts --type dataset --private
hf upload <hf-user>/t2s-thesis-adapters  $ST/adapters  . --type model \
  --commit-message "Pre-defense backup: Arctic LoRA d2,d5-d8; MADLAD M1/M2"
hf upload <hf-user>/t2s-thesis-artifacts $ST/artifacts . --type dataset \
  --exclude "results/runs/fresh2/*/*.jsonl" --exclude "results/runs/fresh3/*/*.jsonl" \
  --exclude "*fresh4*" --exclude "evalset/*" --exclude "*.env" --exclude "*kaggle.json" \
  --commit-message "Pre-defense backup: results (sealed JSONL excluded), build, data, code"
hf repos tag create <hf-user>/t2s-thesis-adapters  predefense-2026-12 --type model
hf repos tag create <hf-user>/t2s-thesis-artifacts predefense-2026-12 --type dataset

# 4) Шалгах
hf models info   <hf-user>/t2s-thesis-adapters      # private: true байх ёстой
hf datasets info <hf-user>/t2s-thesis-artifacts
hf download <hf-user>/t2s-thesis-adapters --type model --local-dir verify/adapters
(cd verify/adapters && sha256sum -c SHA256SUMS)     # бүгд OK
hf cache verify <hf-user>/t2s-thesis-adapters --type model --local-dir verify/adapters --fail-on-missing-files
hf download <hf-user>/t2s-thesis-artifacts --type dataset --local-dir verify/artifacts && (cd verify/artifacts && sha256sum -c SHA256SUMS)
```

### 2.4 Нөөцөд оруулахгүй зүйл

- **Нууц:** `~/.kaggle/kaggle.json`, `~/.modal.toml`, HF token, `config/kaggle_overrides*.env`-ээс бусад `.env*` ба `*.env`,
  `*.pem`, `*.key`, `.netrc`, `id_*`, `.claude/settings.local.json`. scripts/notebook/pack_code.py-ийн хасах жагсаалт энэтэй
  ижил. `config/default.yaml`-ийн `bot_password` нь зөвхөн локалд зориулсан анхдагч утга.
- **Битүүмжилсэн сан:** `evalset/fresh2.jsonl`, `fresh3.jsonl`, `fresh4.jsonl`; `results/runs/fresh2|fresh3/*/*.jsonl`;
  `build/translations/*fresh2*`, `*fresh3*`; `Downloads\archive.zip` ба Kaggle-ийн кодын багцуудыг **хасахгүйгээр хэзээ ч
  байршуулахгүй** (дотор нь evalset/fresh2–4 байгаа). Git repo-г ч бүхэлд нь (bundle хэлбэрээр) оруулахгүй, учир нь түүхэнд нь
  fresh2–4 бий. `build/translations/m1_madlad_improved.jsonl`-д fresh2/3/4-ийн мөр байгаа эсэхийг эзэмшигч ID-аар (зөвхөн тоо
  хэвлэж) шалгана. Миний тооцоолсон sha1 `00acb0a4e6e1` нь fresh/test run-уудын meta-тай таарч байгаа тул байхгүй байх магадлалтай.
- Сонголт: fresh2/fresh3-ийн JSONL нь гол дүнгийн нотолгоо. Тэдгээрийг хадгалах шаардлагатай бол зөвхөн шифрлэсэн архив
  (`tar czf - … | gpg --symmetric --cipher-algo AES256 > sealed.tgz.gpg`) хэлбэрээр байршуулна. Нууц үгийг HF-ээс гадуур
  хадгална. Шийдвэрийг эзэмшигч гаргана.
- Merged16 бүтэн загвар (~15 GB тус бүр) шаардлагагүй, учир нь `scripts/notebook/merge_lora.py`-аар дахин үүсгэж болно.

### 2.5 Хэмжээний тооцоо

Adapter: d2 0.15 + d5/d6 0.31 + d7 0.32 + d8 ≈0.32 + MADLAD M1/M2 ≤0.4 ≈ **1.5 GB** (C1–C3 нэмбэл +0.45 GB).
Artifact: results ≈163 MB (174 MB − битүүмжилсэн JSONL 10.9 MB) + build 72 MB + data 21 MB + кодын 4 багц ≈36 MB ≈ **0.3 GB**.
Нийт ≈ **1.8 GB** (C1–C3-тай ≈2.3 GB). Reranker нэмбэл үүн дээр хэдэн GB нэмэгдэнэ (ШАЛГААГҮЙ). HF-ийн хувийн хадгалах
сангийн квотыг эзэмшигч өөрийн бүртгэлээс шалгана.

## 3. Run-ий meta-ийн бүрэн байдал

### 3.1 Талбарын хамрах хүрээ (meta-тай 119 JSONL; нийт 122)

| Талбар | Байгаа | Үнэмшилтэй эсэх / тэмдэглэл |
|---|---|---|
| seed / options.seeds | 119/119 | E2 гэр бүл `[1,2,3]` боловч зөвхөн s1 ажилласан (ledger E-17) |
| opts_hash | 119/119 | Үүсгэсэн run эх run-ийнхаа hash-ийг өвлөдөг. Шинэ сонголт (rules v3, vote_filter) зөвхөн summary-д бичигддэг |
| eval_set (version, sha1, files) | 119/119 | Split бүрт тогтмол. dev `686327b3e398`, test `b5a17ff3f0bb`, fresh `6ed36dc13629` нь одоогийн файлтай таарсан ✅ (дахин тооцоолсон). fresh2 `803b930f71fa`, fresh3 `09ffa63f28c1` — битүүмжилсэн тул тооцоолоогүй |
| code_version.commit | **0/119** | Kaggle дээр `.git` байхгүй тул бүгд `null` |
| code_version.tree_sha1 | 119/119 | 19 өөр утга. Мөрийн төгсгөлд (CRLF) мэдрэг (runner.py:79–84). Аль ч commit-тай таарахгүй |
| code_digest | 32/119 | 10-31 21:15 UTC-ээс (dev/M1ip) эхэлсэн. 6 өөр утга. Commit-тай таарахгүй (§3.3) |
| adapter / served_model | 119/119 | served_identity (файлын хэмжээ + sha1) 32/119. ~4.9 GB-ийн shard-уудын sha1 `null` (зөвхөн сүүлийн shard hash-лагдсан) |
| translation_cache (нэр / sha1) | 87/87 / **32/87** | Локал `m1_madlad_improved.jsonl` sha1 `00acb0a4e6e1` = M1s5…M1s8e-ийн meta ✅; `m2` `f0eb9763653a` ✅; `lex2` ✅. M1afx-ийн үеийн `3055f8…` ба M1a/M1ens-ийн (sha1-гүй) кэш локалд алга. fresh2/fresh3-ийн `67d2552dac4a` / `1a84d02050ba` нь сесс дотор нэгтгэсэн файл бөгөөд хадгалагдаагүй |
| db_snapshot.fingerprint | 119/119 | Бүгд `bb77ad6a41` |
| prompt_version | 119/119 | 4 утга (`5d8d8535fa` → `ca013741f5` → `1456a34e2b` → `49ff32b1b6`) |
| model_revision | 119/119 | Commit-оор pin хийсэн нь 19 (10-17 16:22 UTC хүртэл). `main` 100. HF API-ийн дагуу `main` = `2d73facaf…` (2025-05-29-өөс хойш) тул жин ижил. MADLAD-ийн revision translation meta-д огт бичигдээгүй (`main` = `fa184c67…`, 2023-11-27) |
| vllm_args | 119/119 | **Бүгд models.yaml-ийн анхдагч `--dtype bfloat16`.** 48 run-д `serving.vllm_args_effective` = `--dtype half --tensor-parallel-size 2` (T4) |
| serving (effective args, GPU, vLLM) | 48/119 | 10-31 11:39 UTC-ээс (test/M1ks) эхэлсэн. Бүгд 2× Tesla T4, vLLM 0.32.0 (сүүлийнх) |
| started / finished / wall_seconds | 119 / 119 / 114 | dev/A1 ×4 ба dev/A6 mn: wall 0, started = finished (хоосон resume, олдвор #10) |
| derived_from | meta-д 70, summary-д 71 | E3c нь зөвхөн summary-д (meta алга). Reselect алхмын код ба огноо бичигдээгүй |
| sessions[] | 32/119 | Бүгд нэг сесстэй, `records_written` = n ✅ |
| Meta-гүй | 3 | fresh/M1a (0 байт), test/E3c (derive-abstain), test/H4 (зөвхөн `__t4`, summary ч алга) |

### 3.2 Бүлгээр харсан дутагдал

| Бүлэг (run) | Огноо | Дутагдал |
|---|---|---|
| A1, A6, A7, C1–C3 (dev, 14 файл) | 10-16 – 10-17 | digest, serving, кэш алга. A1 ×4 ба A6 mn-ийн хугацаа 0. Revision pin хийгдсэн ✅ |
| E2, E4, E4f, M1ensE2* (dev, test) | 10-17 – 10-18 | GPU/dtype алга (ledger E-14). test/E3c meta-гүй |
| I3, I3r, I3t, I3tr* (dev, test) | 10-18 – 10-19 | digest, GPU, орчуулгын кэшийн sha1 (`qwen3.5-9b.fix`) алга |
| M1 гэр бүл (dev; test-ийн M1a, M1r, M1*_fx/_rs/_tzn) | 10-26 – 10-31 | digest ба кэшийн sha1 алга, ихэнхэд serving алга. test-ийн M1ks, M1g8, M1m, M1rr, M1ens* нь serving-тэй |
| V27 dev (M1afx, M1fs, M1ip, M1lx, M1rt, M1vf) | 10-31 – 11-01 | Бүрэн (digest, served_identity, кэшийн sha1, serving). Зөвхөн `vllm_args` буруу |
| d5–d8, M2 (fresh, test, fresh2, fresh3; 32 файл) | 11-07 – 11-25 | Бүрэн. `vllm_args` буруу шошготой. `*_v3`/`*_v3f`-д reselect алхмын гарал үүсэл алга |

### 3.3 Код ↔ git (дахин тооцоолсон)

`code_digest`-ийг runner.py-ийн логикоор дахин хэрэгжүүлсэн. HEAD дээр жинхэнэ функцтэй харьцуулахад яг таарсан
(`f3e8e39e2389`). Commit бүр: 2224717 `fac52d1b9f82` · af8066c `c3126987be56` · 7c1740c…3f585ed `8075b27c14bc` ·
1b9634b `f3e8e39e2389`. Run-уудын meta-д: `1227f504bd75`, `f36d8c0d4d71`, `2fff1baa318c`, `0b2325f94aaa`, `b6901cc5520f`,
`f83ecb073c82`. **Нэг нь ч таарахгүй.** Kaggle-ийн кодын багц v19 (`Downloads\archive.zip`) ба v20 (up26)-ийн digest нь
`f3e8e39e2389` (= HEAD). Гэтэл тэр кодоор ажилласан V55 (M2s8e) run-ийн meta-д `f83ecb073c82` гэж бичигдсэн. Шалтгааныг
тогтоож чадаагүй (ШАЛГААГҮЙ): config/knowledge-г хасах зэрэг 5 хувилбараар тооцоолоход нэг нь ч таарсангүй.
`tree_sha1` (19 утга) ч commit-уудын `740ff92b…`, `2239b4c3…`, `fa1e0037…`, `209778cf…`-тэй таарахгүй.

### 3.4 Тайлангийн эцсийн дүн бүрийг мөшгих боломж

| Дүн | Run | Код | Өгөгдөл | Тохиргоо / загвар | Дүгнэлт |
|---|---|---|---|---|---|
| fresh2 56.6% (172/304) | fresh2/M1s7e_v3f | digest `0b2325f94aaa` → t2s-code-d6 v9 (WORKLOG:1597, зөвхөн Kaggle) | eval sha1 `803b930f71fa` (WORKLOG:1606-тай ижил); кэш `67d2552dac4a` (хадгалагдаагүй) | d7 (served_identity), opts `71cdf9c8`, rules v3 (summary) | **Хэсэгчлэн:** Kaggle v9 ба d7-оос хамаарна |
| fresh3 57.6% (175/304) | fresh3/M1s8e_v3f | `b6901cc5520f` = V50-ийн fresh/test-тэй ижил код; t2s-code-d6 v16 | `09ffa63f28c1`; кэш `1a84d02050ba` | d8 sha256 `29aad77f…`-ийг F3_FINAL заавал шалгадаг | **Хамгийн сайн мөшгигддөг**, гэхдээ Kaggle-аас хамаарна |
| test 55.0% (M1ens, урьдчилан бүртгэсэн) | test/M1ens = M1rr + M1ks, M1a, M1g8, M1m | digest алга; tree `5429dc1c` (M1a: `f4ab4815`) → text2sql v31 (V26) | `b5a17ff3` ✅; кэшийн sha1 алга, локал кэш тэр үеэс хойш өөрчлөгдсөн | d2 (SHA256.txt Kaggle-д); M1a-д serving алга | **Сул:** код ба орчуулгын кэшийг hash-аар тодорхойлох боломжгүй |
| fresh 63.8%, test 83.0%, нийлбэр 70.2% | {fresh,test}/M1s7e_v3f | `2fff1baa318c` → t2s-code-d6 v7 (V39) | ✅; кэш `00acb0a4e6e1` = локал файл ✅ | d7 `c1574aff…` | **Сайн** (код ба adapter Kaggle-д) |
| dev суурь A7 2.3% / A1 1.3% | dev/A7, dev/A1 | tree `257538e4`, digest алга | `686327b3` ✅ | revision pin хийгдсэн ✅; A1-ийн хугацаа 0 | Хэсэгчлэн |
| test E2 / E4 / E3c (38.5 / 45.0 / 46.5%) | test/E2, E4, E3c | tree `501b8806` | ✅ | d2; GPU бичигдээгүй; E3c meta-гүй (E2-оос дахин гаргаж болно, ledger E-16) | Хэсэгчлэн |

**Нэгдсэн дүгнэлт:** Гол дүн бүр тодорхой run файлтай, түүний eval set, DB, prompt, тохиргооны hash-тай холбогддог. Харин
кодыг **зөвхөн** WORKLOG → Kaggle-ийн кодын багцын хувилбараар, загварыг Kaggle-ийн adapter-аар мөшгинө. Тиймээс §2.3-ын
нөөцлөлгүйгээр гуравдагч этгээд дүнг кодоос дахин гаргах боломжгүй. Битүүмжилсэн сангийн бүрэн бүтэн байдлыг эзэмшигч хэш
хэвлэж шалгаж болно. Жишээ нь `python -I -c "import hashlib;print(hashlib.sha1(open('evalset/fresh2.jsonl','rb').read()).hexdigest()[:12])"`
гэж ажиллуулахад `803b930f71fa` гарах ёстой, fresh3-д `09ffa63f28c1`.

## Шалгаж чадаагүй

- **Kaggle dataset ба Output-ын агуулга, хэмжээ** (d8, MADLAD M1/M2, reranker). Нэвтрээгүй, татаагүй; хэмжээг WORKLOG-оос эсвэл
  тооцоогоор гаргасан. MADLAD adapter-ийн хэш хаана ч бүртгэгдээгүй.
- **GitHub repo нийтэд харагдах эсэх.** Нууцлалын дүрмийн улмаас хэрэглэгчийн нэрийг гадны API руу илгээгээгүй. GitHub MCP ч
  холбогдоогүй.
- **fresh2/fresh3-ийн eval set болон орчуулгын кэшийн hash.** Битүүмжилсэн тул файлыг нээгээгүй.
- **V55-ын `code_digest` (`f83ecb073c82`) яагаад кодын багцын digest-ээс ялгаатай вэ.**
- **27 DB тест ба Хавсралт А-ийн DB тушаалууд** (`db-build`, `index-build`, `check-gold`…). Дүрэм 6-ийн дагуу ажиллуулаагүй, зөвхөн
  кодыг уншиж шалгасан. Linux дээр (symlink/FIFO-ийн 2 тест) ажиллуулаагүй.
- **V56/V57 (fresh4)-ийн гаралт** локалд алга.
- **HF-ийн хувийн хадгалах сангийн квот.**

*Туслах файл (scratchpad\p1_05\): `pytest_*.log`, `junit_*.xml`, `freeze_dev_service.txt`, `meta_scan.json`, `meta_table.txt`,
`tools/scan_meta.py`, `tools/digests.py`.*
