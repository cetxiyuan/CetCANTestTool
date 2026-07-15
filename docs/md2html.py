#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown -> HTML 批量转换脚本
输出目录: docs/html/
"""
import sys, io, os, re, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import markdown
from markdown.extensions.tables import TableExtension
from markdown.extensions.fenced_code import FencedCodeExtension
from markdown.extensions.codehilite import CodeHiliteExtension
from markdown.extensions.toc import TocExtension

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(SCRIPT_DIR, 'html')
ASSETS_DIR = os.path.join(OUT_DIR, 'assets')
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)

MD_FILES = [
    'CetCANTestTool_架构设计.md',
    'CetCANTestTool_API参考.md',
    'CetCANTestTool_构建与运行指南.md',
    'CetCANTestTool_维护者指南.md',
]

HTML_TEMPLATE = '''\
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<link rel="stylesheet"
  href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/atom-one-dark.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/cpp.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/c.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/python.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/bash.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/javascript.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/json.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/yaml.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/xml.min.js"></script>
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
               "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
  font-size: 15px;
  line-height: 1.8;
  color: #1e2a3e;
  background: #fafafa;
}}
.page-wrapper {{
  max-width: 1000px;
  margin: 0 auto;
  background: #ffffff;
  min-height: 100vh;
  padding: 48px 56px 72px;
  position: relative;
}}
@media (max-width: 700px) {{
  .page-wrapper {{ padding: 24px 16px 56px; }}
}}

/* ── Copy-all button ── */
.copy-all-btn {{
  position: fixed;
  top: 18px;
  right: 24px;
  background: #0969da;
  color: #fff;
  border: none;
  border-radius: 6px;
  padding: 7px 18px;
  font-size: 13px;
  cursor: pointer;
  z-index: 999;
  transition: background 0.15s;
  box-shadow: 0 1px 6px rgba(0,0,0,0.18);
}}
.copy-all-btn:hover {{ background: #0757ba; }}
.copy-all-btn.copied {{ background: #1a7f37; }}
@media (max-width: 700px) {{
  .copy-all-btn {{ top: 10px; right: 10px; padding: 5px 12px; font-size: 12px; }}
}}

/* ── Toast ── */
#toast {{
  display: none;
  position: fixed;
  bottom: 32px;
  left: 50%;
  transform: translateX(-50%);
  background: #1a7f37;
  color: #fff;
  padding: 10px 28px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 9999;
  box-shadow: 0 2px 12px rgba(0,0,0,0.2);
  pointer-events: none;
}}

/* ── Typography ── */
#doc-content h1 {{
  font-size: 1.9em;
  font-weight: 700;
  color: #0d1b2e;
  margin: 0 0 24px;
  padding-bottom: 12px;
  border-bottom: 2px solid #e2e8f0;
}}
#doc-content h2 {{
  font-size: 1.4em;
  font-weight: 600;
  color: #1e2a3e;
  margin: 40px 0 14px;
  padding-bottom: 6px;
  border-bottom: 1px solid #e2e8f0;
}}
#doc-content h3 {{
  font-size: 1.15em;
  font-weight: 600;
  color: #2d3a4e;
  margin: 28px 0 10px;
}}
#doc-content h4 {{
  font-size: 1.0em;
  font-weight: 600;
  color: #3b4a5e;
  margin: 20px 0 8px;
}}
#doc-content p {{
  margin: 0 0 14px;
  color: #3b3f46;
}}
#doc-content ul, #doc-content ol {{
  margin: 0 0 14px 1.6em;
  color: #3b3f46;
}}
#doc-content li {{ margin-bottom: 4px; }}
#doc-content blockquote {{
  margin: 16px 0;
  padding: 10px 18px;
  background: #f6f8fa;
  border-left: 4px solid #0969da;
  border-radius: 0 6px 6px 0;
  color: #4a5568;
  font-size: 0.95em;
}}
#doc-content blockquote p {{ margin: 0; }}
#doc-content hr {{
  border: none;
  border-top: 1px solid #e2e8f0;
  margin: 32px 0;
}}
#doc-content strong {{ color: #0d1b2e; }}
#doc-content a {{ color: #0969da; text-decoration: none; }}
#doc-content a:hover {{ text-decoration: underline; }}

/* ── Inline code ── */
#doc-content code:not(pre code) {{
  background: #f0f4f8 !important;
  color: #c7254e !important;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 0.88em;
  font-family: "Cascadia Code", "Fira Code", "Consolas", monospace;
}}

/* ── Code blocks ── */
#doc-content pre {{
  position: relative;
  margin: 16px 0 20px;
  border-radius: 8px;
  overflow-x: auto;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}}
#doc-content pre code {{
  font-family: "Cascadia Code", "Fira Code", "Consolas", monospace;
  font-size: 0.875em;
  line-height: 1.65;
  padding: 18px 20px !important;
  display: block;
  color: #abb2bf;   /* default for unrecognized languages */
}}

/* ── Per-block copy button ── */
.code-copy-btn {{
  position: absolute;
  top: 8px;
  right: 10px;
  background: rgba(255,255,255,0.12);
  color: #cdd6f4;
  border: 1px solid rgba(255,255,255,0.2);
  border-radius: 5px;
  padding: 3px 10px;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.15s;
  z-index: 10;
}}
.code-copy-btn:hover {{ background: rgba(255,255,255,0.22); }}
.code-copy-btn.copied {{ background: rgba(26,127,55,0.7); color: #fff; border-color: transparent; }}

/* ── Tables ── */
#doc-content table {{
  width: 100%;
  border-collapse: collapse;
  margin: 16px 0 20px;
  font-size: 0.92em;
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(0,0,0,0.07);
}}
#doc-content th {{
  background: #f6f8fa;
  color: #1e2a3e;
  font-weight: 600;
  padding: 10px 14px;
  border: 1px solid #e2e8f0;
  text-align: left;
}}
#doc-content td {{
  padding: 9px 14px;
  border: 1px solid #e2e8f0;
  color: #3b3f46;
  vertical-align: top;
}}
#doc-content tr:nth-child(even) td {{ background: #f9fafb; }}

/* ── Footer ── */
.doc-footer {{
  margin-top: 56px;
  padding-top: 16px;
  border-top: 1px solid #e2e8f0;
  text-align: center;
  font-size: 12px;
  color: #8a9ab0;
}}
</style>
</head>
<body>
<button class="copy-all-btn" id="copyAllBtn" onclick="copyAll()">Copy</button>
<div id="toast"></div>
<div class="page-wrapper">
  <div id="doc-content">
{body}
  </div>
  <div class="doc-footer">📄 文档转换 · 笔名 CetXiyuan</div>
</div>
<script>
hljs.highlightAll();

// Add per-block copy buttons
document.querySelectorAll('#doc-content pre').forEach(function(pre) {{
  var btn = document.createElement('button');
  btn.className = 'code-copy-btn';
  btn.textContent = '📋 复制';
  btn.addEventListener('click', function() {{
    var code = pre.querySelector('code');
    navigator.clipboard.writeText(code ? code.innerText : pre.innerText).then(function() {{
      btn.textContent = '✅ 已复制';
      btn.classList.add('copied');
      setTimeout(function() {{
        btn.textContent = '📋 复制';
        btn.classList.remove('copied');
      }}, 2000);
    }});
  }});
  pre.appendChild(btn);
}});

function showToast(msg) {{
  var t = document.getElementById('toast');
  t.textContent = msg;
  t.style.display = 'block';
  setTimeout(function() {{ t.style.display = 'none'; }}, 2000);
}}

function copyAll() {{
  var content = document.getElementById('doc-content');
  // Walk text nodes, preserve structure
  function extractText(node) {{
    if (node.nodeType === Node.TEXT_NODE) return node.textContent;
    if (node.nodeName === 'BUTTON') return '';
    if (node.nodeName === 'BR') return '\\n';
    var block = ['P','DIV','H1','H2','H3','H4','H5','H6','LI','TR','BLOCKQUOTE','PRE','HR'];
    var parts = [];
    node.childNodes.forEach(function(c) {{ parts.push(extractText(c)); }});
    var text = parts.join('');
    if (block.indexOf(node.nodeName) !== -1) text = text.trimEnd() + '\\n';
    return text;
  }}
  var text = extractText(content).replace(/\\n{{3,}}/g, '\\n\\n').trim();
  navigator.clipboard.writeText(text).then(function() {{
    var btn = document.getElementById('copyAllBtn');
    btn.textContent = '✅ 已复制';
    btn.classList.add('copied');
    showToast('✅ 已复制全文');
    setTimeout(function() {{
      btn.textContent = 'Copy';
      btn.classList.remove('copied');
    }}, 2000);
  }});
}}
</script>
</body>
</html>
'''

def fix_markdown(text):
    """修复常见 Markdown 格式问题"""
    # 去除 YAML Frontmatter
    title_from_fm = None
    fm_match = re.match(r'^---\s*\n(.*?)\n---\s*\n', text, re.DOTALL)
    if fm_match:
        fm_body = fm_match.group(1)
        t = re.search(r'^title:\s*(.+)$', fm_body, re.MULTILINE)
        if t:
            title_from_fm = t.group(1).strip().strip('"\'')
        text = text[fm_match.end():]

    # 标题 #标题 -> # 标题
    text = re.sub(r'^(#{1,6})([^\s#])', r'\1 \2', text, flags=re.MULTILINE)
    # 列表 -条目 -> - 条目
    text = re.sub(r'^(\s*)-([^\s\-])', r'\1- \2', text, flags=re.MULTILINE)

    return text, title_from_fm


def extract_title(text, filename, title_from_fm):
    if title_from_fm:
        return title_from_fm
    m = re.search(r'^#\s+(.+)$', text, re.MULTILINE)
    if m:
        return m.group(1).strip()
    return os.path.splitext(filename)[0]


def copy_images(text, src_dir, assets_dir, html_rel_assets):
    """复制本地图片到 assets 目录，更新引用路径"""
    def replace_img(m):
        alt, path = m.group(1), m.group(2)
        if path.startswith('http://') or path.startswith('https://'):
            return m.group(0)
        abs_src = os.path.normpath(os.path.join(src_dir, path))
        if os.path.isfile(abs_src):
            rel = os.path.relpath(abs_src, src_dir).replace('\\', '/')
            dst = os.path.join(assets_dir, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(abs_src, dst)
            new_path = html_rel_assets + '/' + rel
            return f'![{alt}]({new_path})'
        return m.group(0)
    return re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', replace_img, text)


def convert(md_filename):
    src_path = os.path.join(SCRIPT_DIR, md_filename)
    if not os.path.isfile(src_path):
        print(f'[SKIP] {md_filename} not found')
        return

    with open(src_path, encoding='utf-8') as f:
        raw = f.read()

    text, title_from_fm = fix_markdown(raw)
    title = extract_title(text, md_filename, title_from_fm)
    text = copy_images(text, SCRIPT_DIR, ASSETS_DIR, 'assets')

    md = markdown.Markdown(extensions=[
        TableExtension(),
        FencedCodeExtension(),
        CodeHiliteExtension(
            linenums=False,
            css_class='',       # let hljs handle styling
            guess_lang=False,
            noclasses=False,
        ),
        TocExtension(permalink=False),
        'nl2br',
        'sane_lists',
    ])
    body = md.convert(text)

    html = HTML_TEMPLATE.format(title=title, body=body)

    out_name = os.path.splitext(md_filename)[0] + '.html'
    out_path = os.path.join(OUT_DIR, out_name)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'[OK] {md_filename} -> html/{out_name}')


if __name__ == '__main__':
    targets = sys.argv[1:] if len(sys.argv) > 1 else MD_FILES
    for fn in targets:
        convert(fn)
    print('Done.')
