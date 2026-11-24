"""v3 слайдаас v4: fresh3-ийн эцсийн дүн ба docs/TALK_NOTES_2.md §4-ийн засвар (2–25-р слайд + тэмдэглэл).
python build_pptx_v4.py <v3.pptx> <v4.pptx>"""
import copy
import sys
from pptx import Presentation

src, dst = sys.argv[1], sys.argv[2]
prs = Presentation(src)


def shape(slide, sid):
    for sh in slide.shapes:
        if sh.shape_id == sid:
            return sh
    raise KeyError(sid)


def set_paras(sh, lines, expect=None):
    tf = sh.text_frame
    if expect is not None:
        got = [p.text for p in tf.paragraphs]
        assert got == expect, (sh.shape_id, got)
    paras = list(tf.paragraphs)
    while len(paras) < len(lines):          # сүүлийн мөрийн хэлбэрийг хуулна
        new = copy.deepcopy(paras[-1]._p)
        paras[-1]._p.addnext(new)
        paras = list(tf.paragraphs)
    for p, line in zip(paras, lines):
        runs = p.runs
        assert runs, (sh.shape_id, "run алга")
        runs[0].text = line
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
    for p in paras[len(lines):]:
        p._p.getparent().remove(p._p)


def set_notes(slide, old, new):
    tf = slide.notes_slide.notes_text_frame
    hit = 0
    for p in tf.paragraphs:
        t = p.text
        if old in t:
            hit += 1
            runs = p.runs
            runs[0].text = t.replace(old, new)
            for r in runs[1:]:
                r._r.getparent().remove(r._r)
    assert hit == 1, (old[:40], hit)


def replace_notes(slide, text):
    tf = slide.notes_slide.notes_text_frame
    paras = list(tf.paragraphs)
    runs = paras[0].runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    for p_ in paras[1:]:
        p_._p.getparent().remove(p_._p)


# ---- 17: хөгжүүлэлтийн сан гэдгийг тод ----
s = prs.slides[16]
set_paras(shape(s, 2), ["Fresh+test (тааруулсан): 56.5% → 70.2%"], expect=["Fresh+test: 56.5% → 70.2% (зорилт 68%)"])
set_paras(shape(s, 8), ["Тааруулсан сан — өөдрөг; шар = эцсийн (d7; d8-тай 70.8%). Бие даасан: fresh2 56.6%, fresh3 57.6% — 68% биелээгүй"],
          expect=["fresh 400 + test 200; хөх = сургалт, шар = эцсийн; зорилт 68% = 408 асуулт"])
set_notes(s, "Эцэст нь 421/600 = 70.2%.",
          "Эцэст нь 421/600 = 70.2% (d8-тай 425/600 = 70.8%); хоёулаа тааруулсан сан дээрх өөдрөг дүн — бие даасан fresh2, fresh3 "
          "дээр 56.6%, 57.6%.")

# ---- 20: Эцсийн систем (d8) ----
s = prs.slides[19]
set_paras(shape(s, 2), ["Эцсийн систем M1s8e (d8): дүн ба хязгаар"], expect=["Эцсийн систем M1s7e: дүн ба хязгаар"])
set_paras(shape(s, 8), ["57.6%"], expect=["56.6%"])
set_paras(shape(s, 9), ["fresh3 эцсийн (175/304)"], expect=["fresh2 эцсийн (172/304)"])
set_paras(shape(s, 11), ["56.6%"], expect=["63.8%"])
set_paras(shape(s, 12), ["fresh2 эцсийн (172/304; d7)"], expect=["fresh (255/400)"])
set_paras(shape(s, 14), ["65.5%"], expect=["83.0%"])
set_paras(shape(s, 15), ["fresh (262/400; тааруулсан)"], expect=["test (166/200)"])
set_paras(shape(s, 17), ["70.8%"], expect=["70.2%"])
set_paras(shape(s, 18), ["fresh+test (425/600)", "хөгжүүлэлт, өөдрөг"], expect=["fresh+test", "хөгжүүлэлт (421/600)"])
set_paras(shape(s, 20), ["Үлдсэн алдаа (fresh3, хариулах 232)"], expect=["Үлдсэн алдаа (fresh, хариулах 121)"])
set_paras(shape(s, 21), ["100 — буруу эсвэл хариулаагүй", "76 — зөв хувилбар үүсээгүй", "24 — зөв хувилбар сонгогдоогүй"],
          expect=["110 — хариулсан ч буруу SQL", "6 — татгалзсан", "5 — шүүлт бүгдийг хассан"])
