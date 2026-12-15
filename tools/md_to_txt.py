# -*- coding: utf-8 -*-
"""把 docs/合规使用说明.md 转成 AAR 内置的纯文本版本。

去掉 Markdown 语法（标题井号、表格竖线、加粗、行内代码），
表格转为「单元格 —— 单元格」的阅读格式，保持缩进与空行结构。

用法：python3 tools/md_to_txt.py docs/合规使用说明.md voiceconvert/src/main/res/raw/voiceconvert_compliance.txt
"""
import sys, io, re


def table_to_lines(rows):
    """把 markdown 表格转成纯文本行。rows[0] 为表头，其余为数据行。"""
    out = []
    header = [clean_inline(c) for c in rows[0]]
    body = rows[1:]
    if not body:
        return out
    for r in body:
        pairs = []
        for i, cell in enumerate(r):
            name = header[i] if i < len(header) else ""
            cell = clean_inline(cell)
            if cell and cell != "—":
                pairs.append("%s：%s" % (name, cell) if name else cell)
        if pairs:
            out.append("· " + "；".join(pairs))
    return out


def convert(md_text):
    lines = md_text.split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]

        # 表格块
        if line.strip().startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                # 跳过分隔行 |---|---|
                if not all(re.fullmatch(r":?-{2,}:?", c or "-") for c in cells):
                    block.append(cells)
                i += 1
            out.extend(table_to_lines(block))
            out.append("")
            continue

        # 标题
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
            if level == 1:
                out.append(text)
                out.append("=" * min(len(text) * 2, 40))
            else:
                out.append("")
                out.append(text)
            i += 1
            continue

        # 代码块：去掉围栏，内容原样缩进保留
        if line.strip().startswith("```"):
            lang = line.strip().strip("`").strip()
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append("    " + lines[i].rstrip())
                i += 1
            i += 1  # 跳过结束围栏
            if lang:
                out.append("")
            out.extend(code)
            out.append("")
            continue

        # 引用块
        if line.strip().startswith(">"):
            text = line.strip().lstrip(">").strip()
            if text:
                out.append("  " + clean_inline(text))
            i += 1
            continue

        # 分割线
        if re.fullmatch(r"-{3,}", line.strip()):
            out.append("")
            out.append("-" * 40)
            i += 1
            continue

        out.append(clean_inline(line))
        i += 1

    # 压缩多余空行
    result = []
    for ln in out:
        if ln.strip() == "" and result and result[-1].strip() == "":
            continue
        result.append(ln.rstrip())
    return "\n".join(result).strip() + "\n"


def clean_inline(text):
    """去掉行内 markdown 标记。"""
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return text


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    md = io.open(src, encoding="utf-8").read()
    io.open(dst, "w", encoding="utf-8").write(convert(md))
    print("saved:", dst)