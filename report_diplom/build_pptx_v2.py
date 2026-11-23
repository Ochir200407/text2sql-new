"""Хамгаалалтын танилцуулга v2 (2026-11-11): Text2SQL_hamgaalalt.pptx (гар засвартай) → Text2SQL_hamgaalalt_v2.pptx.

Эх файлыг өөрчлөхгүй. 13-р слайдын (сургасан орчуулагч) дараа fresh сан, өөрийн DB-ийн d5–d7 сургалт, M1s7e-ийн
үр дүнгийн 7 слайд нэмж, таамаглал (14), дүгнэлт (16), цаашдын ажил (18)-ын холбогдох мөрийг шинэчилнэ.
Тоо: Ch6 §sec:fresh (docs/WORKLOG.md 2026-11-06 … 11-09).

    python build_pptx_v2.py
"""
import copy

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SRC = "Text2SQL_hamgaalalt.pptx"
OUT = "Text2SQL_hamgaalalt_v2.pptx"
FONT = "Arial"
NAVY = RGBColor(0x20, 0x1B, 0x6D)
GOLD = RGBColor(0xF2, 0xB1, 0x00)
CARD = RGBColor(0xEE, 0xED, 0xF7)
CREAM = RGBColor(0xFD, 0xF3, 0xD6)
TEXT = RGBColor(0x1F, 0x23, 0x2B)
MUTED = RGBColor(0x4A, 0x52, 0x60)
GREY = RGBColor(0xB8, 0xBB, 0xC4)
GREEN = RGBColor(0x1B, 0x7F, 0x3B)
AMBER = RGBColor(0xA8, 0x6A, 0x00)
RED = RGBColor(0xB3, 0x26, 0x1E)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation(SRC)
TEMPLATE_SLIDE = prs.slides[8]          # 9-р слайд: огноо, footer, дугаарын placeholder-ийг эндээс хуулна
LAYOUT = TEMPLATE_SLIDE.slide_layout     # «Title Only»


def new_slide(title):
    s = prs.slides.add_slide(LAYOUT)
    s.shapes.title.text = title
    for r in s.shapes.title.text_frame.paragraphs[0].runs:
        r.font.size = Pt(32)
    for sh in TEMPLATE_SLIDE.placeholders:
        if sh.placeholder_format.idx in (10, 11, 12):
            s.shapes._spTree.append(copy.deepcopy(sh._element))
    return s