set_paras(shape(s, 24), ["~42 с/асуулт (fresh3, 8 зэрэгцээ)", "d7: 52 с/асуулт; p50 78 с, p95 708 с", "нэг үүсгэлттэй M1s7_v3: −4.0 хувь"],
          expect=["52 с/асуулт (4 зэрэгцээ)", "хүлээлт: p50 78 с, p95 708 с", "нэг үүсгэлттэй M1s7_v3: −4.0 хувь"])
set_paras(shape(s, 27),
          ["Сонголтыг fresh/test-ээр хийсэн", "битүүмжилсэн fresh2: 56.6%", "d8 сургалт + fresh3: 57.6%", "→ зорилт 68% биелээгүй"],
          expect=["Сонголтыг fresh/test-ээр хийсэн", "битүүмжилсэн fresh2: 56.6%", "→ зорилт 68% биелээгүй"])
replace_notes(s,
    "Эцсийн систем M1s8e = d8 загвар + асуулт бүрт 8 хувилбар + алдаатай SQL-ийг 2 удаа засах + гүйцэтгэлийн үр дүнгээр санал "
    "хураах; «_v3f» нь хувилбарын шүүлт ба rules v3-тай дахин сонголт. Гол тоо — битүүмжилсэн fresh3 дээр нэг удаа хэмжсэн "
    "57.6% (175/304; CI95 51.9–63.0). Өмнөх битүүмжилсэн fresh2 дээр d7 загвар 56.6% (172/304) авсан; хоёр бие даасан хэмжилт "
    "давхцаж байгаа тул шинэ асуулт дээрх нарийвчлал 57 орчим хувь, 68%-ийн зорилт биелээгүй. fresh+test-ийн 70.8% (d7: 70.2%) "
    "нь эдгээр санг харж тааруулсан тул өөдрөг дүн. fresh3-ийг аль загвараар хэмжихийг d8-ийн fresh/test-ийн дүн гарахаас "
    "өмнө урьдчилан бүртгэсэн дүрмээр сонгосон (тэр үед эхний 100 асуултын түүхий тоо л харагдаж байсан). Үлдсэн алдаа: "
    "хариулах 232 асуултын 76-д зөв хувилбар огт үүсээгүй, 24-т зөв хувилбар байсан ч сонгогдоогүй.")

# ---- 23: Дүгнэлт ----
s = prs.slides[22]
set_paras(shape(s, 8), ["57.6%"], expect=["56.6%"])
set_paras(shape(s, 9), ["fresh3 эцсийн дүн — зорилт 68% биелээгүй (fresh2 56.6%)"], expect=["fresh2 эцсийн дүн (fresh+test 70.2%)"])
set_paras(shape(s, 11), ["1 508"], expect=["1 204"])
set_paras(shape(s, 19), ["Хоёр загвар сургасан: орчуулагч (chrF++ 53.5 → 74.8), SQL бичигч (d5–d8)"],
          expect=["Санхүүгийн хэллэгт сургасан орчуулагч ба Text2SQL Studio туршилтын систем"])
set_paras(shape(s, 12), ["асуулттай үнэлгээ (fresh2, fresh3-тай)"], expect=["асуулттай үнэлгээ (fresh2-той)"])
set_notes(s, "бие даасан эцсийн дүнг битүүмжилсэн fresh2 (304) дээр нэг удаа хэмжинэ. Үнэлгээний сан нийт 900 (+ fresh2 304) асуулттай.",
          "бие даасан эцсийн дүнг битүүмжилсэн хоёр сан дээр тус бүр нэг удаа хэмжсэн: fresh2 дээр 56.6%, дөрөв дэх шат сургалтын (d8) "
          "дараа fresh3 дээр 57.6% (fresh+test 70.8%). Хоёр хэмжилт давхцаж байгаа тул шинэ асуулт дээрх нарийвчлал 57 орчим хувь, "
          "68%-ийн зорилт биелээгүй. Үнэлгээний сан нийт 900 (+ fresh2, fresh3 тус бүр 304) асуулттай.")

# ---- 25: Цаашид хийгдэх ажлууд ----
s = prs.slides[24]
set_paras(shape(s, 10), ["Fresh3: зөв хувилбар 156/232-т байсан ч 132-ыг сонгосон — сонгогч сургах"],
          expect=["Fresh2: зөв хувилбар 155/232-т байсан ч 125-ыг сонгосон — сонгогч сургах"])
