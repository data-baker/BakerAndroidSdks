# -*- coding: utf-8 -*-
"""把 Markdown 转换成与隐私政策页面风格一致的独立 HTML。

支持本项目用到的 Markdown 子集：
    # ~ #### 标题、表格、``` 代码块、> 引用、- / 1. 列表、
    **加粗**、`行内代码`、--- 分割线、[文字](链接)

用法：python3 tools/md_to_html.py <输入.md> <输出.html> [页面标题]
"""
import sys, re, html, os


def esc(t):
    return html.escape(t, quote=False)


def inline(text):
    """行内元素：先转义，再处理代码、加粗、链接。"""
    spans = []

    def code(m):
        spans.append("<code>%s</code>" % esc(m.group(1)))
        return "\x00%d\x00" % (len(spans) - 1)

    text = re.sub(r"`([^`]+)`", code, text)

    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    # 裸 URL 自动成链
    text = re.sub(r'(?<!["=>])(https?://[^\s<]+)', r'<a href="\1">\1</a>', text)

    return re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], text)


def split_table_row(line):
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def is_sep_row(cells):
    return all(re.fullmatch(r":?-{2,}:?", c or "-") for c in cells)


def convert(md):
    lines = md.split("\n")
    out = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]

        # 代码块
        if line.strip().startswith("```"):
            lang = line.strip().strip("`").strip()
            i += 1
            code = []
            while i < n and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            cls = ' class="lang-%s"' % esc(lang) if lang else ""
            out.append("<pre><code%s>%s</code></pre>" % (cls, esc("\n".join(code))))
            continue

        # 表格
        if line.strip().startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = split_table_row(lines[i])
                if not is_sep_row(cells):
                    rows.append(cells)
                i += 1
            if rows:
                head, body = rows[0], rows[1:]
                css = ' class="meta"' if head[:1] == ["项目"] else ""
                buf = ['<div class="table-scroll"><table%s>' % css]
                buf.append("<thead><tr>" + "".join(
                    "<th>%s</th>" % inline(c) for c in head) + "</tr></thead>")
                buf.append("<tbody>")
                for r in body:
                    buf.append("<tr>" + "".join(
                        "<td>%s</td>" % inline(c) for c in r) + "</tr>")
                buf.append("</tbody></table></div>")
                out.append("\n".join(buf))
            continue

        # 标题
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            lv = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (lv, inline(m.group(2).strip()), lv))
            i += 1
            continue

        # 分割线
        if re.fullmatch(r"-{3,}", line.strip()):
            out.append('<hr class="sep">')
            i += 1
            continue

        # 引用块（合并连续行）
        if line.strip().startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            text = " ".join(x for x in buf if x)
            out.append("<blockquote><p>%s</p></blockquote>" % inline(text))
            continue

        # 无序列表
        if re.match(r"^\s*[-*]\s+", line):
            items = []
            while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*]\s+", "", lines[i]))
                i += 1
            out.append("<ul>" + "".join("<li>%s</li>" % inline(x) for x in items) + "</ul>")
            continue

        # 有序列表
        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(re.sub(r"^\s*\d+\.\s+", "", lines[i]))
                i += 1
            out.append("<ol>" + "".join("<li>%s</li>" % inline(x) for x in items) + "</ol>")
            continue

        # 空行
        if not line.strip():
            i += 1
            continue

        # 普通段落（连续行合并）
        buf = []
        while i < n and lines[i].strip() and not re.match(
                r"^\s*(#{1,6}\s|\||```|>|[-*]\s|\d+\.\s)", lines[i]) and not re.fullmatch(
                r"-{3,}", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % inline(" ".join(buf)))

    return "\n".join(out)


CSS = """
:root{--fg:#1f2328;--muted:#57606a;--line:#d8dee4;--th:#f2f4f6;--code:#f6f8fa;}
*{box-sizing:border-box}
body{margin:0;background:#fff;color:var(--fg);
  font:16px/1.9 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB",
  "Microsoft YaHei","Source Han Sans SC","Noto Sans CJK SC",sans-serif;
  -webkit-text-size-adjust:100%}
.wrap{max-width:880px;margin:0 auto;padding:48px 24px 96px}
h1{font-size:26px;line-height:1.5;text-align:center;margin:0 0 28px;letter-spacing:.5px}
h2{font-size:19px;line-height:1.6;margin:38px 0 10px;padding-bottom:6px;
  border-bottom:1px solid var(--line)}
h3{font-size:16px;line-height:1.7;margin:24px 0 6px;color:#24292f}
h4{font-size:15px;margin:18px 0 6px;color:#24292f}
p{margin:0 0 10px;text-align:justify}
ul,ol{margin:0 0 12px;padding-left:1.6em}
li{margin:0 0 6px}
hr.sep{border:0;border-top:1px solid var(--line);margin:28px 0}
blockquote{margin:12px 0 16px;padding:10px 16px;background:#fafbfc;
  border-left:3px solid var(--line);color:#3d4451}
blockquote p{margin:0}
.table-scroll{overflow-x:auto;margin:0 0 18px}
table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.75}
th,td{border:1px solid var(--line);padding:9px 12px;vertical-align:top;text-align:left}
th{background:var(--th);font-weight:600;white-space:nowrap}
table.meta td:first-child{width:120px;background:var(--th);font-weight:600;white-space:nowrap}
code{background:var(--code);border-radius:4px;padding:1px 5px;font-size:13px;
  font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
pre{margin:0 0 16px;padding:12px 14px;background:var(--code);border-radius:6px;
  overflow-x:auto;line-height:1.6}
pre code{background:none;padding:0;font-size:13px;white-space:pre}
a{color:#0b5fff;text-decoration:none}
a:hover{text-decoration:underline}
@media(max-width:640px){
  .wrap{padding:28px 16px 64px}
  h1{font-size:21px}h2{font-size:17px}
  body{font-size:15px}
}
@media print{
  .wrap{max-width:none;padding:0}
  h2,h3{page-break-after:avoid}
  tr{page-break-inside:avoid}
  pre,blockquote{page-break-inside:avoid}
  a{color:inherit}
}
"""

TEMPLATE = """<!DOCTYPE html>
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
"""


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    page_title = sys.argv[3] if len(sys.argv) > 3 else None
    md = open(src, encoding="utf-8").read()
    if page_title is None:
        m = re.search(r"^#\s+(.+)$", md, re.M)
        page_title = m.group(1).strip() if m else "标贝 Android SDK 合规使用说明"
    body = convert(md)
    open(dst, "w", encoding="utf-8").write(TEMPLATE % (esc(page_title), CSS, body))
    print("saved:", dst, os.path.getsize(dst), "bytes")