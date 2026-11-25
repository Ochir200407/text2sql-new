# V3 — орчуулагчийн (M2) сургалтын хос: M1-ийн алддаг үзэгдлүүд

Зорилго: MADLAD M1 орчуулагч санхүүгийн асуултын **утгыг өөрчилдөг** газруудад сургах шинэ монгол → англи хос бичих.
Шалгалтаар M1 нь асуултын ~16%-д алдаа гаргасан, ~8%-д SQL-ийг өөрчлөх хэмжээний (утга солигдсон). Доорх үзэгдлүүд хамгийн
олон давтагдсан. Англи тал нь дараа нь Text2SQL загварын оролт болно → **утга яг, ялгаа тод** байх нь хамгийн чухал.

## 1. Юу уншиж болох, юу болохгүй

Уншиж болно: энэ заавар, `docs/mt_authoring/BRIEF.md` (асуултын хэв маяг, register R1–R5, `terms`, `entities` талбар — **бүгд
хүчинтэй**), `docs/mt_authoring/BRIEF_D5.md` (`pair` талбар, минимал хосын санаа), `knowledge/semantic_model.yaml`,
`knowledge/glossary.yaml`, `knowledge/glossary_plus.yaml`, `knowledge/translation_terms.yaml`, `data/mt/v0/terms.jsonl`
(`curated` > `schema_label`; `code_derived`-ийг ашиглахгүй), `data/mt/v0/entities.json`.
**Уншиж БОЛОХГҮЙ:** `evalset/`, `data/thesis/`, `results/`, `build/`, `knowledge/examples*.jsonl`, `data/mt/v1*/`, `data/mt/v2*/`,
энэ гурван BRIEF-ээс бусад `docs/`, `.env` файл, `scripts/server/env.sh`. Интернэт ашиглахгүй. Дэд агент бүү эхлүүл.
Файлыг **Write tool**-оор бич (UTF-8; heredoc-д кирилл бүү бич).

## 2. Гаралт

`data/mt/v3_drafts/v3_<бүлэг>.jsonl` (бүлгийг даалгавар дээр заана). Мөр бүр `BRIEF.md` §2-ийн схемтэй **яг ижил** + 2 талбар:

```json
{"id": "MT-v3a-001", "domain": "loans", "register": "R2", "trap": "term", "pair": "v3a-p001",
 "mn": "Эрсдэлийн ангиллаар муу ангилалд орсон зээлийн үлдэгдэл хэд вэ?",
 "en": "What is the outstanding balance of loans classified as loss?",
 "terms": ["муу ангилал=loss (risk class)", "үлдэгдэл=outstanding balance"], "entities": [], "notes": ""}
```

- `id`: `MT-v3<бүлэг>-001…`. `trap`: доорх кодын нэг. `pair`: минимал хосын мөрүүд ижил `pair`-тэй (2–3 мөр); хосгүй мөрөнд `""`.
- **Мөрийн ≥ 50% минимал хос** байна: нэг үг/дагавар/хэллэгээр л ялгаатай, харин англи (тиймээс SQL) нь ялгаатай.
- 8 домэйн бүгд, register R1/R2/R4-ийг голчлон (R3, R5 цөөн), тоо/огноо ≥ 30%, entity ≥ 10% (`entities.json`-ийн утгаар).
- Англи нь аналитикийн каноник хэв маягтай («How many …», «What is …», «Show …», «List …»), монголд байгаа нарийн ширийнийг
  (статус, үгүйсгэл, «тус бүр», «нэг мөрөнд», «тэнцвэл бүгд» г.м.) **тодорхой** илэрхийлнэ, монголд байхгүйг нэмэхгүй.

## 3. Үзэгдлүүд (`trap`) ба бүлэг

Жишээнүүд нь чиглүүлэх зорилготой — яг хуулахгүй, өөрийн асуултыг бич.

### Бүлэг a — нэр томьёо ба үгчилсэн утга (`term`, `literal`)