set_paras(shape(s, 17), ["Хоёрдмол асуултыг таних"], expect=["Fresh3 дээр шударга хэмжилт"])
set_paras(shape(s, 18), ["Fresh3-т 32 хоёрдмол асуултын 3-т л тодруулга асуусан — ангилагч сургаж, шинэ битүүмжилсэн сан дээр хэмжих"],
          expect=["Fresh2-т хэцүү 20.8%, cross 34.5% — онилж сургаад шинэ fresh3 (304) дээр нэг удаа хэмжих"])
set_notes(s, "Гуравдугаарт, битүүмжилсэн fresh2 (304) дээр эцсийн загварыг нэг удаа хэмжиж, хэцүү асуултыг онилж дахин сургах.",
          "Гуравдугаарт, хоёрдмол асуултыг түлхүүр үгээр биш, сургасан ангилагчаар таних: fresh3-ийн 32 хоёрдмол асуултын 3-т л "
          "тодруулга асуусан. Хэцүү асуултыг онилсон d8 сургалт эцсийн дүнг ахиулаагүй (fresh3-т хэцүү 27.1%). Fresh2, fresh3 "
          "хоёулаа ашиглагдсан тул дараагийн сайжруулалтыг шинэ битүүмжилсэн сан дээр хэмжинэ.")
set_notes(s, "санал хураалт 302-ыг сонгодог тул сонгогч сургах.",
          "санал хураалт 302-ыг сонгодог (fresh3-т 156/232-оос 132) тул сонгогч сургах.")

# ---- 16: сургалтын хүснэгтэд d8-ийн багана ----
from pptx.util import Inches, Pt

