# CLAUDE.md

This file provides guidance to Claude (claude.ai/code) when working with code in this repository.

## 项目概述

CetCANTestTool 是一个基于 Qt 5.15.2 (MinGW, 32-bit) 的 Windows CAN 总线测试工具，使用周立功 USBCAN 设备通过 ControlCAN API 进行 CAN 报文的收发与分析。

## 构建系统

项目使用 Qt qmake 构建，主项目文件为 `CetCANTestTool/CetCANTestTool.pro`。

```bash
# 在 Qt MinGW 32-bit 环境下构建
cd CetCANTestTool/CetCANTestTool
qmake CetCANTestTool.pro
mingw32-make -j4

# Release 构建
qmake CetCANTestTool.pro CONFIG+=release
mingw32-make -j4
```

依赖库（`libs/` 目录）：
- `ControlCAN.lib` / `ControlCAN.dll`：周立功 CAN 设备驱动
- `CetProductWizard.dll`：产品版本管控组件

## 代码架构

### 模块结构（以 `.pri` 文件组织）

| 目录 | 模块 | 职责 |
|------|------|------|
| `mainwindow/` | `mainwindow.pri` | 主窗口 UI 逻辑，设备连接、报文显示、日志 |
| `thread/` | `thread.pri` | `RecvThread` / `SendThread`：CAN 收发后台线程 |
| `filter/` | `filter.pri` | `FilterDialog`：CAN ID 过滤设置对话框 |
| `trigger/` | `trigger.pri` | `TriggerDialog`：触发发送对话框（条件触发） |
| `includes/` | `includes.pri` | `ControlCAN.h`：周立功 CAN API 头文件 |

### 核心数据流

```
设备(ControlCAN API)
    ↓ VCI_Receive()
RecvThread::run()
    → signalRecvData(VCI_CAN_OBJ*, int)
        → MainWindow::slotRecvDataHandle()
            → FilterDialog 过滤
            → TriggerDialog 触发检测
            → UI 报文列表显示

MainWindow::slotSendDataButton()
    → SendThread::addSendData(SEND_DATA_T)
        → SendThread::run() → VCI_Transmit()
            → signalSendData(VCI_CAN_OBJ&)
                → MainWindow::slotShowSendFrame()
```

### 插件系统

主窗口通过 `QPluginLoader` 动态加载 `CetProductWizard.dll`，获取以下接口：
- `CetLicenseInterface`：产品授权激活
- `CetUpdateInterface`：在线版本检测更新
- `CetLogManagerInterface`：日志管理窗口
- `CetProgressInterface`：进度显示

### 版本管理

版本号统一在 `version.h` 中维护：
- `VER_MAJOR / VER_MINOR / VER_MICRO`：主/次/小版本号
- `IS_RELEASE_VERSION`：1=正式版，0=补丁版
- `RELEASE_DATE`：编码格式 `(CXYQKXXX.CCTTYYY.ZZZ)`，其中 `CCTTYYY` 的数字为版本序号

### 触发功能

`TriggerDialog` 将触发配置保存为 CSV 文件（`./USER_FILE/triggerset.csv`），格式：条件 CAN ID + 触发发送的 `SEND_DATA_T` 列表（含发送帧数和间隔毫秒）。

## 关键类型

```cpp
// ControlCAN.h 中的核心结构
VCI_CAN_OBJ   // 单帧 CAN 报文（ID、数据、标志）
DWORD         // 设备类型/索引/通道号

// thread/sendthread.h
struct SEND_DATA_T {
    VCI_CAN_OBJ can;    // CAN 帧内容
    ULONG sendnum;      // 发送帧数
    int intervalms;     // 发送间隔(ms)
};
```

## 发布目录

`CetCANTestTool-Release/` 包含完整可运行包：
- `kerneldlls/`：各型号 CAN 设备驱动（CAN232、CANETE、CANET_TCP、CANWIFI_*）
- Qt 运行时 DLL 及插件（imageformats、iconengines）

## HTML 文档要求

### 1. 样式统一
- **页面主体**：白色（`#ffffff`）或浅灰色背景（`#fafafa`），深色文字（`#1e2a3e` 或 `#3b3f46`），禁止深色或黑色背景。
- **代码块**：使用深色背景（推荐 `#1e1e1e`、`#282c34` 或 `#2d2d2d`），搭配语法高亮（关键字、字符串、注释、函数名等使用对比鲜明的亮色）。
- **表格、引用、列表**：保持浅色系，使用柔和的边框和底色（如 `#f6f8fa` 背景，`#e2e8f0` 边框）。
- 页面最大宽度 `1000px`，居中显示，移动端自适应；代码块支持横向滚动（`overflow-x: auto`）。

