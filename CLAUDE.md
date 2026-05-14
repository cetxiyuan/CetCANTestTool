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