def box(s, x, y, w, h, fill=CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    sh.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = 0.08
    return sh


def text(s, x, y, w, h, runs, size=20, color=TEXT, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """runs: str эсвэл мөрийн жагсаалт; мөр бүр str эсвэл [(текст, {size,color,bold})]."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    lines = runs if isinstance(runs, list) else [runs]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        parts = line if isinstance(line, list) else [(line, {})]
        for t, o in parts:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = FONT
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.color.rgb = o.get("color", color)
    return tb


def pill(s, x, y, w, h, label, fill, size=18):
    sh = box(s, x, y, w, h, fill)
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = Inches(0.05)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(size), True, WHITE
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return sh


def style_chart(ch, size=14):
    ch.font.name = FONT
    ch.font.size = Pt(size)
    ch.font.color.rgb = MUTED


def table(s, x, y, w, rows, col_w, size=15, header_fill=NAVY, hi_rows=(), row_h=0.42):
    shp = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    tbl = shp.table
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            if i == 0:
                c.fill.fore_color.rgb = header_fill
            elif i in hi_rows:
                c.fill.fore_color.rgb = CREAM
            else:
                c.fill.fore_color.rgb = WHITE if i % 2 else CARD
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            bold = i == 0 or i in hi_rows or (isinstance(val, tuple) and val[1])
            r.text = val[0] if isinstance(val, tuple) else val
            r.font.name, r.font.size, r.font.bold = FONT, Pt(size), bold
            r.font.color.rgb = WHITE if i == 0 else (GREEN if isinstance(val, tuple) and val[1] else TEXT)
    return tbl


new = []

# --- A. Fresh сан ---------------------------------------------------------------------------------------------
s = new_slide("Шинэ асуулт (fresh): 78.0% → 45.8%")
for i, (big, lab) in enumerate([("400", "системд харагдаагүй\nшинэ асуулт"), ("8 × 50", "домэйн тус бүрт\nасуулт"),
                                 ("304", "хариулах боломжтой\n(48 боломжгүй, 48 хоёрдмол)"), ("4 + 4", "зохиогч ба gold хянагч\nагент, 56 засвар")]):
    x = 1.12 + i * 2.82
    box(s, x, 1.3, 2.62, 1.75)
    text(s, x, 1.38, 2.62, 0.8, big, size=36, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    text(s, x + 0.1, 2.15, 2.42, 0.85, lab.split("\n"), size=14, color=MUTED, align=PP_ALIGN.CENTER)
box(s, 1.12, 3.3, 5.3, 3.35, NAVY)
text(s, 1.32, 3.42, 4.9, 0.5, "Ижил систем (M1ensfxv2lk), нийт зөв", size=18, color=WHITE)
text(s, 1.32, 4.0, 2.3, 0.9, "78.0%", size=44, bold=True, color=WHITE)
text(s, 1.32, 4.85, 2.3, 0.5, "test (200)", size=16, color=WHITE)
text(s, 3.85, 4.0, 2.4, 0.9, "45.8%", size=44, bold=True, color=GOLD)
text(s, 3.85, 4.85, 2.4, 0.5, "fresh (400)", size=16, color=WHITE)
text(s, 1.32, 5.45, 4.9, 1.1, ["Засваруудыг dev/test-ийн алдааг харж бичсэн", "тул test-ийн дүн өөдрөг байсан"], size=16, color=WHITE)
cd = CategoryChartData()
cd.categories = ["Хэцүү (63)", "Дунд (166)", "Хялбар (75)"]
cd.add_series("fresh, хариулах асуулт, хүндрэлээр (%)", (15.9, 42.2, 70.7))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(6.7), Inches(3.3), Inches(5.55), Inches(3.35), cd)
ch = gf.chart
style_chart(ch, 16)
ch.has_title = True
ch.chart_title.text_frame.text = "Fresh: хариулах асуултын зөв (%), хүндрэлээр"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
ch.has_legend = False
pl = ch.plots[0]
pl.gap_width = 60
pl.has_data_labels = True
pl.data_labels.number_format = '0.0"%"'
pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.series[0].format.fill.solid()
pl.series[0].format.fill.fore_color.rgb = NAVY
ch.value_axis.maximum_scale = 100
ch.value_axis.minimum_scale = 0
ch.value_axis.visible = False
ch.value_axis.has_major_gridlines = False
s.notes_slide.notes_text_frame.text = (
    "11-01-нд урьдчилан зарласан M1ens test дээр 55.0% авсны дараа dev/test-ийн алдаанаас 4 засвар (afx, rules v2, lint, "
    "kpi_fix) нэмж test 78.0% болсон. Эдгээр засвар шинэ асуултад ерөнхийлөгдөх эсэхийг шалгахаар 400 асуултын fresh санг "
    "бэлтгэв. Зохиогч агентууд системийн код, үр дүн, gold SQL-ийг үзээгүй (давхардлаас сэргийлж dev/test-ийн англи текстийг "
    "өгсөн); өөр агентууд gold-ийг сохроор хянаж 56 бичлэг засав. Test дээр 78% авсан систем fresh дээр 45.8% авсан нь "
    "засварууд ерөнхийлөгдөөгүйг харуулав. Хүндрэлийн хувь нь хариулах асуултынх (хэцүү 10/63).")
new.append(s)

# --- B. Алдааны шалтгаан ----------------------------------------------------------------------------------------
s = new_slide("Fresh-ийн алдааны 92% нь SQL загвараас")
cd = CategoryChartData()
cd.categories = ["SQL загвар — 172 (92%)", "Орчуулга — 15 (8%)"]
cd.add_series("Алдаа", (172, 15))
gf = s.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Inches(1.02), Inches(1.25), Inches(5.0), Inches(4.4), cd)
ch = gf.chart
style_chart(ch, 14)
ch.has_title = False
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(14)
pl = ch.plots[0]
pl.has_data_labels = False
for k, col in enumerate((NAVY, GOLD)):
    pt = pl.series[0].points[k]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = col
text(s, 1.12, 5.8, 4.9, 0.8, ["M1a-ийн fresh дээрх 187 буруу хариулт (2 агент ангилсан);", "буруу хариултын 156/171-д gold хүснэгт prompt-д бий"],
     size=14, color=MUTED)
box(s, 6.4, 1.3, 5.85, 5.35)
text(s, 6.65, 1.42, 5.4, 0.5, "SQL загварын алдааны төрөл (fresh)", size=20, bold=True, color=NAVY)
rows = [("DISTINCT, харьцаа", 32), ("Буруу багана, join", 31), ("Татгалзал (SQLite огноо)", 28), ("Шүүлт, код ↔ нэр", 24),
        ("CTE, window", 16), ("KPI-ийн томьёо", 15), ("Гаралтын хэлбэр", 14), ("Огноо", 12)]
mx = 32
for i, (lab, n) in enumerate(rows):
    yy = 1.98 + i * 0.52
    text(s, 6.65, yy, 3.1, 0.48, lab, size=15, anchor=MSO_ANCHOR.MIDDLE)
    bw = 1.75 * n / mx
    box(s, 9.8, yy + 0.08, bw, 0.32, NAVY, MSO_SHAPE.RECTANGLE)
    text(s, 9.85 + bw, yy, 0.6, 0.48, str(n), size=15, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
text(s, 6.65, 6.15, 5.4, 0.45, "→ Шийдэл: өөрийн DB-ийн өгөгдлөөр сургах", size=16, bold=True, color=AMBER)
s.notes_slide.notes_text_frame.text = (
    "Хайлт асуудал биш байв: буруу хариултын 156/171-д gold-ийн бүх хүснэгт prompt-д орсон. M1a-ийн 187 алдааны 172 (92%) нь "
    "Arctic загвар манай DB-ийн онцлогийг (DISTINCT, enum код, KPI, PostgreSQL огноо) мэдэхгүйгээс, 15 нь орчуулгаас. Arctic-R1-7B нь BIRD/Spider (SQLite) дээр "
    "сурсан бөгөөд D2-ийн сургалтад өөрийн DB-ийн жишээ бараг ороогүй (344 жишээ 16 мянган токеноос урт тул хасагдсан).")
new.append(s)

# --- C. Сургалтын 3 шат ------------------------------------------------------------------------------------------
s = new_slide("Өөрийн DB-ийн өгөгдлөөр 3 шат сургалт")
rows = [["", "d5", "d6", "d7"],
        ["Шинэ асуулт", "2 552 (загвар 1 485, BIRD 930, гар 137)", "860 → шалгалт 749 → 740", "625 → шалгалт 568"],
        ["Сургалтын мөр", "5 010 (2 203 prompt)", "1 028 (+48 хяналт)", "797"],
        ["Rejection sampling", "D2, 8 хувилбар, T = 0.8", "d5: 247 шийдээгүй → 231 нөхөв", "d6: 568-аас 336 шийдэв"],
        ["Суурь загвар", "D2 нэгтгэсэн", "d5 нэгтгэсэн", "d6 нэгтгэсэн"],
        ["GPU, арга", "A100, LoRA bf16", "A100, LoRA (checkpoint-100)", "Kaggle 2×T4, QLoRA fp16"],
        ["Train loss", "0.249", "—", "0.130 (5.2 цаг)"],
        ["Fresh+test нийт зөв", "363 (60.5%)", "379 (63.2%)", "397 (66.2%)"]]
table(s, 1.12, 1.3, 11.1, rows, [2.7, 2.8, 2.8, 2.8], size=15, hi_rows=(7,), row_h=0.56)
text(s, 1.12, 5.95, 11.1, 0.75, ["Бүх gold SQL-ийг DB дээр гүйцэтгэж шалгасан; dev, test, fresh, fresh2-той n-gram ба үр дүнгийн hash-аар",
                                 "давхардлыг хассан. d7: олон алхамт 20%, харьцаа 15%, огноо 15%, статистик 10%, бусад 4 чадвар тус бүр 10%."],
     size=14, color=MUTED)
s.notes_slide.notes_text_frame.text = (
    "Сургалт бүр өмнөх adapter-ыг суурь загварт нэгтгэсний дараа хийгдсэн: D2 → d5 → d6 → d7. Rejection sampling: загвараар "
    "хэд хэдэн хувилбар үүсгэж, gold-той ижил үр дүнтэйг нь сургалтад авна; нэг ч зөвгүй бол gold-оор чиглүүлсэн reasoning бичүүлнэ. "
    "d7-г Modal-ийн кредит дууссан тул Kaggle-ийн үнэгүй 2×T4 дээр QLoRA-аар сургав.")
new.append(s)

# --- D. Явц 56.5 → 70.2 -------------------------------------------------------------------------------------------
s = new_slide("Fresh+test: 56.5% → 70.2% (зорилт 68%)")
cats = ["Чуулга\n+засвар", "Rules v3", "d5", "d5\nчуулга", "d6", "d7", "d7 + 8\nхувилбар"]
vals = [339, 360, 363, 368, 379, 397, 421]
cd = CategoryChartData()
cd.categories = cats
cd.add_series("Нийт зөв (%)", [round(v / 6, 1) for v in vals])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1.02), Inches(1.2), Inches(7.9), Inches(4.9), cd)
ch = gf.chart
style_chart(ch, 14)
ch.has_legend = False
pl = ch.plots[0]
pl.gap_width = 55
pl.has_data_labels = True
pl.data_labels.number_format = '0.0"%"'
pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(14)
pl.data_labels.font.bold = True
ser = pl.series[0]
ser.format.fill.solid()
ser.format.fill.fore_color.rgb = GREY
for k in range(len(vals)):
    pt = ser.points[k]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = GOLD if k == len(vals) - 1 else (NAVY if k in (2, 4, 5) else GREY)
ch.value_axis.minimum_scale = 0
ch.value_axis.maximum_scale = 80
ch.value_axis.visible = False
ch.value_axis.has_major_gridlines = False
text(s, 1.12, 6.12, 7.8, 0.6, "fresh 400 + test 200; хөх = сургалт, шар = эцсийн; зорилт 68% = 408 асуулт", size=14, color=MUTED)
box(s, 9.22, 1.3, 3.0, 5.35)
items = [("+21", "Rules v3 (бүдэг үгэнд\nтодруулга)"), ("+37", "d5–d7 сургалт\n(+ d5 чуулга)"), ("+24", "8 хувилбар, засвар 2,\nхувилбарын шүүлт")]
for i, (big, lab) in enumerate(items):
    yy = 1.45 + i * 1.7
    text(s, 9.42, yy, 2.6, 0.7, big, size=36, bold=True, color=NAVY)
    text(s, 9.42, yy + 0.72, 2.7, 0.8, lab.split("\n"), size=15, color=MUTED)
s.notes_slide.notes_text_frame.text = (
    "11-04-ний чуулга fresh+test 339/600 (56.5%). Rules v3 нь зөвхөн хоёрдмол асуултыг сайжруулсан (+21). Өөрийн DB-ийн "
    "өгөгдлөөр 3 шат сургалт +37 асуулт (чуулгатай алхмыг оруулбал), d7 + 8 хувилбарын санал хураалт ба хувилбарын шүүлт +24 "
    "(шүүлтгүйгээр +15). Эцэст нь 421/600 = 70.2%. Rules v3-ын үгсийг fresh-ийг харж бичсэн бөгөөд энэ дүрэм fresh-ийн 22 "
    "хоёрдмол асуултад ажилласан; түүнгүйгээр 401/600 = 66.8%. Хариулах боломжтой асуултаар 302/455 = 66.4%.")
new.append(s)

# --- E. McNemar ---------------------------------------------------------------------------------------------------
s = new_slide("Аль алхам бодит ахиц вэ (McNemar)")
G = True
rows = [["Харьцуулалт", "fresh нийт", "fresh хариулах", "test нийт", "test хариулах"],
        ["D2 → d5 (ганц загвар)", "—", ("+36 / −17, p = 0.013", G), "—", "+15 / −8, p = 0.21"],
        ["Rules v3", "182 → 204", "132 → 132", "156 → 156", "108 → 108"],
        ["d5 → d6", "+30 / −20, p = 0.20", "138 → 149", "+14 / −8, p = 0.29", "109 → 114"],
        ["d6 → d7", ("+38 / −20, p = 0.025", G), "149 → 163", "+9 / −9, p = 1.0", "114 → 114"],
        ["d7 → 8 хувилбар (шүүлтгүй)", "+26 / −15, p = 0.12", ("+26 / −12, p = 0.034", G), "+9 / −5, p = 0.42", "+9 / −4, p = 0.27"],
        ["d7 → 8 хувилбар + шүүлт", ("+32 / −13, p = 0.007", G), ("+31 / −11, p = 0.003", G), "+10 / −5, p = 0.30", "+9 / −4, p = 0.27"]]
rows = [[(c[0].replace("p = ", "p\u00a0=\u00a0"), c[1]) if isinstance(c, tuple) else c.replace("p = ", "p\u00a0=\u00a0") for c in r] for r in rows]
table(s, 1.12, 1.3, 11.1, rows, [3.1, 2.0, 2.0, 2.0, 2.0], size=14, row_h=0.55)
box(s, 1.12, 5.25, 5.4, 1.4, CREAM)
text(s, 1.32, 5.33, 5.0, 1.25, [[("Fresh: ", {"bold": True}), ("d5, d7 (нийт), 8 хувилбар (ногоон)", {})],
                                 [("Test: ", {"bold": True}), ("ахиц ажиглагдаагүй (d7 +9/−9,", {})],
                                 "8 хувилбар p = 0.30)"], size=16)
box(s, 6.82, 5.25, 5.4, 1.4)
text(s, 7.02, 5.33, 5.0, 1.25, ["+a / −b: шинэ нь зөв, хуучин нь буруу (a)", "ба эсрэгээрээ (b); хоёр талт binomial,",
                                 "засваргүй p"], size=16, color=MUTED)
s.notes_slide.notes_text_frame.text = (
    "McNemar: зөвхөн хоёр систем ялгаатай хариулсан асуултыг тоолно. Fresh дээр d5 (хариулах p = 0.013), d7 (зөвхөн нийт "
    "p = 0.025; хариулах p = 0.070), 8 хувилбарын санал хураалт (шүүлтгүй хариулах p = 0.034; шүүлттэй 0.003) ач холбогдолтой. Rules v3 хариулах боломжтой асуултын тоог өөрчлөөгүй — "
    "зөвхөн хоёрдмол асуултад тодруулга асуусан. Test дээр сайжрах зай бага.")
new.append(s)

# --- F. Домэйн ба хүндрэл -------------------------------------------------------------------------------------------
s = new_slide("Fresh: домэйн бүрт ахисан (%)")
doms = ["Хүсэлт", "Барагдуулалт", "Холимог", "Харилцагч", "Хадгаламж", "GL, чиг хандлага", "Зээл", "Төлбөр"]
a = [36, 24, 21, 30, 26, 23, 25, 19]
b = [38, 35, 28, 34, 32, 34, 28, 26]
cd = CategoryChartData()
cd.categories = doms
cd.add_series("Эхлэл (M1ensv3)", [x * 2 for x in a])
cd.add_series("Эцсийн (M1s7e_v3f)", [x * 2 for x in b])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(1.02), Inches(1.2), Inches(8.0), Inches(5.0), cd)
ch = gf.chart
style_chart(ch, 14)
ch.category_axis.reverse_order = True
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.TOP
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(14)
pl = ch.plots[0]
pl.gap_width = 45
pl.overlap = 0
pl.has_data_labels = True
pl.data_labels.number_format = '0'
pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(12)
for k, col in enumerate((GREY, NAVY)):
    pl.series[k].format.fill.solid()
    pl.series[k].format.fill.fore_color.rgb = col
ch.value_axis.minimum_scale = 0
ch.value_axis.maximum_scale = 90
ch.value_axis.visible = False
ch.value_axis.has_major_gridlines = False
text(s, 1.12, 6.2, 7.9, 0.5, "Домэйн бүрт 50 асуулт; хамгийн их ахиц: GL +22, барагдуулалт +22, холимог +14, төлбөр +14 хувь", size=13, color=MUTED)
box(s, 9.32, 1.3, 2.9, 5.35)
text(s, 9.52, 1.42, 2.6, 0.5, "Хүндрэлээр (fresh)", size=18, bold=True, color=NAVY)
for i, (lab, n, x0, x1) in enumerate([("Хялбар", 105, 77, 85), ("Дунд", 232, 117, 152), ("Хэцүү", 63, 10, 18)]):
    yy = 2.0 + i * 1.5
    text(s, 9.52, yy, 2.6, 0.45, f"{lab} ({n})", size=16, color=MUTED)
    text(s, 9.52, yy + 0.42, 2.6, 0.8, [[(f"{100 * x0 / n:.0f}% → ", {"size": 20, "color": MUTED}),
                                          (f"{100 * x1 / n:.0f}%", {"size": 30, "bold": True, "color": NAVY})]])
text(s, 9.52, 6.05, 2.6, 0.55, "Хэцүү асуулт сул хэвээр", size=14, bold=True, color=AMBER)
s.notes_slide.notes_text_frame.text = (
    "Fresh-ийн 8 домэйн бүрт эцсийн систем эхлэлээс илүү. Хамгийн их ахиц GL ба чиг хандлага, "
    "барагдуулалт. Хэцүү асуулт 16% → 29% болсон ч хамгийн сул хэсэг хэвээр; дараагийн сургалтын бай.")
new.append(s)

# --- G. Эцсийн дүн, өртөг, хүчинтэй байдал -------------------------------------------------------------------------
s = new_slide("Эцсийн систем M1s7e: дүн ба хязгаар")
for i, (big, lab, fill, fc) in enumerate([("70.2%", "fresh+test (421/600)", NAVY, WHITE), ("63.8%", "fresh (255/400)", CARD, NAVY),
                                          ("83.0%", "test (166/200)", CARD, NAVY), ("66.4%", "хариулах боломжтой\n(302/455)", CARD, NAVY)]):
    x = 1.12 + i * 2.82
    box(s, x, 1.3, 2.62, 1.75, fill)
    text(s, x, 1.38, 2.62, 0.8, big, size=36, bold=True, color=fc, align=PP_ALIGN.CENTER)
    text(s, x + 0.1, 2.2, 2.42, 0.8, lab.split("\n"), size=15, color=WHITE if fill == NAVY else MUTED, align=PP_ALIGN.CENTER)
cards = [("Үлдсэн алдаа (fresh, хариулах 121)", ["110 — хариулсан ч буруу SQL", "6 — татгалзсан", "5 — шүүлт бүгдийг хассан"]),
         ("Тооцооллын өртөг (2×T4)", ["52 с/асуулт (4 зэрэгцээ)", "хүлээлт: p50 78 с, p95 708 с", "нэг үүсгэлттэй M1s7_v3: −4.0 хувь"]),
         ("Хүчинтэй байдал", ["Сонголтыг fresh/test-ээр хийсэн", "rules v3-гүйгээр 66.8%", "→ fresh2 (304) дээр нэг удаа"])]
for i, (h, ls) in enumerate(cards):
    x = 1.12 + i * 3.76
    box(s, x, 3.3, 3.58, 3.35, CREAM if i == 2 else CARD)
    text(s, x + 0.18, 3.42, 3.25, 0.85, h, size=18, bold=True, color=NAVY)
    text(s, x + 0.18, 4.35, 3.25, 2.2, ls, size=16)
s.notes_slide.notes_text_frame.text = (
    "M1s7e = d7 загвар + асуулт бүрт 8 хувилбар + алдаатай SQL-ийг 2 удаа засах + гүйцэтгэлийн үр дүнгээр санал хураах. "
    "Гол хэмжүүрийг (M1s7e_v3f) үр дүнг харахаас өмнө тогтоосон. Rules v3-ын үгс ба d7-ийн өгөгдлийн хувиарлалтыг fresh-ийг харж "
    "сонгосон тул 70.2% бага зэрэг өөдрөг байж болно; бие даасан дүнг битүүмжилсэн fresh2 (304 асуулт) дээр нэг удаа хэмжинэ.")
new.append(s)

# --- 13-р слайдын дараа байрлуулах ------------------------------------------------------------------------------
lst = prs.slides._sldIdLst
ids = list(lst)
added = ids[-len(new):]
for el in added:
    lst.remove(el)
for k, el in enumerate(added):
    lst.insert(13 + k, el)


# --- Хуучин слайдын шинэчлэл ----------------------------------------------------------------------------------
def set_text(shape, new_text):
    p = shape.text_frame.paragraphs[0]
    runs = p.runs
    runs[0].text = new_text
    for r in runs[1:]:
        r.text = ""
    for extra in shape.text_frame.paragraphs[1:]:
        for r in extra.runs:
            r.text = ""


def find(slide, starts):
    for sh in slide.shapes:
        if sh.has_text_frame and sh.text_frame.text.startswith(starts):
            return sh
    raise KeyError(starts)


S = list(prs.slides)
hyp, concl, future = S[13 + len(new)], S[15 + len(new)], S[17 + len(new)]
set_text(find(hyp, "Нэмэлт сургалт"), "Өөрийн DB-ийн өгөгдлөөр сургалт: fresh d5 p = 0.013 (хариулах); test-д ахицгүй")
badge = find(hyp, "Батлагдаагүй")
set_text(badge, "Хэсэгчлэн")
badge.fill.fore_color.rgb = AMBER
hyp.notes_slide.notes_text_frame.text = (
    "Таамаглалын биелэлт (45 с).\n«H1 батлагдсан: RAG 12 хувь нэмсэн нь 10 хувийн босгоос их. H2 хэсэгчлэн: орчуулга dev дээр "
    "ижил кодоор 7.7 хувь нэмж ач холбогдолтой (p = 0.013), test дээр дангаар нь хэмжээгүй. H3 хэсэгчлэн: dev/test дээр RAG "
    "prompt-оор нэмж сургах нь ялгаагүй (82 → 81), харин шинэ 400 асуултын fresh дээр өөрийн DB-ийн өгөгдлөөр сургасан d5 "
    "хариулах боломжтой асуултад D2-оос +36/−17, p = 0.013 илүү; test дээр ахиц ажиглагдаагүй, d5-ийн чадварын бүлгийг fresh-ийн "
    "алдаанаас сонгосон. H4 хэсэгчлэн: санал хураалт хариулах боломжтой асуултад ач холбогдолтой (test M1a → M1ens +10/−1, "
    "p = 0.012; fresh 8 хувилбар +26/−12, p = 0.034), нийт асуултад ялгаа нь санамсаргүй байж болохуйц.»")
set_text(find(concl, "55.0%"), "70.2%")
set_text(find(concl, "test олонлогийн зөв"), "fresh+test зөв хариулт (M1s7e)")
set_text(find(concl, "500"), "900")
set_text(find(concl, "асуулттай монгол"), "асуулттай үнэлгээ (+ fresh2 304)")
concl.notes_slide.notes_text_frame.text = (
    "Дүгнэлт (45 с).\n«11-01-нд урьдчилан зарласан чуулга M1ens test дээр 55.0% (хариулах 59.6%) авсан. Дараа нь системд "
    "харагдаагүй 400 асуултын fresh сан бэлтгэж, өөрийн DB-ийн өгөгдлөөр 3 шат сургаж, 8 хувилбарын санал хураалт, шүүлт, "
    "тодруулгын дүрэм нэмэхэд fresh+test 600 асуултад 70.2% хүрсэн; fresh-ийг харж бичсэн дүрэмгүйгээр 66.8%. Сонголтыг "
    "fresh/test-ээр хийсэн тул бие даасан эцсийн дүнг битүүмжилсэн fresh2 (304) дээр нэг удаа хэмжинэ. Үнэлгээний сан нийт "
    "900 (+ fresh2 304) асуулттай. Санхүүгийн хэллэгт сургасан орчуулагч (chrF++ 53.5 → 74.8) ба туршилтын систем "
    "бүтээсэн; өгөгдөл байгууллагаас гадагш гардаггүй.»")
set_text(find(future, "Өөрийн өгөгдлөөр сургах"), "Fresh2 дээр эцсийн хэмжилт")
set_text(find(future, "Өөрийн DB-ийн жишээг"), "Битүүмжилсэн 304 асуултад M1s7e-ийг нэг удаа хэмжих; хэцүү асуултыг онилж дахин сургах")
set_text(find(future, "5 тохиргооны санал"), "8 хувилбараас зөвийг 352/455 олдог ч 302-ыг сонгодог — сонгогч сургах")
future.notes_slide.notes_text_frame.text = (
    "Цаашид хийгдэх ажлууд (40 с).\n«Нэгдүгээрт, 8 хувилбарын аль нэг нь зөв байсан асуулт 352/455 (77.4%) байхад санал хураалт "
    "302-ыг сонгодог тул сонгогч сургах. Хоёрдугаарт, салбар, бүтээгдэхүүний нэр, кодыг орчуулгад алдахгүй хамгаалах. "
    "Гуравдугаарт, битүүмжилсэн fresh2 (304) дээр эцсийн загварыг нэг удаа хэмжиж, хэцүү асуултыг онилж дахин сургах. "
    "Дөрөвдүгээрт, бодит байгууллагын хамгаалалттай хуулбар дээр турших; одоо асуулт бүрт дунджаар 52 с, p95 708 с зарцуулдаг "
    "хугацааг багасгах.»")

prs.save(OUT)
print("saved", OUT, "slides", len(prs.slides))
