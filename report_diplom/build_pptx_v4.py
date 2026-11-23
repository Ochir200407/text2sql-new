"""v3 слайдаас v4: fresh3-ийн эцсийн дүн (20, 23, 25-р слайд + тэмдэглэл). python build_pptx_v4.py <v3.pptx> <v4.pptx>"""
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


# ---- 20: Эцсийн систем M1s7e ----
s = prs.slides[19]
set_paras(shape(s, 27),
          ["Сонголтыг fresh/test-ээр хийсэн", "битүүмжилсэн fresh2: 56.6%", "d8 сургалт + fresh3: 57.6%", "→ зорилт 68% биелээгүй"],
          expect=["Сонголтыг fresh/test-ээр хийсэн", "битүүмжилсэн fresh2: 56.6%", "→ зорилт 68% биелээгүй"])
set_notes(s, "бие даасан дүнг битүүмжилсэн fresh2 (304 асуулт) дээр нэг удаа хэмжинэ.",
          "бие даасан дүнг битүүмжилсэн fresh2 (304 асуулт) дээр нэг удаа хэмжихэд 56.6% (172/304) гарсан. Дараа нь fresh2-ийн сул "
          "талыг (хэцүү, олон домэйн холилдсон асуулт) онилсон дөрөв дэх шат сургалт (d8; 512 асуулт) хийсэн: fresh+test дээр "
          "загварын гаралт сайжирсан (p = 0.008) боловч санал хураалт, шүүлтийн дараа 425 ба 421 (p = 0.64). Урьдчилан тогтоосон "
          "дүрмээр d8-ийг сонгож, өөр битүүмжилсэн fresh3 (304) дээр нэг удаа хэмжихэд 57.6% (175/304; CI95 51.9–63.0) гарсан — "
          "fresh2-ийн дүнтэй давхцаж байна. Иймд шинэ асуулт дээрх нарийвчлал 57 орчим хувь, 68%-ийн зорилт биелээгүй.")

# ---- 23: Дүгнэлт ----
s = prs.slides[22]
set_paras(shape(s, 8), ["57.6%"], expect=["56.6%"])
set_paras(shape(s, 9), ["fresh3 эцсийн дүн (fresh2 56.6%; fresh+test 70.8%)"], expect=["fresh2 эцсийн дүн (fresh+test 70.2%)"])
set_paras(shape(s, 11), ["1 508"], expect=["1 204"])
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
          "хэрэглээний үеийнхтэй ижил MADLAD-ийн орчуулгыг өгсөн. Загварын түүхий гаралт сайжирсан (fresh+test, p = 0.008) "
          "боловч 8 хувилбарын санал хураалт ба шүүлтийн дараа d7-тэй ялгаагүй (425 ба 421, p = 0.64).")

prs.save(dst)
print("saved", dst, "slides", len(prs.slides))