s = prs.slides[15]
set_paras(shape(s, 2), ["Өөрийн DB-ийн өгөгдлөөр 4 шат сургалт"], expect=["Өөрийн DB-ийн өгөгдлөөр 3 шат сургалт"])
tbl_shape = shape(s, 7)
tbl = tbl_shape.table
assert len(tbl.columns) == 4 and tbl.cell(0, 3).text == "d7"
grid = tbl._tbl.tblGrid
grid.append(copy.deepcopy(grid.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}gridCol")[-1]))
for tr in tbl._tbl.tr_lst:
    tr.append(copy.deepcopy(tr.tc_lst[-1]))
for i, w in enumerate((2.3, 2.2, 2.2, 2.2, 2.2)):
    tbl.columns[i].width = Inches(w)
D8 = ["d8", "512 → шалгалт 472", "622", "d7: 472-оос 240 шийдэв", "d7 нэгтгэсэн", "Kaggle 2×T4, QLoRA fp16",
      "0.09 (78 алхам)", "425 (70.8%)*"]
for r, txt in enumerate(D8):
    cell = tbl.cell(r, 4)
    runs = cell.text_frame.paragraphs[0].runs
    runs[0].text = txt
    for x in runs[1:]:
        x._r.getparent().remove(x._r)
for r in range(1, len(tbl.rows)):           # биеийн мөр: 15 → 13 pt (5 багана багтаахын тулд)
    for c in range(len(tbl.columns)):
        for para in tbl.cell(r, c).text_frame.paragraphs:
            for x in para.runs:
                x.font.size = Pt(13)
foot = shape(s, 8)
set_paras(foot, [
    "Бүх gold SQL-ийг DB дээр гүйцэтгэж шалгасан; dev, test, fresh, fresh2 (d8-д мөн fresh3)-той n-gram ба үр дүнгийн hash-аар давхардлыг хассан.",
    "d7: олон алхамт 20%, харьцаа 15%, огноо 15%, статистик 10%, бусад 4 чадвар тус бүр 10%. d8: хэцүү 280, cross 154 (512-оос).",
    "* d8-ийн дүн нь 8 хувилбар + шүүлттэй (M1s8e_v3f); ижил тохиргоонд d7 421 (70.2%), ялгаа p = 0.64. Бусад нь нэг үүсгэлттэй.",
])
for para in foot.text_frame.paragraphs:
    for x in para.runs:
        x.font.size = Pt(12)
set_notes(s, "D2 → d5 → d6 → d7.", "D2 → d5 → d6 → d7 → d8.")
set_notes(s, "Kaggle-ийн үнэгүй 2×T4 дээр QLoRA-аар сургав.",
          "Kaggle-ийн үнэгүй 2×T4 дээр QLoRA-аар сургав. Дөрөв дэх шат d8: fresh2-ийн сул талыг (хэцүү, олон домэйн холилдсон "
          "асуулт) онилсон 512 асуулт, d7 загвараар rejection sampling (472-оос 240-ийг шийдсэн), 622 мөр; сургалтын prompt-д "
          "хэрэглээний үеийнхтэй ижил MADLAD-ийн орчуулгыг өгсөн. 8 хувилбарын санал хураалттай (шүүлт, дүрэмгүй) гаралт сайжирсан (fresh+test, p = 0.008) "
          "боловч хувилбарын шүүлт ба дүрмийн дараа d7-тэй ялгаагүй (425 ба 421, p = 0.64).")

# ==== 2026-11-24: docs/TALK_NOTES_2.md §4-ийн үлдсэн засвар (1, 2, 4, 6–9, 15–17, 19–24, 26–37, 40) ====
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor

GREEN, INK = "1B7F3B", "1F232B"
NS_C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"


def set_size(sh, pt):
    for para in sh.text_frame.paragraphs:
        for x in para.runs:
            x.font.size = Pt(pt)


def set_cell(cell, text, color=None, expect=None):
    tf = cell.text_frame
    if expect is not None:
        assert tf.text == expect, (tf.text, expect)
    runs = tf.paragraphs[0].runs
    runs[0].text = text
    for x in runs[1:]:
        x._r.getparent().remove(x._r)
    for p_ in list(tf.paragraphs)[1:]:
        p_._p.getparent().remove(p_._p)
    if color:
        runs[0].font.color.rgb = RGBColor.from_string(color)


def dup_shape(slide, src_id, new_id, top):
    el = copy.deepcopy(shape(slide, src_id)._element)
    el.xpath("./p:nvSpPr/p:cNvPr")[0].set("id", str(new_id))
    shape(slide, src_id)._element.addnext(el)
    sh = shape(slide, new_id)
    sh.top = Inches(top)
    return sh


def replace_chart(sh, cats, series):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    sh.chart.replace_data(cd)


# ---- 2: агуулга ----
s = prs.slides[1]
set_paras(shape(s, 15), ["Архитектур, сургасан загварууд"], expect=["Архитектур, загвар"])

# ---- 3: удиртгал ----
s = prs.slides[2]
set_paras(shape(s, 9), ["• Тоо мэдээ авахад SQL мэддэг ажилтны зав, ур чадвараас хамаардаг",
                        "• Монгол хэл дээр ажилладаг Text2SQL загвар бидний хайлтаар олдоогүй",
                        "• Санхүүгийн нууцлалтай өгөгдлийг гадны үйлчилгээнд илгээж болохгүй"],
          expect=["• Тоо мэдээ авахад SQL мэддэг ажилтны зав, ур чадвараас хамаардаг",
                  "• Монгол хэл дээр ажилладаг Text2SQL загвар байхгүй",
                  "• Санхүүгийн нууцлалтай өгөгдлийг гадны үйлчилгээнд илгээж болохгүй"])
set_notes(s, "Монгол хэл дээр ажилладаг Text2SQL загвар байхгүй,", "Монгол хэл дээр ажилладаг Text2SQL загвар бидний хайлтаар олдоогүй,")
set_notes(s, "эцэст нь 500 асуултаар хэмжих гэсэн", "эцэст нь 500 асуултаар хэмжих (бодитоор 1 508 асуулт болсон) гэсэн")
set_notes(s, "монгол Text2SQL-ийн анхны үнэлгээний сан бий болсон.", "монгол Text2SQL-ийн 1 508 асуулттай үнэлгээний сан бий болсон.")

# ---- 4: ижил төстэй системүүд ----
s = prs.slides[3]
set_notes(s, "өгөгдлөө байгууллагаас гаргадаггүй шийдэл байгаагүй", "өгөгдлөө байгууллагаас гаргадаггүй шийдэл бидний хайлтаар олдоогүй")

# ---- 5: архитектур ----
s = prs.slides[4]
set_paras(shape(s, 9), ["2. Орчуулах", "сургасан MADLAD"], expect=["2. Орчуулах", "англи хэл рүү"])
set_paras(shape(s, 14), ["4. SQL бичих", "сургасан Arctic"], expect=["4. SQL бичих", "Arctic загвар"])
set_notes(s, "Дараа нь асуултыг англи руу орчуулна.",
          "Дараа нь асуултыг санхүүгийн хэллэгээр сургасан MADLAD загвараар англи руу орчуулна.")
set_notes(s, "Arctic загвар 8 SQL хувилбар бичнэ,", "Өөрийн DB-ийн өгөгдлөөр сургасан Arctic загвар 8 SQL хувилбар бичнэ,")
set_notes(s, "итгэл бага бол тодруулга асууна.",
          "бүдэг үгтэй асуултад дүрмээр тодруулга асууж, өгөгдөлд байхгүй сэдвээс татгалзана.")

# ---- 6: ашигласан загварууд — сургалтыг тод ----
s = prs.slides[5]
set_paras(shape(s, 10), ["LoRA, QLoRA-аар сургасан", "D2 → d5 → d6 → d7 → d8"], expect=["нэмэлт сургасан (LoRA)"])
set_paras(shape(s, 14), ["санхүүгийн хэллэгт сургасан", "QLoRA; chrF++ 53.5 → 74.8"], expect=["санхүүгийн хэллэгээр сургасан"])
set_paras(shape(s, 18), ["түлхүүр үг ба утгаар хайна"], expect=["түлхүүр үг ба утгаар хайна"])
for sid in (10, 14, 18):
    set_size(shape(s, sid), 15)
    shape(s, sid).width = Inches(3.2)
set_notes(s, "McNemar тестээр шалгасан.»",
          "McNemar тестээр шалгасан. Энэ ажлын цөм нь хоёр загварыг өөрийн бэлтгэсэн өгөгдлөөр нэмж сургасан явдал: орчуулагч "
          "MADLAD-400-3B-ийг санхүүгийн хэллэгийн 2 828 хосоос үүсгэсэн 8 601 мөрөөр QLoRA-аар сургаж chrF++ оноог 53.5-аас 74.8 "
          "болгосон; SQL бичигч Arctic-Text2SQL-R1-7B-ийг LoRA ба QLoRA-аар шат дараалан сургасан — D2, дараа нь өөрийн DB-ийн "
          "өгөгдлөөр d5, d6, d7, d8; сургалтын SQL бүрийг DB дээр гүйцэтгэж шалгасан. Загварыг эхнээс нь сургаагүй: 7B "
          "параметртэй загварыг үнэгүй үүлэн квотоор эхнээс сургах боломжгүй, бага нөөцтэй хэл, цөөн өгөгдөлд нэмэлт сургалт "
          "тохирох арга.»")

# ---- 8: туршилтын өгөгдөл — бүх үнэлгээний сан ----
s = prs.slides[7]
set_paras(shape(s, 14), ["1 508"], expect=["500"])
set_paras(shape(s, 18), ["орчуулгын сургалтын мөр"], expect=["орчуулгын жишээ"])
set_size(shape(s, 18), 16)
replace_chart(shape(s, 19), ["Dev (300)", "Test (200)", "Fresh (400)", "Fresh2 (304)", "Fresh3 (304)"],
              [("Хариулах боломжтой", (224, 151, 304, 232, 232)), ("Боломжгүй", (38, 24, 48, 40, 40)),
               ("Хоёрдмол", (38, 25, 48, 32, 32))])
set_notes(s, "500 үнэлгээний асуулт,", "500 үнэлгээний асуулт (дараа нь fresh 400, fresh2 304, fresh3 304 нэмэгдэж нийт 1 508),")
set_notes(s, "dev дээр тохиргоогоо сонгож, test-ийг зөвхөн эцсийн шалгалтад ашигласан.",
          "dev дээр тохиргоогоо сонгосон; test-ээр 2026-11-01 хүртэл тохиргоо сонгоогүй, дараа нь хөгжүүлэлтэд ашигласан. Бие "
          "даасан эцсийн хэмжилтийг битүүмжилсэн fresh2, fresh3 дээр тус бүр нэг удаа хийсэн. SQL бичигчийн сургалтад өөрийн "
          "DB-ийн өгөгдлөөс d5 5 010, d6 1 028, d7 797, d8 622 мөр бэлтгэсэн.")

# ---- 9: алхам бүрийн нэмэр ----
s = prs.slides[8]
replace_chart(shape(s, 7), ["Суурь загвар", "RAG", "D2 LoRA + орчуулга", "Хайлт + засвар", "8 хувилбар + санал", "Татгалзах дүрэм*"],
              [("s", (2.3, 14.3, 27.0, 36.7, 41.0, 53.0))])
set_paras(shape(s, 8), ["Dev (300 асуулт), зөв хариултын хувь. * Дүрмийг dev-ийг харж бичсэн тул өөдрөг"],
          expect=["Dev олонлог (300 асуулт), зөв хариултын хувь. Алхам бүрийн тайлбар дараагийн слайдад"])
set_paras(shape(s, 16), ["D2 LoRA (ижил код)"], expect=["LoRA (ижил код)"])
set_size(shape(s, 16), 18)
set_notes(s, "Үлдсэн гурван алхмыг дараагийн слайдад тайлбарлана.»",
          "Үлдсэн гурван алхмыг дараагийн слайдад тайлбарлана. Энд D2 нь өөрийн DB-ийн жишээгүй ерөнхий LoRA; өөрийн DB-ийн "
          "өгөгдлөөр сургасан d5–d8-ийн нөлөөг 16–18-р слайдад үзүүлнэ.»")

# ---- 10: алхмуудын хүснэгт ----
s = prs.slides[9]
t10 = shape(s, 7).table
set_cell(t10.cell(1, 0), "Суурь загвар", expect="Суурь model")
set_cell(t10.cell(3, 0), "D2 LoRA + орчуулга", expect="LoRA + орчуулга")
set_cell(t10.cell(3, 1), "D2 LoRA (+1.4; ижил нөхцөлд −0.3), boolean засвар (+3.7), Qwen zero-shot орчуулга (+7.7)",
         expect="LoRA (+1.4; ижил нөхцөлд −0.3), boolean засвар (+3.7), Qwen zero-shot орчуулга (+7.7)")
set_cell(t10.cell(5, 1), "8 query бичүүлж, үр дүн нь хамгийн олон давхцсаныг сонгов (санал +4.0, алдаагаар засах +0.3)",
         expect="8 query бичүүлж, үр дүн нь хамгийн олон давхцсаныг сонгов")
foot10 = s.shapes.add_textbox(Inches(1.12), Inches(6.2), Inches(11.1), Inches(0.45))
foot10.text_frame.word_wrap = True
foot10.text_frame.text = ("* Дүрмийн ихэнхийг dev-ийг харж бичсэн тул dev-ийн +12.0 өөдрөг; test дээр dev-д тохиолдсон үгээр +4.5, "
                          "хариулах асуултад бараг нөлөөгүй")
set_size(foot10, 14)
foot10.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(INK)

# ---- 11: test (11-01 хүртэлх) ----
s = prs.slides[10]
set_paras(shape(s, 2), ["Test (11-01): алхам бүрийн нөлөө, 21.0% → 55.0%"], expect=["Test: алхам бүрийн нөлөө (21.0% → 55.0%)"])
set_notes(s, "Тохиргоо сонгоход огт ашиглаагүй 200 асуулт дээр",
          "11-01 хүртэл тохиргоо сонгоход ашиглаагүй (дараа нь хөгжүүлэлтэд ашигласан) 200 асуулт дээр")
set_notes(s, "урьдчилан зарласан эцсийн систем —", "11-01-нд урьдчилан зарласан систем —")

# ---- 12: алдааны шалтгаан ----
s = prs.slides[11]
set_paras(shape(s, 2), ["Алдааны гол шалтгаан — орчуулга (dev, E2)"], expect=["Алдааны гол шалтгаан — орчуулга"])
set_paras(shape(s, 18), ["Шийдэл: орчуулгын загварыг санхүүгийн хэллэгээр нэмж сургах"],
          expect=["Шийдэл: translation model санхүүгийн хэллэгээр нэмж сургах"])
set_notes(s, "«Буруу хариултын 38% нь", "«E2 тохиргооны dev дээрх буруу хариултын 38% нь")

# ---- 13: сургасан орчуулагч ----
s = prs.slides[12]
set_paras(shape(s, 2), ["Сургасан орчуулагч: 46.9% → 56.7% (dev, хариулах)"], expect=["Сургасан орчуулагч: 46.9% → 56.7%"])

# ---- 15: fresh-ийн алдаа ----
s = prs.slides[14]
set_paras(shape(s, 8), ["M1a-ийн fresh дээрх 187 буруу хариулт (2 агент ангилсан);",
                        "чуулгын 171 буруу хариултын 156-д gold хүснэгт prompt-д бий"],
          expect=["M1a-ийн fresh дээрх 187 буруу хариулт (2 агент ангилсан);",
                  "буруу хариултын 156/171-д gold хүснэгт prompt-д бий"])
set_notes(s, "буруу хариултын 156/171-д", "чуулгын (M1ensfxv2lk) 171 буруу хариултын 156-д")

# ---- 16: d8-ийн loss ----
s = prs.slides[15]
set_cell(shape(s, 7).table.cell(6, 4), "≈0.09 (сүүлийн алхмууд)", expect="0.09 (78 алхам)")
for para in shape(s, 7).table.cell(6, 4).text_frame.paragraphs:
    for x in para.runs:
        x.font.size = Pt(13)

# ---- 17: графикт d8-ийн багана, хажуугийн 4 дэх тоо ----
s = prs.slides[16]
set_paras(shape(s, 2), ["Fresh+test (тааруулсан): 56.5% → 70.8%"], expect=["Fresh+test (тааруулсан): 56.5% → 70.2%"])
ch17 = shape(s, 7)
replace_chart(ch17, ["Чуулга\n+засвар", "Rules v3", "d5", "d5\nчуулга", "d6", "d7", "d7 + 8\nхувилбар", "d8 + 8\nхувилбар"],
              [("Нийт зөв (%)", (56.5, 60.0, 60.5, 61.3, 63.2, 66.2, 70.2, 70.8))])
dpts = ch17.chart._chartSpace.findall(f".//{NS_C}ser/{NS_C}dPt")
assert len(dpts) == 7 and dpts[6].find(f"{NS_C}idx").get("val") == "6"
new_dpt = copy.deepcopy(dpts[6])
new_dpt.find(f"{NS_C}idx").set("val", "7")
dpts[6].addnext(new_dpt)
dpts[6].find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr").set("val", "B8BBC4")
set_paras(shape(s, 8), ["Тааруулсан сан — өөдрөг; хөх = сургалт, шар = эцсийн (d8). Бие даасан: fresh2 56.6%, fresh3 57.6% — 68% биелээгүй"],
          expect=["Тааруулсан сан — өөдрөг; шар = эцсийн (d7; d8-тай 70.8%). Бие даасан: fresh2 56.6%, fresh3 57.6% — 68% биелээгүй"])
for sid, top in ((10, 1.40), (11, 2.08), (12, 2.62), (13, 3.30), (14, 3.84), (15, 4.52)):
    shape(s, sid).top = Inches(top)
n4 = dup_shape(s, 14, 16, 5.06)
l4 = dup_shape(s, 15, 17, 5.74)
set_paras(n4, ["+4"], expect=["+24"])
set_paras(l4, ["d8 сургалт", "(p = 0.64)"], expect=["8 хувилбар, засвар 2,", "хувилбарын шүүлт"])
set_notes(s, "Эцэст нь 421/600 = 70.2% (d8-тай 425/600 = 70.8%);",
          "Эцэст нь 421/600 = 70.2%, d8 сургалтын дараа 425/600 = 70.8% (+4, p = 0.64);")

# ---- 18: McNemar хүснэгтэд d8-ийн хоёр мөр ----
s = prs.slides[17]
sh18 = shape(s, 7)
t18 = sh18.table
assert len(t18.rows) == 7 and t18.cell(6, 0).text == "d7 → 8 хувилбар + шүүлт"
trs = t18._tbl.tr_lst
r7, r8 = copy.deepcopy(trs[5]), copy.deepcopy(trs[6])
trs[6].addnext(r7)
r7.addnext(r8)
NB = " "
for r, vals in ((7, [("d7 → d8 (8 хувилбар, шүүлтгүй)", INK), (f"+22 / −8, p{NB}={NB}0.016", GREEN), ("—", INK),
                     (f"+8 / −4, p{NB}={NB}0.39", INK), ("—", INK)]),
                (8, [("d7 → d8 (8 хувилбар + шүүлт)", INK), (f"+19 / −12, p{NB}={NB}0.28", INK), ("183 → 189", INK),
                     (f"+4 / −7, p{NB}={NB}0.55", INK), ("119 → 116", INK)])):
    for c, (txt, col) in enumerate(vals):
        set_cell(t18.cell(r, c), txt, color=col)
        t18.cell(r, c).text_frame.paragraphs[0].runs[0].font.bold = (col == GREEN)   # ач холбогдолтой = тод ногоон
for r in range(len(t18.rows)):
    t18.rows[r].height = Inches(0.42)
    for c in range(len(t18.columns)):
        for para in t18.cell(r, c).text_frame.paragraphs:
            for x in para.runs:
                x.font.size = Pt(13)
sh18.height = Inches(0.42 * len(t18.rows))
set_paras(shape(s, 9), ["Fresh: d5, d7 (нийт), 8 хувилбар (ногоон)",
                        "Test: ахицгүй (d7 +9/−9, 8 хувилбар p = 0.30)",
                        "d8 (600): шүүлтгүй p = 0.008, шүүлттэй p = 0.64"],
          expect=["Fresh: d5, d7 (нийт), 8 хувилбар (ногоон)", "Test: ахиц ажиглагдаагүй (d7 +9/−9,", "8 хувилбар p = 0.30)"])
set_size(shape(s, 9), 14)
for para in shape(s, 9).text_frame.paragraphs:
    for x in para.runs:
        x.font.bold = True
set_notes(s, "Test дээр сайжрах зай бага.",
          "Test дээр сайжрах зай бага. d8: 8 хувилбартай, шүүлтгүй гаралт fresh+test 600-д +30/−12 (p = 0.008) сайжирсан "
          "боловч шүүлт ба дүрмийн дараа +23/−19 (p = 0.64) — ялгаагүй. d8-ийн шүүлтгүй мөрийн хариулах асуултын задаргааг "
          "тооцоогүй (—).")

# ---- 19: fresh-ийн домэйн — хөгжүүлэлтийн сан, d7 ----
s = prs.slides[18]
set_paras(shape(s, 2), ["Fresh (хөгжүүлэлтийн сан, d7): домэйн бүрт ахисан"], expect=["Fresh: домэйн бүрт ахисан (%)"])
set_paras(shape(s, 10), ["Хүндрэл (бүх 400)"], expect=["Хүндрэлээр (fresh)"])
set_size(shape(s, 10), 16)
set_paras(shape(s, 17), ["fresh3 (бие даасан, d8):", "хэцүү 27.1% (13/48)"], expect=["Хэцүү асуулт сул хэвээр"])
set_notes(s, "хамгийн сул хэсэг хэвээр; дараагийн сургалтын бай.",
          "хамгийн сул хэсэг хэвээр. d8 сургалт үүнийг онилсон боловч бие даасан fresh3 дээр хэцүү асуулт 27.1% (13/48) хэвээр. "
          "Энэ слайдын тоо тааруулсан fresh сан, d7 загварынх; хүндрэлийн хувийг бүх 400 асуултаар тооцсон (14-р слайдад "
          "хариулах асуултаар).")

# ---- 21: таамаглал — тайлангийн хүснэгттэй ижил ----
s = prs.slides[20]
set_paras(shape(s, 13), ["Орчуулга: ижил кодоор +7.7 хувь (dev, p = 0.013); test-д дангаар нь хэмжээгүй"],
          expect=["Орчуулга: ижил кодоор +7.7 хувь (dev, p = 0.013); test-ийн хариулах асуултад p = 0.12"])
set_paras(shape(s, 14), ["Dev-д батлагдсан"], expect=["Хэсэгчлэн"])
set_paras(shape(s, 17), ["Өөрийн DB-ийн өгөгдлөөр сургалт: fresh d5 p = 0.013, d7 (нийт) p = 0.025; d8 эцсийн p = 0.64; test-д ахицгүй"],
          expect=["Өөрийн DB-ийн өгөгдлөөр сургалт: fresh d5 p = 0.013 (хариулах); test-д ахицгүй"])
set_paras(shape(s, 22), ["Хариулах асуултад", "батлагдсан"], expect=["Батлагдсан"])
set_size(shape(s, 22), 15)
for sid in (9, 13, 17, 21):
    set_size(shape(s, sid), 18)
set_notes(s, "H2 хэсэгчлэн:", "H2 dev-д батлагдсан, test-д батлагдаагүй:")
set_notes(s, "test дээр ахиц ажиглагдаагүй, d5-ийн",
          "d7 зөвхөн нийт дүнд (p = 0.025), d8 эцсийн дүнд d7-оос ялгаагүй (p = 0.64); test дээр ахиц ажиглагдаагүй, d5-ийн")
set_notes(s, "H4 хэсэгчлэн:", "H4 хариулах боломжтой асуултад батлагдсан:")

# ---- 23: дүгнэлт ----
s = prs.slides[22]
set_paras(shape(s, 17), ["131 нэрлэсэн тохиргоотой дамжлага; гол алхмуудыг McNemar-аар шалгасан"],
          expect=["~45 тохиргоог dev дээр хэмжиж, гол алхмуудыг McNemar-аар шалгасан"])
set_notes(s, "Санхүүгийн хэллэгт сургасан орчуулагч (chrF++ 53.5 → 74.8) ба туршилтын систем бүтээсэн;",
          "Хоёр загварыг нэмж сургасан: орчуулагч (chrF++ 53.5 → 74.8) ба SQL бичигч (D2 → d5 → d6 → d7 → d8); туршилтын "
          "систем бүтээсэн;")

# ---- 25: тооцооллын өртөг ----
s = prs.slides[24]
set_notes(s, "352/455 (77.4%) байхад", "352/455 (77.4%; d7, тааруулсан fresh+test) байхад")
set_notes(s, "одоо асуулт бүрт дунджаар 52 с, p95 708 с зарцуулдаг хугацааг багасгах.",
          "одоо асуулт бүрт дунджаар 42–52 с (fresh3-т ~42 с, fresh-д 52 с), нэг асуултын хүлээлт p50 78 с, p95 708 с (d7) "
          "зарцуулдаг хугацааг багасгах.")

prs.save(dst)
print("saved", dst, "slides", len(prs.slides))