### 2. 语法高亮
- 必须支持至少以下语言：C、C++、Python、Bash、JavaScript、Markdown、JSON、YAML。
- 推荐使用 **highlight.js** 或 **Prism.js**，并加载对应语言插件。若使用纯 CSS 方案，需覆盖常见 token 类型。
- **重要**：highlight.js 的深色主题 CSS（如 `atom-one-dark`）会覆盖所有 `code` 元素的背景色，导致行内代码也变成深色背景。必须对行内代码加 `!important` 强制覆盖：
  ```css
  #doc-content code:not(pre code) {
    background: #f0f4f8 !important;
    color: #c7254e !important;
  }
  ```
- **重要**：highlight.js 无法识别的语言（如 `.pro`、`.iss` 等）不会着色，代码块文字会继承深色主题的暗色，在深色背景上看不清。必须为 `pre code` 设置默认浅色文字：
  ```css
  #doc-content pre code {
    color: #abb2bf;  /* 默认浅灰，hljs 着色后会覆盖此值 */
  }
  ```

### 3. 一键复制全文
- 每个 HTML 文档顶部或右上角有一个 **[Copy]** 按钮。
- 点击按钮复制**整个文档的正文纯文本**（不含按钮、页脚、YAML Frontmatter 等界面元素，但保留段落结构、列表符号、代码块内的缩进与换行）。
- 复制成功后显示短暂提示（如"✅ 已复制全文"），提示浮层需位于页面底部中央，2 秒后自动消失。

### 4. 代码块独立复制
- 每个 `<pre><code>` 代码块右上角增加一个小型"📋 复制"按钮。
- 点击仅复制该代码块内的文本内容，不影响其他内容。
- 如果无法为每个代码块生成独立按钮，则至少保证全文复制时代码块格式完整（不会丢失缩进或变成连续文本）。

### 5. 修复与优化
- 自动修复常见 Markdown 格式错误：
  - 标题 `#标题` → `# 标题`
  - 列表 `-条目` → `- 条目`
  - 代码块标记未闭合时补全
- 忽略 YAML Frontmatter（`--- ... ---` 块），不显示在正文中；但将其中的 `title` 字段值用于 HTML `<title>` 标签。
- 相对路径资源（如图片）需转换为有效路径，或将图片复制到输出目录并更新引用。
- 每页底部添加一行：`📄 文档转换 · 笔名 CetXiyuan`。

### 6. 输出格式与编码
- 使用 `UTF-8` 编码，文档类型为 `<!DOCTYPE html>`。
- **单个 `.md` 文件**：直接输出完整的 HTML 代码。
- **多个 `.md` 文件**：输出一个独立的 **Python 脚本**（依赖 `markdown` 和 `pygments` 或 `highlight.js` 的本地库），该脚本读取所有 `.md` 文件，按上述要求生成对应的 `.html` 文件。
- html文档统一保存到 `docs/html/` 目录下。
- 若 Markdown 中包含本地图片，脚本须将图片复制到 `docs/html/assets/` 并更新引用路径（保留相对目录结构）。

---

## 🔍 全量审核协议（DoD · 2026-11-27 定）

> **触发词**：用户说「**全量审核 / 全量检验 / 审核所有文档 / 审核源码与文档一致性 / 一次做完**」时，**严格按本协议执行**——用于终结"每次审核都能找到新问题"的循环。
> **审核对象**：`docs/*.md`（4 份）+ `docs/html/*.html` + `CLAUDE.md` + `version.h` + `CetCANTestTool/` 源码。

### 三个铁律（比提示词措辞重要）

1. **闭集维度**——审核维度**固定、封闭**（下表 7 项），**不新增视角**。不在这 7 项里发现的东西，叫「**新决策**」，不叫「新问题」，**单列**。
2. **先审后改**——第一轮**只产出问题清单**（文件:行号 + 严重度），**不改文件**；用户确认后再改。**不得边审边改**。
3. **问题沉淀为回归测试**——每发现一个**机器可查**的问题 → **写进 `docs/doc_check.py`**。同类问题**机器永久堵死**，不再靠"下次人工审核"发现。

### 固定维度（7 项，逐项判定，不许跳项）