| trap | Юуг ялгах | Чиглүүлэх жишээ (mn → en) |
|---|---|---|
| `term` | олон утгатай банкны үг | багц: «идэвхтэй багц» → active portfolio · «гүйлгээний багц / batch» → batch; хасалт: «барьцааны хасалт» → collateral haircut · «цалингаас хасалт» → payroll deduction · «данснаас хасах» → write off; буцаалт → reversal (дэвтэр) / refund (төлбөр); чөлөөлөх: «торгуулиас чөлөөлөх» → waive the penalty · «барьцаа чөлөөлөх» → release the collateral; хаалтын төлбөр → payoff amount; хуваарилагдаагүй → unallocated; |
| `term` | ангилал ба зэрэглэл | эрсдэлийн ангилал: хэвийн → standard, хугацаа хэтэрсэн → past due (special mention), хэвийн бус → substandard, эргэлзээтэй → doubtful, муу → loss; «скорингийн зэрэглэл» → scoring grade (≠ risk class) |
| `term` | данс, байгууллага | өр төлбөрийн данс → liability account · хөрөнгийн данс → asset account; ББСБ → NBFI (non-bank financial institution) |
| `term` | хязгаар, дундаж | «зөвшөөрөгдөх дээд дүн» → maximum allowed amount · «дээд хязгаар» → limit (≠ rate); «энгийн дундаж» → simple average · «жигнэсэн дундаж» → weighted average; «шинээр олгосон» → newly disbursed; «хугацаандаа төлсөн» → paid on time |
| `literal` | «…» доторх утга, хаалтан тодорхойлолт | «Идэвхтэй» төлөвтэй → with status «Идэвхтэй» (монгол утгыг **хэвээр нь**, орос/украин болгохгүй); «чанаргүй (эргэлзээтэй, муу)» → non-performing (doubtful and loss) — хаалтан доторхыг **орхихгүй** |

### Бүлэг b — төлөв, үгүйсгэл, хугацаа (`status`, `negation`, `time`)

| trap | Юуг ялгах | Чиглүүлэх жишээ |
|---|---|---|
| `status` | ажилтан, хүсэлт, зээл, хадгаламжийн төлөв | ажиллаж байгаа / ажлаас гарсан / **ажлаас гараагүй** (= still employed, ≠ unemployed) / чөлөөтэй (= on leave, ≠ vacant) / тэтгэвэрт гарсан; хүлээгдэж буй → pending; шийдвэрлэгдээгүй → undecided; хугацаа нь дууссан → matured (≠ maturing); хаагдсан → closed |
| `negation` | төлөх хугацаа болсон / **болоогүй** / өнгөрсөн; хэтрэлтгүй болсон → no longer past due; төлөөгүй / бүрэн төлөөгүй; барьцаагүй; гүйлгээ хийгээгүй |
| `status` | тодотголын байрлал | «идэвхтэй багцын зээлийн дундаж хүү» (тодотгол зээлд) vs «идэвхтэй харилцагчийн зээл» vs «идэвхтэй зээлтэй харилцагч» |
| `time` | хугацааны илэрхийлэл | «2025-01-01-ээс хойш» → since 1 January 2025 (inclusive) · «-аас өмнө» → before · «хүртэл» → up to/until; «6-р сарын хуулгаар» → according to the June statement (≠ June quarter); бямба, ням → Saturday, Sunday (гарагийг **зөв**); «үе» → period (≠ generation); «өмнөх оны мөн үе» → same period last year; «оны эхнээс» → year to date |

### Бүлэг c — гаралтын хэлбэр, тоо/дүн, эрэмбэ, нэгтгэл (`shape`, `quantity`, `rank`, `aggregate`)

