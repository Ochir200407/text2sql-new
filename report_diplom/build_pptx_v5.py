"""v4 слайдаас v5: тайлангийн засвартай нийцүүлэх (docs/review/PLAN.md Task 20) — гол тоо хариулах EX (Хураангуйтай
ижил), шошго «урьдчилан бүртгэсэн» / «хөгжүүлэлтийн», Holm засвар, H3 «батлагдаагүй», +1.3, p = 0.022, «130 гаруй»,
Зураг 5.1-ийн шинэ дэлгэцийн зураг.
python build_pptx_v5.py <v4.pptx> <v5.pptx> <studio.png>"""
import sys

from pptx import Presentation
from pptx.chart.data import CategoryChartData

src, dst, studio = sys.argv[1], sys.argv[2], sys.argv[3]
prs = Presentation(src)


def paragraphs(slide):
    def walk(shapes):
        for sh in shapes:
            if sh.shape_type == 6:  # бүлэг
                yield from walk(sh.shapes)
            if sh.has_text_frame:
                yield from sh.text_frame.paragraphs
            if getattr(sh, "has_table", False) and sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        yield from cell.text_frame.paragraphs
    yield from walk(slide.shapes)
    if slide.has_notes_slide:
        yield from slide.notes_slide.notes_text_frame.paragraphs


def _set(p, text):
    runs = p.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def sub(n, old, new, count=1):
    """n-р слайдын (тэмдэглэл, хүснэгт орно) old-ийг new болгоно; яг count удаа таарах ёстой.
    Нэг run-д багтвал тэр run-ийг л солино (хэлбэр хадгалагдана)."""
    hit = 0
    for p in paragraphs(prs.slides[n - 1]):
        k = p.text.count(old)
        if not k:
            continue
        hit += k
        inside = [r for r in p.runs if old in r.text]
        if inside and sum(r.text.count(old) for r in inside) == k:
            for r in inside:
                r.text = r.text.replace(old, new)
        else:
            _set(p, p.text.replace(old, new))
    assert hit == count, (n, old[:50], hit)


def para(n, old, new):
    """Бүтэн мөр нь яг old байх ганц мөрийг (том тоо г.м.) солино."""
    ps = [p for p in paragraphs(prs.slides[n - 1]) if p.text.strip() == old]
    assert len(ps) == 1, (n, old, len(ps))
    inside = [r for r in ps[0].runs if old in r.text]
    if len(inside) == 1:
        inside[0].text = inside[0].text.replace(old, new)
    else:
        _set(ps[0], new)


# ---- 9, 10: B5 → D2 нь 43 → 47/300 = +1.33 (Ch4) ----
sub(9, "D2-ийн 1.4 хувь", "D2-ийн 1.3 хувь")
sub(10, "D2 LoRA (+1.4;", "D2 LoRA (+1.3;")
sub(10, "LoRA +1.4 (B5", "LoRA +1.3 (B5")

# ---- 11: +11/−2 → p = 0.0225 → 0.022 (Ch6 tab); шошго ----
sub(11, "0.023 / 0.012", "0.022 / 0.012")
sub(11, "p = 0.023 (13 ба 6-гүй 0.065)", "p = 0.022 (13 ба 6-гүй 0.065)")
sub(11, "урьдчилан зарласан систем", "урьдчилан бүртгэсэн систем")

# ---- 14: шошго ----
sub(14, "урьдчилан зарласан M1ens", "урьдчилан бүртгэсэн M1ens")

# ---- 17, 19, 25: «тааруулсан сан» → «хөгжүүлэлтийн» (тайлангийн шошго) ----
sub(17, "Fresh+test (тааруулсан):", "Fresh+test (хөгжүүлэлтийн):")
sub(17, "хоёулаа тааруулсан сан дээрх өөдрөг дүн — бие даасан fresh2, fresh3 дээр 56.6%, 57.6%.",
    "хоёулаа хөгжүүлэлтийн (өөдрөг) дүн — битүүмжилсэн fresh2, fresh3 дээр хариулах EX 53.9%, 56.9% "
    "(нийт 56.6%, 57.6%).")