| # | 维度 | 判定内容 | 机器化 |
|---|------|----------|:------:|
| ① | **符号真值** | 文档里每个类名/宏/函数/结构体/信号槽/常量，能在源码 grep 到同名定义，且取值/签名一致 | ✅ C |
| ② | **叙述真值** | 文档的语义描述（数据流/模块职责/设计决策/目录结构）与源码实际行为相符 | 🟡 人工 |
| ③ | **跨文档一致** | 同一事实在 4 份文档 + CLAUDE.md 间不冲突（版本/常量/路径/类职责） | ✅ B / 🟡 |
| ④ | **版本 SSOT + 自洽** | `version.h` 唯一真值且**内部自洽**（编码注释 == 值）；docs / CLAUDE.md / 发布目录 / git tag 与之一致 | ✅ B |
| ⑤ | **生成物同步** | `docs/html == md2html(docs/*.md)`；`md2html.py` 满足上文「HTML 文档要求」 | ✅ A / D |
| ⑥ | **覆盖矩阵** | 行=模块/类/接口，列=文档；逐格判 `覆盖 / 缺失 / 过时` | 🟡 人工 |
| ⑦ | **格式健康** | md↔html 配对、内链可达、表格列数、代码块围栏闭合、旧值残留 | ✅ A/E/F/G/H |

### 明确不在范围内（防止"又冒新问题"）

以下**不属本协议**，发现了叫「**新决策**」，单列，**不算"问题"**：

- ❌ 源码 bug / 内存安全 / 线程安全（属 code review，另开）
- ❌ 项目能否真的编译通过（属发布流程 / CI）
- ❌ 第三方 `libs/*.dll` 二进制内容
- ❌ 性能、UI 观感

### ⚠️ 历史标注例外（防误报，关键）

`V3.6.0 新增 / 改进 / (V3.5.0+)` 之类**历史变更标注**是**正确**的，**不得**当作版本不一致。
只有**当前版本声明**才须等于 `version.h`：文档头 `> 版本: VX.Y.Z`、`当前版本:`、`#define VER_*`、`#define IS_RELEASE_VERSION`、`RELEASE_DATE` 的 `CCTT###`、`正式版/补丁版: "X.Y.Z"`、`git tag vX.Y.Z`。

### 输出格式（固定）

```
一、问题清单（🔴/🟡）—— 每条 = 文件:行号 + 现状 + 应为 + 严重度
二、需你决策（单列，不算"问题"）
三、🟢 归档（不影响收尾）
四、本轮沉淀进 doc_check 的检查项
五、收尾：清单条数 + 未闭环项 + 重跑结果
```

### 收敛判据

- 改完 → **重跑同一 7 维**，直到**本轮零新增**；
- 若仍冒新项 → **必须写明"上一轮为什么漏"**，并把该项**补进 `doc_check.py`**；
- 相对收敛的定义：**脚本能查的永远为 0**；残留的只应是「脚本够不着的判断/决策类」（单列，交用户拍板）。

### ✅ 审定基线（2026-11-27 冻结）——"最终版"的可证判据

> **"最终版"的定义**：`python docs/doc_check.py` 输出 **`✅ 通过`** **且**下表的**受审文件未被修改** → **无需重审**。
> 此后只有两种情况会冒出"新问题"：① **受审文件被改**（→ 重跑 `doc_check.py` 自动核）；② **新决策**（不是问题，单列）。
> ⚠️ **禁止对同一批"未改动"的文字反复换方法深挖**——"这次又找到新的" = 上次没收敛，须把该项**补进 `doc_check.py` 机器化**，而不是再来一轮人眼审核。

| 维度 | 覆盖 | 机器化 | 状态（2026-11-27 首审） |
|------|------|:------:|--------------------------|
| ① 符号真值 | 24 个类/宏/结构体 | ✅ C | ✅ 全绿 |
| ② 叙述真值 | 数据流/职责/决策 | 🟡 人工 | ✅ 已判（本轮已修） |
| ③ 跨文档一致 | 版本/常量/路径 | ✅ B | ✅ 全绿 |
| ④ 版本 SSOT | version.h 自洽 + 全体引用 | ✅ B | ✅ 全绿 |
| ⑤ 生成物同步 | html=md2html(md) + HTML 要求 | ✅ A/D | ✅ 全绿 |
| ⑥ 覆盖矩阵 | 模块×文档 | 🟡 人工 | ✅ 已判（本轮已修） |
| ⑦ 格式健康 | 配对/内链/表格/围栏/旧值 | ✅ A/E/F/G/H | ✅ 全绿 |

> **本轮闭环（2026-11-27）**：首审 18 处版本不一致（`version.h` 注释 + 4 文档当前版本）+ 6 处语义/一致问题**已全部修复**；`doc_check` 已补 2 条规则（CCTT 全量比对、正式版/补丁版/版本号 版本串比对）。**基线冻结**：此后仅当①受审文件被改 → 重跑 `doc_check` 自动核；②出现**新决策**（非问题）时才需再审。

### 收尾动作（固定）

```bash
python docs/doc_check.py     # 机器可查项必须全绿，输出 ✅ 通过 才算收尾
```

> 机器查不到的 **② 叙述真值 / ⑥ 覆盖矩阵**，由 AI 按清单逐项判定，单列交用户确认。**脚本输出不是 ✅ 就不得宣布"审核完成"。**
