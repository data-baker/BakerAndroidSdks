# -*- coding: utf-8 -*-
"""生成整改报告与企业自律承诺函（公文格式：正文三号字、标注页码）。"""
import copy
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BODY_FONT = "宋体"
HEAD_FONT = "黑体"
BODY_SIZE = Pt(16)      # 三号
TABLE_SIZE = Pt(10.5)   # 五号
LINE = Pt(30)


# ---------------------------------------------------------------- 基础工具
def set_run_font(run, name=BODY_FONT, size=BODY_SIZE, bold=False):
    run.font.name = name
    run.font.size = size
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def setup_page(section):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(3.2)
    section.bottom_margin = Cm(3.0)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.6)
    section.footer_distance = Cm(1.8)


def add_page_number(section):
    """页脚居中：第 X 页 共 Y 页"""
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    def field(paragraph, instr, placeholder="1"):
        run = paragraph.add_run()
        set_run_font(run, BODY_FONT, Pt(10.5))
        r = run._r
        f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
        f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
        t = OxmlElement("w:t"); t.text = placeholder
        f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
        for node in (f1, it, f2, t, f3):
            r.append(node)

    run = p.add_run("第 ")
    set_run_font(run, BODY_FONT, Pt(10.5))
    field(p, " PAGE ")
    run = p.add_run(" 页  共 ")
    set_run_font(run, BODY_FONT, Pt(10.5))
    field(p, " NUMPAGES ")
    run = p.add_run(" 页")
    set_run_font(run, BODY_FONT, Pt(10.5))


def title(doc, text, size=Pt(22)):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.line_spacing = Pt(34)
    r = p.add_run(text)
    set_run_font(r, BODY_FONT, size, bold=True)
    return p


def subtitle(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = Pt(30)
    r = p.add_run(text)
    set_run_font(r, BODY_FONT, Pt(14))
    return p


def h1(doc, text, size=BODY_SIZE, font=HEAD_FONT, space_before=Pt(12)):
    """一级标题：默认黑体三号"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = space_before
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = Pt(size.pt * 1.875)
    p.paragraph_format.first_line_indent = Pt(size.pt * 2)
    r = p.add_run(text)
    set_run_font(r, font, size, bold=False)
    return p


def h2(doc, text, size=BODY_SIZE, font=BODY_FONT):
    """二级标题：默认宋体三号加粗"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(size.pt * 1.875)
    p.paragraph_format.first_line_indent = Pt(size.pt * 2)
    r = p.add_run(text)
    set_run_font(r, font, size, bold=True)
    return p


def body(doc, text, indent=True, bold=False, size=BODY_SIZE, line=None):
    """正文段落。line 为空时按字号自动取行距。"""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = line if line is not None else Pt(size.pt * 1.875)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    if indent:
        p.paragraph_format.first_line_indent = Pt(size.pt * 2)
    r = p.add_run(text)
    set_run_font(r, BODY_FONT, size, bold=bold)
    return p


def blank(doc, size=Pt(16)):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = Pt(size.pt)
    p.paragraph_format.space_after = Pt(0)
    return p


def caption(doc, text, size=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = Pt(20)
    r = p.add_run(text)
    set_run_font(r, HEAD_FONT, size if size is not None else Pt(10.5), bold=True)
    return p


def table(doc, headers, rows, widths=None, cap=None):
    """表题置于表格上方，行禁止跨页断开，表头逐页重复。"""
    if cap:
        c = caption(doc, cap)
        c.paragraph_format.keep_with_next = True

    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False

    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = Pt(16)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        set_run_font(r, HEAD_FONT, TABLE_SIZE, bold=True)
        shade(hdr[i], "EDEDED")

    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.line_spacing = Pt(16)
            p.paragraph_format.space_after = Pt(0)
            if i == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            set_run_font(r, BODY_FONT, TABLE_SIZE)

    if widths:
        #固定表格布局，并同时设置 tblGrid 列宽与单元格宽度，
        #否则渲染器会按等分重新分配列宽，导致列宽设置失效。
        tblPr = t._tbl.tblPr
        for old in tblPr.findall(qn("w:tblLayout")):
            tblPr.remove(old)
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tblPr.append(layout)

        for i, w in enumerate(widths):
            t.columns[i].width = Cm(w)
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)

    apply_row_constraints(t)
    return t


def apply_row_constraints(t):
    """首行设为跨页重复表头；所有行禁止在同一页面断开。"""
    for idx, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if idx == 0:
            trPr.append(OxmlElement("w:tblHeader"))


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def hrule(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "000000")
    pbdr.append(bottom)
    pPr.append(pbdr)


def new_doc():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = BODY_FONT
    st.font.size = BODY_SIZE
    st.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    setup_page(doc.sections[0])
    add_page_number(doc.sections[0])
    return doc
