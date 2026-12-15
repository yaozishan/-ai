"""简易 markdown -> HTML 转换（不依赖第三方库），生成可打印 PDF 的 HTML。"""
import re

def md_to_html(md: str) -> str:
    lines = md.split("\n")
    out = []
    i = 0
    in_code = False
    code_buf = []
    in_table = False
    table_rows = []

    def flush_table():
        nonlocal table_rows, in_table
        if not table_rows:
            return
        out.append('<table>')
        for ri, row in enumerate(table_rows):
            tag = 'th' if ri == 0 else 'td'
            cells = [c.strip() for c in row.split('|')[1:-1]]
            out.append('<tr>' + ''.join(f'<{tag}>{c}</{tag}>' for c in cells) + '</tr>')
        out.append('</table>')
        table_rows = []
        in_table = False

    while i < len(lines):
        line = lines[i]
        # 代码块
        if line.strip().startswith('```'):
            if in_code:
                out.append('<pre>' + '\n'.join(code_buf) + '</pre>')
                code_buf = []
                in_code = False
            else:
                flush_table()
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(line)
            i += 1
            continue
        # 表格
        if '|' in line and line.strip().startswith('|'):
            if line.strip().replace('|', '').replace('-', '').replace(' ', '') == '':
                i += 1
                continue
            in_table = True
            table_rows.append(line)
            i += 1
            continue
        else:
            flush_table()
        # 分隔线
        if line.strip() == '---' or line.strip() == '':
            if line.strip() == '---':
                out.append('<hr>')
            else:
                out.append('')
            i += 1
            continue
        # 标题
        m = re.match(r'^(#{1,4})\s+(.*)', line)
        if m:
            level = len(m.group(1))
            out.append(f'<h{level}>{inline(m.group(2))}</h{level}>')
            i += 1
            continue
        # 引用
        if line.startswith('>'):
            out.append(f'<blockquote>{inline(line[1:].strip())}</blockquote>')
            i += 1
            continue
        # 无序列表
        if re.match(r'^[-*]\s', line):
            out.append(f'<li>{inline(line[2:].strip())}</li>')
            i += 1
            continue
        # 有序列表
        m = re.match(r'^(\d+)\.\s+(.*)', line)
        if m:
            out.append(f'<li>{m.group(1)}. {inline(m.group(2))}</li>')
            i += 1
            continue
        # 普通段落
        out.append(f'<p>{inline(line)}</p>')
        i += 1
    flush_table()
    if in_code and code_buf:
        out.append('<pre>' + '\n'.join(code_buf) + '</pre>')
    return '\n'.join(out)

def inline(s: str) -> str:
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'`(.+?)`', r'<code>\1</code>', s)
    return s

md = open(r'C:\Users\lenovo\Desktop\课程设计说明书.md', encoding='utf-8').read()
body = md_to_html(md)

html = f"""<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8"><title>课程设计说明书</title>
<style>
@page {{ size: A4; margin: 1.8cm; }}
body {{ font-family: 'Microsoft YaHei', sans-serif; line-height: 1.75; color: #222; max-width: 760px; margin: 0 auto; padding: 30px; font-size: 14px; }}
h1 {{ color: #4f46e5; border-bottom: 3px solid #4f46e5; padding-bottom: 8px; font-size: 21px; }}
h2 {{ color: #4f46e5; margin-top: 28px; font-size: 17px; border-left: 4px solid #4f46e5; padding-left: 10px; }}
h3 {{ color: #6366f1; font-size: 15px; margin-top: 18px; }}
h4 {{ color: #6366f1; font-size: 14px; margin-top: 14px; }}
table {{ border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 12.5px; }}
th, td {{ border: 1px solid #ddd; padding: 6px 8px; text-align: left; }}
th {{ background: #f3f4f6; }}
tr:nth-child(even) {{ background: #fafafa; }}
code, pre {{ background: #f5f5f5; padding: 2px 5px; border-radius: 3px; font-size: 12.5px; font-family: Consolas, monospace; }}
pre {{ padding: 10px; overflow-x: auto; line-height: 1.5; white-space: pre-wrap; }}
blockquote {{ border-left: 4px solid #a78bfa; margin: 8px 0; padding: 8px 16px; background: #f5f3ff; color: #555; }}
li {{ margin: 3px 0; }}
hr {{ border: none; border-top: 1px solid #e5e7eb; margin: 24px 0; }}
p {{ margin: 6px 0; }}
</style></head><body>
{body}
</body></html>"""

open(r'C:\Users\lenovo\Desktop\课程设计说明书.html', 'w', encoding='utf-8').write(html)
print('✅ HTML 已生成: C:\\Users\\lenovo\\Desktop\\课程设计说明书.html')
print('   浏览器打开后按 Ctrl+P → 另存为 PDF')
