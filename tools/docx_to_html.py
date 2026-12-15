# -*- coding: utf-8 -*-
"""把隐私政策 Word 文档转换为适合官网发布的独立 HTML 页面。

保持文档内容与顺序不变，仅做版式映射：
  - 加粗大字号居中段  -> <h1>
  - 前言 / 一、 / 附录 -> <h2>
  - 加粗的（一）…     -> <h3>
  - 加粗居中"表 X …"  -> 表题 <p class="caption">
  - 其余              -> <p>
  - 表格              -> <table>，首行为表头；跳过无内容的空表
用法：python3 tools/docx_to_html.py <输入.docx> <输出.html>
"""
import sys, os, re, html
from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

H2_PAT = re.compile(r"^(前言|附录[一二三四五六七八九十]+|[一二三四五六七八九十]+、)")
H3_PAT = re.compile(r"^（[一二三四五六七八九十]+）")
def is_bold(p):
    runs = [r for r in p.runs if r.text.strip()]
    return bool(runs) and all(r.bold for r in runs)


def inline_html(text):
    """仅做 HTML 转义，保持文本与原文完全一致（不做代码高亮，避免半个方法名被截断）。"""
    return html.escape(text, quote=False)


def table_rows(t):
    rows = []
    for r in t.rows:
        cells = [c.text.strip().replace("\n", " ") for c in r.cells]
        rows.append(cells)
    return rows


def table_is_empty(rows):
    return all(not any(c for c in row) for row in rows)


def cell_html(rows):
    if not rows:
        return ""
    head, body = rows[0], rows[1:]
    css = "meta" if (len(head) == 2 and head[0] == "项目") else "data"
    out = ['<div class="table-scroll"><table class="%s">' % css, "<thead><tr>"]
    for h in head:
        out.append("<th>%s</th>" % inline_html(h))
    out.append("</tr></thead><tbody>")
    for row in body:
        if not any(c for c in row):
            continue  # 跳过全空行
        out.append("<tr>")
        for c in row:
            out.append("<td>%s</td>" % inline_html(c))
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "\n".join(out)


CSS = """
:root{--fg:#1f2328;--muted:#57606a;--line:#d8dee4;--th:#f2f4f6;--code:#f6f8fa;}
*{box-sizing:border-box}
body{margin:0;background:#fff;color:var(--fg);
  font:16px/1.9 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB",
  "Microsoft YaHei","Source Han Sans SC","Noto Sans CJK SC",sans-serif;
  -webkit-text-size-adjust:100%}
.wrap{max-width:880px;margin:0 auto;padding:48px 24px 96px}
h1{font-size:26px;line-height:1.5; text-align:center;margin:0 0 28px;letter-spacing:.5px}
h2{font-size:19px;line-height:1.6;margin:38px 0 10px;padding-bottom:6px;
  border-bottom:1px solid var(--line)}
h3{font-size:16px;line-height:1.7;margin:22px 0 6px;color:#24292f}
p{margin:0 0 10px;text-align:justify}
.caption{text-align:center;font-weight:600;font-size:14px;color:var(--muted);
  margin:20px 0 6px;text-align:center}
.table-scroll{overflow-x:auto;margin:0 0 18px}
table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.75}
th,td{border:1px solid var(--line);padding:9px 12px;vertical-align:top;text-align:left}
th{background:var(--th);font-weight:600;white-space:nowrap}
table.meta td:first-child{width:120px;background:var(--th);font-weight:600;white-space:nowrap}
code{background:var(--code);border-radius:4px;padding:1px 5px;font-size:13px;
  font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.sign{margin-top:48px;text-align:right;color:var(--fg)}
.sign p{text-align:right;margin:0 0 6px}
@media(max-width:640px){
  .wrap{padding:28px 16px 64px}
  h1{font-size:21px}
  h2{font-size:17px}
  body{font-size:15px}
}
@media print{
  .wrap{max-width:none;padding:0}
  h2{page-break-after:avoid}
  table,.table-scroll{page-break-inside:auto}
  tr{page-break-inside:avoid}
}
"""


def convert(src, dst, page_title=None):
    doc = Document(src)
    parts = []
    pending_sign = False

    for ch in doc.element.body.iterchildren():
        if ch.tag == qn("w:p"):
            p = Paragraph(ch, doc)
            text = p.text.strip()
            if not text:
                continue
            bold = is_bold(p)
            center = p.alignment is not None and int(p.alignment) == 1
            right = p.alignment is not None and int(p.alignment) == 2

            # 标题：最大字号、加粗、居中
            if bold and center and any(
                    (r.font.size and r.font.size.pt >= 16) for r in p.runs if r.text.strip()):
                parts.append("<h1>%s</h1>" % inline_html(text))
                continue

            # 表题
            if bold and center and text.startswith("表"):
                parts.append('<p class="caption">%s</p>' % inline_html(text))
                continue

            # 落款（右对齐）
            if right:
                pending_sign = True
                parts.append("@@SIGN@@%s" % inline_html(text))
                continue

            if H2_PAT.match(text):
                parts.append("<h2>%s</h2>" % inline_html(text))
                continue

            if bold and H3_PAT.match(text):
                parts.append("<h3>%s</h3>" % inline_html(text))
                continue

            parts.append("<p>%s</p>" % inline_html(text))

        elif ch.tag == qn("w:tbl"):
            t = Table(ch, doc)
            rows = table_rows(t)
            if table_is_empty(rows):
                continue  # 跳过删除遗留的空表
            parts.append(cell_html(rows))

    # 合并落款
    out_html = "\n".join(x for x in parts if not x.startswith("@@SIGN@@"))
    signs = [x[len("@@SIGN@@"):] for x in parts if x.startswith("@@SIGN@@")]
    if signs:
        out_html += '\n<div class="sign">\n' + "\n".join(
            "<p>%s</p>" % s for s in signs) + "\n</div>"

    title = page_title or (doc.paragraphs[0].text.strip() if doc.paragraphs else "隐私政策")

    page = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<style>%s</style>
</head>
<body>
<div class="wrap">
%s
</div>
</body>
</html>
""" % (html.escape(title), CSS, out_html)

    with open(dst, "w", encoding="utf-8") as f:
        f.write(page)
    return dst


if __name__ == "__main__":
    src = sys.argv[1]
    dst = sys.argv[2]
    convert(src, dst)
    print("saved:", dst, os.path.getsize(dst), "bytes")
