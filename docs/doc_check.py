#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CetCANTestTool 全量审核 · 机器护栏 (doc_check.py)

配合 CLAUDE.md「🔍 全量审核协议」使用：把"能机器查的"从人眼抽样里拿出来。
覆盖维度：
  A  md↔html 配对                 (⑦)
  B  版本一致性 / version.h 自洽   (③④)
  C  文档引用符号存在于源码         (①)
  D  生成物同步 / HTML 要求         (⑤)
  E  代码块围栏闭合                 (⑦)
  F  表格列数一致                   (⑦)
  G  内链可达                       (⑦)

用法：  python docs/doc_check.py
退出码：0 = 通过(✅)   1 = 发现问题(❌)
"""
import sys, io, os, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))   # .../docs
REPO       = os.path.dirname(SCRIPT_DIR)                  # 仓库根
HTML_DIR   = os.path.join(SCRIPT_DIR, 'html')
SRC_DIR    = os.path.join(REPO, 'CetCANTestTool')         # 源码目录
VERSION_H  = os.path.join(SRC_DIR, 'version.h')

# --- 受审文档（必须与 md2html.py 的 MD_FILES 一致）---
MD_FILES = [
    'CetCANTestTool_架构设计.md',
    'CetCANTestTool_API参考.md',
    'CetCANTestTool_构建与运行指南.md',
    'CetCANTestTool_维护者指南.md',
]
# CLAUDE.md 无 html，属协议明确豁免；仍纳入版本/符号一致性审核
EXTRA_DOCS = [os.path.join(REPO, 'CLAUDE.md')]

# --- C: 文档引用的关键符号必须存在于源码 ---
SYMBOLS = [
    # 类
    'MainWindow', 'RecvThread', 'SendThread', 'FilterDialog', 'TriggerDialog',
    'CetToolPluginContext', 'ProductWizard',
    # 插件接口
    'CetLicenseInterface', 'CetUpdateInterface', 'CetLogManagerInterface',
    'CetProgressInterface',
    # 结构体 / API
    'VCI_CAN_OBJ', 'VCI_INIT_CONFIG', 'VCI_BOARD_INFO', 'SEND_DATA_T',
    'VCI_OpenDevice', 'VCI_InitCAN', 'VCI_StartCAN', 'VCI_Transmit',
    'VCI_Receive', 'VCI_CloseDevice',
    # 宏 / 常量
    'THREAD_SLEEP_US', 'RECV_MAX_NUM', 'TRIGGERSET_PATH',
]

# --- D: 生成 html 必须满足的「HTML 文档要求」特征 ---
HTML_REQUIRED = [
    ('highlight.js',        'highlight.min.js'),
    ('行内代码覆盖',         'code:not(pre code)'),
    ('行内代码 !important',  '!important'),
    ('页脚署名',            'CetXiyuan'),
]

# --- G: 已知旧值残留（回归清单）—— 每发现一个机器可查的旧值就加进来 ---
STALE_TOKENS = []   # 例: ('3.6.0', '旧版本号残留')

# 「当前版本声明」正则：捕获值必须等于 version.h 真值
#   kind: full=主.次.微, majmin=主.次, major/minor/micro/num/cctt=单值
CURRENT_PATTERNS = [
    (r'^>\s*版本[:：]\s*V?(\d+\.\d+\.\d+)',              'full',  '文档头版本'),
    (r'当前版本[:：]\s*V?(\d+\.\d+\.\d+)',               'full',  '当前版本'),
    (r'#define\s+VER_MAJOR\s+(\d+)',                    'major', 'VER_MAJOR'),
    (r'#define\s+VER_MINOR\s+(\d+)',                    'minor', 'VER_MINOR'),
    (r'#define\s+VER_MICRO\s+(\d+)',                    'micro', 'VER_MICRO'),
    (r'#define\s+IS_RELEASE_VERSION\s*\(\s*(\d+)\s*\)', 'num',  'IS_RELEASE_VERSION'),
    (r'RELEASE_DATE\s+"\(CXYQK5152\.CCTT(\d{3})',        'cctt', 'RELEASE_DATE.CCTT'),
    # 正式版/补丁版/版本号 后接的版本串（容忍反引号、空格、冒号等形式）
    (r'正式版[^0-9\n]{0,6}V?(\d+\.\d+\.\d+)',            'full',  '正式版→版本'),
    (r'补丁版[^0-9\n]{0,6}V?(\d+\.\d+\.\d+)',            'full',  '补丁版→版本'),
    (r'版本号\s*[:：]?\s*[`"\']?\s*V?(\d+\.\d+\.\d+)',    'full',  '版本号→版本'),
    (r'工具\s*V(\d+\.\d+\.\d+)',                         'full',  '工具名版本号'),
    (r'工具\s*V(\d+\.\d+)\.x',                           'majmin','工具名主次版本'),
    (r'git tag -a v(\d+\.\d+\.\d+)',                     'full',  'git tag 版本号'),
]

issues = []          # (code, file, lineno, msg)
def add(code, f, ln, msg):
    issues.append((code, f, ln, msg))

def rd(path):
    with open(path, 'r', encoding='utf-8', errors='replace') as fh:
        return fh.read()

def parse_version_h():
    txt = rd(VERSION_H)
    def g(pat):
        m = re.search(pat, txt)
        return m.group(1) if m else None
    maj  = int(g(r'#define\s+VER_MAJOR\s+(\d+)'))
    minor= int(g(r'#define\s+VER_MINOR\s+(\d+)'))
    micro= int(g(r'#define\s+VER_MICRO\s+(\d+)'))
    rel  = g(r'#define\s+IS_RELEASE_VERSION\s*\(\s*(\d+)\s*\)')
    cctt = g(r'RELEASE_DATE\s+"[^"]*CCTT(\d{3})')
    return dict(txt=txt, major=maj, minor=minor, micro=micro, rel=rel, cctt=cctt,
                full=f'{maj}.{minor}.{micro}', majmin=f'{maj}.{minor}')

# ---------------- A: md↔html 配对 ----------------
def check_A(truth):
    print('-- A  md↔html 配对 --')
    ok = True
    for md in MD_FILES:
        html = os.path.join(HTML_DIR, md[:-3] + '.html')
        if not os.path.exists(html):
            add('A', md, 0, f'缺少对应 html: {os.path.basename(html)}'); ok = False
    # 孤儿 html
    if os.path.isdir(HTML_DIR):
        expect = {md[:-3] + '.html' for md in MD_FILES}
        for fn in os.listdir(HTML_DIR):
            if fn.endswith('.html') and fn not in expect:
                add('A', fn, 0, '孤儿 html（无对应 md）'); ok = False
    print(('  ✅ ' if ok else '  🔴 ') + f'{len(MD_FILES)} 份 md / html 配对检查完成')

# ---------------- B: 版本一致性 ----------------
def check_B(truth):
    print('-- B  版本一致性 / version.h 自洽 --')
    ok = True
    # B1: version.h 内部所有 CCTT### 必须等于真值
    for m in re.finditer(r'CCTT(\d{3})', truth['txt']):
        if m.group(1) != truth['cctt']:
            ln = truth['txt'][:m.start()].count('\n') + 1
            add('B', 'version.h', ln, f"CCTT{m.group(1)} → 应为 CCTT{truth['cctt']}"); ok = False
    # B2: 文档「当前版本声明」必须等于真值
    docs = [(f, os.path.join(SCRIPT_DIR, f)) for f in MD_FILES] + \
           [(os.path.basename(p), p) for p in EXTRA_DOCS]
    for name, path in docs:
        if not os.path.exists(path):
            add('B', name, 0, '文件不存在'); ok = False; continue
        for i, line in enumerate(rd(path).splitlines(), 1):
            for pat, kind, label in CURRENT_PATTERNS:
                m = re.search(pat, line)
                if not m:
                    continue
                got = m.group(1)
                exp = {'full': truth['full'], 'majmin': truth['majmin'],
                       'major': str(truth['major']), 'minor': str(truth['minor']),
                       'micro': str(truth['micro']), 'num': str(truth['rel']),
                       'cctt': truth['cctt']}[kind]
                if got != exp:
                    add('B', name, i, f"{label}: 现状 {got} → 应为 {exp}"); ok = False
            # B3: 文档中任何 CCTT### 必须等于 version.h 真值（堵表格/散文里的漏网）
            for m in re.finditer(r'CCTT(\d{3})', line):
                if m.group(1) != truth['cctt']:
                    add('B', name, i, f"CCTT{m.group(1)} → 应为 CCTT{truth['cctt']}"); ok = False
    print(('  ✅ ' if ok else '  🔴 ') + f"version.h 真值 = {truth['full']} "
          f"(rel={truth['rel']}, CCTT{truth['cctt']})；{len([x for x in issues if x[0]=='B'])} 处不一致")

# ---------------- C: 符号真值 ----------------
def check_C(truth):
    print('-- C  文档引用符号存在于源码 --')
    ok = True
    for sym in SYMBOLS:
        found = False
        for root, _, files in os.walk(SRC_DIR):
            for fn in files:
                if fn.endswith(('.h', '.cpp')) and sym in rd(os.path.join(root, fn)):
                    found = True; break
            if found:
                break
        if not found:
            add('C', sym, 0, '源码中找不到该符号'); ok = False
    print(('  ✅ ' if ok else '  🔴 ') + f'{len(SYMBOLS)} 个符号存在性检查完成')

# ---------------- D: 生成物同步 / HTML 要求 ----------------
def check_D(truth):
    print('-- D  生成物同步 / HTML 要求 --')
    ok = True
    for md in MD_FILES:
        mp = os.path.join(SCRIPT_DIR, md)
        hp = os.path.join(HTML_DIR, md[:-3] + '.html')
        if not os.path.exists(hp):
            continue
        if os.path.getmtime(mp) > os.path.getmtime(hp) + 1:
            add('D', md, 0, 'html 早于 md（可能未重新生成）'); ok = False
        html = rd(hp)
        for label, needle in HTML_REQUIRED:
            if needle not in html:
                add('D', md[:-3] + '.html', 0, f'缺少 HTML 要求特征: {label}'); ok = False
    print(('  ✅ ' if ok else '  🔴 ') + 'html 同步 + HTML 要求检查完成')

# ---------------- E: 代码块围栏闭合 ----------------
def check_E(truth):
    print('-- E  代码块围栏闭合 --')
    ok = True
    for md in MD_FILES:
        lines = rd(os.path.join(SCRIPT_DIR, md)).splitlines()
        n = sum(1 for ln in lines if ln.lstrip().startswith('```'))
        if n % 2 != 0:
            add('E', md, 0, f'围栏未闭合（``` 计数 {n}，应为偶数）'); ok = False
    print(('  ✅ ' if ok else '  🔴 ') + '围栏闭合检查完成')

# ---------------- F: 表格列数 ----------------
def is_sep(line):
    s = line.strip()
    return '|' in s and bool(re.fullmatch(r'\|?[\s:\-|]+\|?', s)) and '-' in s

def cols(line):
    s = line.strip().strip('|')
    return len(s.split('|'))

def check_F(truth):
    print('-- F  表格列数一致 --')
    ok = True
    for md in MD_FILES:
        lines = rd(os.path.join(SCRIPT_DIR, md)).splitlines()
        i = 0
        while i < len(lines):
            # 表头 + 分隔行 开始一个表
            if i + 1 < len(lines) and '|' in lines[i] and is_sep(lines[i + 1]):
                base = cols(lines[i + 1]); start = i + 1
                j = i + 1
                while j < len(lines) and '|' in lines[j].strip():
                    if is_sep(lines[j]):
                        j += 1; continue
                    if cols(lines[j]) != base:
                        add('F', md, j + 1,
                            f'表格列数不一致（{cols(lines[j])} != 表头 {base}）')
                        ok = False
                    j += 1
                i = j
            else:
                i += 1
    print(('  ✅ ' if ok else '  🔴 ') + '表格列数检查完成')

# ---------------- G: 内链可达 ----------------
def check_G(truth):
    print('-- G  内链可达 --')
    ok = True
    for md in MD_FILES:
        for i, line in enumerate(rd(os.path.join(SCRIPT_DIR, md)).splitlines(), 1):
            for tgt in re.findall(r'\]\(([^)]+)\)', line):
                if tgt.startswith(('http://', 'https://', '#', 'mailto:')):
                    continue
                t = tgt.split('#')[0].split('?')[0]
                if not t:
                    continue
                if not os.path.exists(os.path.join(SCRIPT_DIR, t)):
                    add('G', md, i, f'内链目标不存在: {tgt}'); ok = False
    print(('  ✅ ' if ok else '  🔴 ') + '内链可达检查完成')

# ---------------- H: 旧值残留（回归清单） ----------------
def check_H(truth):
    print('-- H  旧值残留（回归清单） --')
    ok = True
    for tok, note in STALE_TOKENS:
        for md in MD_FILES:
            for i, line in enumerate(rd(os.path.join(SCRIPT_DIR, md)).splitlines(), 1):
                if tok in line:
                    add('H', md, i, f'旧值残留 "{tok}"（{note}）'); ok = False
    print(('  ✅ ' if ok else '  🔴 ') + f'{len(STALE_TOKENS)} 项回归清单检查完成')

# ---------------- main ----------------
def main():
    print('=== CetCANTestTool 全量审核 · doc_check ===')
    print(f'[repo ] {REPO}')
    if not os.path.exists(VERSION_H):
        print(f'  🔴 找不到 version.h: {VERSION_H}')
        sys.exit(1)
    truth = parse_version_h()
    print(f"[truth] version.h = {truth['full']} "
          f"(IS_RELEASE_VERSION={truth['rel']}, CCTT{truth['cctt']})\n")

    check_A(truth); check_B(truth); check_C(truth)
    check_D(truth); check_E(truth); check_F(truth)
    check_G(truth); check_H(truth)

    print('\n' + '=' * 44)
    if not issues:
        print('✅ 通过')
        sys.exit(0)
    # 明细
    print(f'❌ 未通过：共 {len(issues)} 项\n')
    for code, f, ln, msg in issues:
        loc = f'{f}:{ln}' if ln else f
        print(f'  [{code}] {loc}  {msg}')
    by = {}
    for code, *_ in issues:
        by[code] = by.get(code, 0) + 1
    print('\n  汇总: ' + '  '.join(f'{k}×{v}' for k, v in sorted(by.items())))
    sys.exit(1)

if __name__ == '__main__':
    main()