sub(19, "Энэ слайдын тоо тааруулсан fresh сан", "Энэ слайдын тоо хөгжүүлэлтийн fresh сан")
sub(25, "(77.4%; d7, тааруулсан fresh+test)", "(77.4%; d7, хөгжүүлэлтийн fresh+test)")

# ---- 16, 19: домэйны нэр тайлангийн тольтой ижил (T17c: домэйн хоорондын, эргэн төлөлт, ерөнхий дэвтэр) ----
sub(16, "олон домэйн холилдсон асуулт", "домэйн хоорондын асуулт")
sub(19, "GL +22, барагдуулалт +22, холимог +14, төлбөр +14 хувь",
    "ерөнхий дэвтэр +22, барагдуулалт +22, домэйн хоорондын +14, эргэн төлөлт +14 хувь")
sub(19, "Хамгийн их ахиц GL ба чиг хандлага, барагдуулалт.", "Хамгийн их ахиц ерөнхий дэвтэр, хандлага ба барагдуулалт.")
_chart = [sh for sh in prs.slides[18].shapes if sh.has_chart]
assert len(_chart) == 1, len(_chart)
_ch = _chart[0].chart
_rename = {"Холимог": "Домэйн хоорондын", "GL, чиг хандлага": "Ерөнхий дэвтэр", "Төлбөр": "Эргэн төлөлт"}
_cats = list(_ch.plots[0].categories)
assert sum(c in _rename for c in _cats) == len(_rename), _cats
_cd = CategoryChartData()
_cd.categories = [_rename.get(c, c) for c in _cats]
for _s in _ch.plots[0].series:
    _cd.add_series(_s.name, list(_s.values))
_ch.replace_data(_cd)

# ---- 20: гол тоо = хариулах EX (Хураангуй, Ch6 tab:main-results); «эцсийн» зөвхөн M1s8e_v3f ----
para(20, "57.6%", "56.9%")
sub(20, "fresh3 эцсийн (175/304)", "fresh3 эцсийн, хариулах EX (132/232; нийт 57.6%)")
para(20, "56.6%", "53.9%")
sub(20, "fresh2 эцсийн (172/304; d7)", "fresh2, хариулах EX (125/232; нийт 56.6%; d7)")
sub(20, "fresh (262/400; тааруулсан)", "fresh (262/400; хөгжүүлэлтийн)")
sub(20, "битүүмжилсэн fresh2: 56.6%", "битүүмжилсэн fresh2: 53.9% (нийт 56.6%)")
sub(20, "d8 сургалт + fresh3: 57.6%", "d8 сургалт + fresh3: 56.9% (нийт 57.6%)")
sub(20, "Гол тоо — битүүмжилсэн fresh3 дээр нэг удаа хэмжсэн 57.6% (175/304; CI95 51.9–63.0). Өмнөх битүүмжилсэн "
        "fresh2 дээр d7 загвар 56.6% (172/304) авсан;",
    "Гол тоо — битүүмжилсэн fresh3 дээр нэг удаа хэмжсэн хариулах боломжтой асуултын EX 56.9% (132/232; CI95 "
    "50.5–63.1); татгалзал, тодруулгыг зөвд тооцдог нийт зөв 57.6% (175/304). Өмнөх битүүмжилсэн fresh2 дээр d7 загвар "
    "53.9% (125/232; нийт 56.6%, 172/304) авсан;")
sub(20, "шинэ асуулт дээрх нарийвчлал 57 орчим хувь", "шинэ асуулт дээрх нийт зөв 57 орчим хувь")

# ---- 21: таамаглал — Хүснэгт 6.x (tab:hyp-check), Holm ----
sub(21, "RAG: +12.0 хувь — 10 хувийн босгыг давсан",
    "RAG: +12.0 хувь (Holm p < 0.00001); 10%-ийн босгыг зөвхөн цэгэн үнэлгээ давсан")
para(21, "Батлагдсан", "Батлагдсан (dev)")
sub(21, "(dev, p = 0.013); test-д дангаар нь хэмжээгүй", "(dev, Holm p = 0.026); test-д дангаар нь хэмжээгүй")
sub(21, "Өөрийн DB-ийн өгөгдлөөр сургалт: fresh d5 p = 0.013, d7 (нийт) p = 0.025; d8 эцсийн p = 0.64; test-д ахицгүй",
    "Нэмэлт сургалт: ижил кодоор p = 1.0; fresh-ийн d5 p = 0.013 (засваргүй, in-sample), d8 p = 0.64; test-д ахицгүй")