| trap | Юуг ялгах | Чиглүүлэх жишээ |
|---|---|---|
| `shape` | «-аар» = бүлэглэх vs суурь/нэгж/эх сурвалж | «төлвөөр нь тоол» → count by status (бүлэглэх) · «ерөнхий дэвтрээр» → according to the general ledger · «хоногоор» → in days · «төгрөгөөр» → in MNT · «дүнгээр нь эрэмбэл» → order by amount |
| `shape` | «тус бүр», «бүрээр», «нэг мөрөнд», «зэрэгцүүлэн», «тусад нь», «багана болгон» | «салбар тус бүрийн» → for each branch; «нийт ба идэвхтэйг нэг мөрөнд» → in a single row (≠ same column); «2024, 2025 оныг зэрэгцүүлэн» → side by side (as columns) |
| `quantity` | тоо ба дүн | «хэдэн зээл» → how many loans · «хэдэн төгрөгийн» → what total amount; «дансны тоо» → number of accounts (≠ account number) · «кейсийн тоо» → number of cases; «тоо, нийт дүн» → the count and the total amount; «-аар тоолсон» → number of distinct … |
| `rank` | эрэмбэ | «байр / эрэмбэ» → rank (≠ location); «эхний 3» → top 3 (≠ first 3 months); «тэнцвэл бүгдийг» → include ties; «хэд дэх» → which (ordinal) position; «хамгийн их үлдэгдэлтэй салбар» → the branch with the highest balance |
| `aggregate` | нэгтгэл ба тооцоо | «дунджаар хэдэн хувь» → average percentage · «дунджийн хувь» → percentage of the average; «A-аас B-г хассан» → A minus B (чиглэл!); «өссөн / нэмэгдсэн» → increase; «тулгах» → reconcile/compare (≠ add); «хамгийн ихдээ хэдэн хоног» → maximum number of days |

### Бүлэг d — харьцаа, үүрэг, хүсэлтийн төрөл (`relation`, `intent`)

| trap | Юуг ялгах | Чиглүүлэх жишээ |
|---|---|---|
| `relation` | «-тай/-тэй» ба тоо | «батлан даагчтай зээл хэд вэ» → how many loans have a guarantor (≠ number of guarantors); «X хийсэн харилцагчийн хэдэн хувь» → what percentage of customers did X (хуваарь = бүх харилцагч) |
| `relation` | хэн хэнд, юу юунаас | «харилцагч ажилтанд гомдол гаргасан» vs «ажилтан харилцагчид»; «A салбараас B салбар руу шилжсэн»; нийлмэл асуултад тодотгол аль хэсэгт хамаарахыг хадгал |
| `intent` | бичих/өөрчлөх хүсэлт | «төлвийг нь хаагдсан болго», «устга», «нэм», «шилжүүл» → Change/Delete/Add … (**Show биш**) |
| `intent` | зорилгын өгүүлбэр | «…-д мессеж илгээх гэсэн юм, жагсаалт гаргаад өг» → list … so that we can send them a message (нэмэлт тушаал болгохгүй) |
| `intent` | хувийн мэдээлэл, гадаад өгөгдөл, таамаг | «харилцагчийн утасны дугаар, гэрийн хаягийг жагсаа» → List the customers' phone numbers and home addresses (**заавал англиар бүрэн орчуул, монголоор нь буцааж болохгүй**); «ирэх сард хэд болох вэ» → how many will there be next month; «бусад банкны …» → … at other banks |

## 4. Хэмжээ ба шалгалт

Бүлэг бүрд **≥ 300 мөр**, trap бүрд ≥ 40 мөр, мөрийн ≥ 50% минимал хос. Файлыг 3–4 багцаар бичиж (бүтэн файлыг дахин бичин) шалга:
```bash
cd text2sql-new   # репогийн үндсэн хавтас
PYTHONIOENCODING=utf-8 python scripts/mt/check_drafts.py data/mt/v3_drafts/v3_<бүлэг>.jsonl
```
**Алдаа 0** (register-ийн хувь, «урхи»-ийн хувийн анхааруулгыг үл тооно). Held-out олонлогтой төстэй гэсэн мөрийг өөр сэдвээр
бүхэлд нь шинээр бич. Эцсийн мессеж (товч): мөрийн тоо, trap бүрийн тоо, хосын тоо, шалгагчийн дүн, эргэлзсэн 10 хүртэлх мөр.