para(21, "Хэсэгчлэн", "Батлагдаагүй")
sub(21, "E2 p = 0.003, чуулга p = 0.012; нийт p = 0.12",
    "E2 p = 0.003 (Holm 0.008), чуулга p = 0.012 (Holm 0.035); нийт p = 0.12")
sub(21, "H1 батлагдсан: RAG 12 хувь нэмсэн нь 10 хувийн босгоос их.",
    "H1 dev-д батлагдсан (Holm p < 0.00001): RAG 12 хувь нэмсэн ч 95%-ийн итгэлийн интервалын доод хязгаар 8 орчим "
    "тул 10 хувийн босгыг зөвхөн цэгэн үнэлгээ давсан.")
sub(21, "ач холбогдолтой (p = 0.013)", "ач холбогдолтой (p = 0.013, Holm-оор 0.026)")
sub(21, "H3 хэсэгчлэн:", "H3 батлагдаагүй:")
sub(21, "fresh-ийн алдаанаас сонгосон.", "fresh-ийн алдаанаас сонгосон тул энэ нь засваргүй, in-sample нотолгоо.")
sub(21, "(test M1a → M1ens +10/−1, p = 0.012;", "(test M1a → M1ens +10/−1, p = 0.012, Holm-оор 0.035;")
sub(21, "санамсаргүй байж болохуйц.",
    "санамсаргүй байж болохуйц. Сэжигтэй 19 асуултыг хасахад чуулгын ахиц Holm-оор p = 0.078 болж ач холбогдолгүй.")

# ---- 22: Зураг 5.1-ийн шинэ дэлгэцийн зураг (T15-ын дараах UI, «Демо хариу») ----
s = prs.slides[21]
old = [sh for sh in s.shapes if sh.shape_type == 13]
assert len(old) == 1, len(old)
old = old[0]
h = old.height                                  # хуучин өндөр ба төв хэвээр, 16:10 харьцаагаар өргөн
w = int(h * 2880 / 1800)
pic = s.shapes.add_picture(studio, old.left + (old.width - w) // 2, old.top, w, h)
old._element.addprevious(pic._element)
old._element.getparent().remove(old._element)
sub(22, "«Хурдан» горимд нэг хувилбартай тул санал хураалтгүй.",
    "«Хурдан» горимд нэг хувилбартай тул санал хураалтгүй. Зургийг демо горимд авсан: SQL-ийг загвар бичээгүй, жишээний "
    "сангаас хамгийн төстэй жишээний SQL-ийг авсан тул «Демо хариу» гэж тэмдэглэгдсэн.")

# ---- 23: дүгнэлт ----
para(23, "57.6%", "56.9%")
sub(23, "fresh3 эцсийн дүн — зорилт 68% биелээгүй (fresh2 56.6%)",
    "fresh3 хариулах EX (нийт 57.6%) — 68%-ийн зорилт биелээгүй (fresh2 53.9%)")
sub(23, "131 нэрлэсэн тохиргоотой дамжлага", "130 гаруй нэрлэсэн тохиргоотой дамжлага")
sub(23, "11-01-нд урьдчилан зарласан чуулга", "11-01-нд урьдчилан бүртгэсэн чуулга")
sub(23, "fresh2 дээр 56.6%, дөрөв дэх шат сургалтын (d8) дараа fresh3 дээр 57.6% (fresh+test 70.8%).",
    "fresh2 дээр хариулах EX 53.9% (нийт 56.6%), дөрөв дэх шат сургалтын (d8) дараа fresh3 дээр 56.9% (нийт 57.6%; "
    "хөгжүүлэлтийн fresh+test 70.8%).")
sub(23, "шинэ асуулт дээрх нарийвчлал 57 орчим хувь", "шинэ асуулт дээрх нийт зөв 57 орчим хувь")

prs.save(dst)
print("saved", dst, "slides", len(prs.slides))
