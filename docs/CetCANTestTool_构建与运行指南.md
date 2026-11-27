# CetCANTestTool 构建与运行指南

> 版本: V3.7.0 | Qt 5.15.2 (MinGW, 32-bit) | Windows

## 1. 环境要求

| 组件 | 版本/说明 |
|------|-----------|
| **操作系统** | Windows 7 / 10 / 11 (x86 或 x64) |
| **Qt** | 5.15.2 (MinGW 32-bit) |
| **编译器** | MinGW 32-bit (Qt 自带) |
| **构建系统** | qmake (Qt 自带) 或 CMake 3.x+ |
| **CAN 驱动** | 周立功 USBCAN 驱动 (`ControlCAN.dll`) |
| **Python** (可选) | Python 3.x (用于辅助脚本, 非构建必需) |

### 1.1 Qt 安装

从 Qt 官网或国内镜像下载 Qt 5.15.2（详细安装步骤见 **附录A**）：
- 勾选 `MinGW 8.1.0 32-bit` 编译器组件
- 勾选 `Qt 5.15.2` → `Sources` (可选)
- 确保 `qmake` 和 `mingw32-make` 在系统 PATH 中

```bash
# 验证安装
qmake --version
mingw32-make --version
gcc --version
```

### 1.2 CAN 驱动安装

1. 从周立功官网下载 USBCAN 驱动包
2. 安装后确保 `ControlCAN.dll` 和 `ControlCAN.lib` 位于 `libs/` 目录下
3. 或将其安装到系统目录（64 位 Windows 上为 `C:\Windows\SysWOW64\`，32 位 Windows 上为 `C:\Windows\System32\`）

## 2. 获取源代码

```bash
# Git 方式
git clone <repository-url>
cd CetCANTestTool

# 或直接复制已有源码目录到本地
```

### 2.1 目录结构

```
CetCANTestTool/
├── CetCANTestTool/          # 主项目目录
│   ├── CetCANTestTool.pro   # qmake 项目文件
│   ├── main.cpp             # 应用入口
│   ├── version.h            # 版本定义
│   ├── app.rc               # Windows 资源文件
│   ├── mainwindow/          # 主窗口模块
│   │   ├── mainwindow.h
│   │   ├── mainwindow.cpp
│   │   ├── mainwindow.ui
│   │   ├── mainwindow.pri
│   │   ├── cettoolplugincontext.h  # 插件上下文管理
│   │   ├── productwizard.h         # 产品向导
│   │   └── cet*interface.h         # 插件接口
│   ├── thread/              # 线程模块
│   │   ├── recvthread.h/cpp
│   │   ├── sendthread.h/cpp
│   │   └── thread.pri
│   ├── filter/              # 过滤模块
│   │   ├── filterdialog.h/cpp
│   │   ├── filterdialog.ui
│   │   └── filter.pri
│   ├── trigger/             # 触发模块
│   │   ├── triggerdialog.h/cpp
│   │   ├── triggerdialog.ui
│   │   └── trigger.pri
│   ├── includes/            # CAN API 头文件
│   │   ├── ControlCAN.h
│   │   └── includes.pri
│   └── libs/                # 外部库
│       ├── ControlCAN.lib
│       └── CetProductWizard.dll
├── CetCANTestTool-Release/  # 发布包
│   ├── CetCANTestTool.exe
│   ├── CetCommandLineTool.exe  # 许可维护辅助工具
│   ├── CetProductWizard.dll
│   ├── *.dll                # Qt 运行时
│   ├── LICENSE/             # 授权文件目录
│   ├── plugins/             # 功能插件 + purchase.html
│   └── kerneldlls/          # 各型号 CAN 驱动
└── CetCANTestTool-Setup/    # 安装包制作（Inno Setup）
```

> 注：项目还依赖外部 `CetToolDLLs/` 仓库（与本体同级目录，`.pro` 通过 `INCLUDEPATH` 引用），其中包含 `cettooldlls_hashes.h` 等头文件。构建前需确保该目录存在于 `../CetToolDLLs/`。

## 3. 依赖安装

### 3.1 Qt 模块

本项目使用以下 Qt 模块：

```pro
QT += core gui network
greaterThan(QT_MAJOR_VERSION, 4): QT += widgets
```

Qt 5.15.2 MinGW 安装包默认包含这些模块，无需额外安装。

### 3.2 第三方库

| 库 | 安装方式 | 说明 |
|----|----------|------|
| `ControlCAN.lib` | 复制到 `libs/` | 周立功 USBCAN 静态导入库 |
| `ControlCAN.dll` | 复制到 `libs/` 或系统目录 | 周立功 USBCAN 动态库 |
| `CetProductWizard.dll` | 链接时依赖，运行时需与 exe 同目录 | 产品向导组件 |

### 3.3 插件依赖说明

程序运行时动态加载的插件（通过 `QPluginLoader`）：

| 插件文件 | 接口 | 必要性 |
|----------|------|--------|
| `CetLicensePlugin.dll` | `CetLicenseInterface` | 必需（否则部分功能不可用） |
| `CetUpdatePlugin.dll` | `CetUpdateInterface` | 必需（在线更新检查） |
| `CetLogManagerPlugin.dll` | `CetLogManagerInterface` | 建议（构造函数中加载，缺失不警告但功能不可用） |
| `CetProgressPlugin.dll` | `CetProgressInterface` | 可选 |

插件默认搜索路径：
1. `D:/Program Files (x86)/CetXiyuan/CetToolDLLs/plugins/`
2. `./plugins/`（相对程序目录）

## 4. 构建步骤

### 4.1 命令行构建 (qmake)

```batch
:: 打开 Qt 5.15.2 (MinGW 32-bit) 命令提示符
:: 或在普通终端中先设置 PATH:
set PATH=C:\Qt\Qt5.15.2\5.15.2\mingw81_32\bin;C:\Qt\Qt5.15.2\Tools\mingw810_32\bin;%PATH%

:: 进入项目目录
cd CetCANTestTool\CetCANTestTool

:: 生成 Makefile
qmake CetCANTestTool.pro

:: Release 构建
qmake CetCANTestTool.pro CONFIG+=release
mingw32-make -j4

:: Debug 构建
qmake CetCANTestTool.pro CONFIG+=debug
mingw32-make -j4
```

### 4.2 Qt Creator 构建

1. 启动 **Qt Creator**
2. 菜单: `File` → `Open File or Project...` → 选择 `CetCANTestTool.pro`
3. 选择 Kit: `Desktop Qt 5.15.2 MinGW 32-bit`
4. 选择构建配置: `Release` 或 `Debug`
5. 点击左下角 绿色三角形 ▶ 构建并运行

### 4.3 CMake 构建 (备选)

```batch
mkdir build && cd build
cmake .. -G "MinGW Makefiles" ^
    -DCMAKE_PREFIX_PATH=C:/Qt/Qt5.15.2/5.15.2/mingw81_32 ^
    -DCMAKE_BUILD_TYPE=Release
mingw32-make -j4
```

## 5. 运行方式

### 5.1 开发环境运行

**Qt Creator 中运行:**
- 点击左侧 `Projects` → 确认 `Run` 设置中的工作目录为项目输出目录
- 确保 `libs/` 目录下的 DLL 在运行时可被找到

**命令行运行:**
```batch
cd build-xxx-Release\release
CetCANTestTool.exe
```

### 5.2 发布包运行

```batch
cd CetCANTestTool-Release
CetCANTestTool.exe
```

发布包包含完整的 Qt 运行时 DLL 和 CAN 驱动，可直接在未安装 Qt 的 Windows 电脑上运行。

### 5.3 调试模式

- **Debug 构建**: 包含调试符号，可使用 Qt Creator 或 GDB 断点调试
- **qDebug 输出**: 程序运行时会将调试信息输出到标准输出，可通过 Qt Creator 的 `Application Output` 面板查看
- **日志文件**: CAN 报文可通过"保存日志"按钮导出为 TXT 文件

## 6. 常见问题

### 6.1 连接设备失败

**问题**: 点击"连接"后提示"连接失败 !"

**排查**:
1. 确认 USBCAN 设备已插入 USB 口，驱动已正确安装（设备管理器无感叹号）
2. 确认设备类型选择正确（`typeComboBox` 中选对应型号）
3. 确认设备索引号正确（`indexNoComboBox` 选 0 或对应索引）
4. 确认 `ControlCAN.dll` 位于程序可搜索路径中

### 6.2 CAN 初始化失败

**问题**: 连接成功后提示"CAN初始化失败 !"

**排查**:
1. 检查波特率设置是否匹配总线波特率
2. 检查验收码/屏蔽码设置
3. 确认 CAN 通道未被其他程序占用
4. 尝试复位 CAN 后再操作

### 6.3 DLL 缺失错误

**问题**: 运行时报 "找不到 xxx.dll"

**解决**:
- 确保 Qt 运行时 DLL 在同一目录: `Qt5Core.dll`, `Qt5Gui.dll`, `Qt5Widgets.dll`, `Qt5Network.dll`
- 确保 `ControlCAN.dll` 在程序目录或系统目录
- 使用 `windeployqt` 自动部署 Qt DLL（见第 6.5 节）

### 6.4 编译时找不到 ControlCAN.lib

**问题**: `:-1: error: cannot find -lControlCAN`

**解决**:
```bash
# 确认 ControlCAN.lib 存在于 libs/ 目录
dir libs\ControlCAN.lib

# 若不在，从周立功驱动安装目录复制
copy "C:\Program Files (x86)\ZLG\USBCAN\ControlCAN.lib" libs\
```

### 6.5 构建发布包

```batch
:: 使用 windeployqt 自动部署 Qt 依赖
cd CetCANTestTool-Release
windeployqt CetCANTestTool.exe --no-translations

:: 手动复制 CAN 驱动 DLL
copy ..\CetCANTestTool\libs\ControlCAN.dll .
xcopy /E kerneldlls .\kerneldlls\
```

### 6.6 报文不显示

**问题**: 连接成功但报文列表无数据

**排查**:
1. 确认 CAN 总线上确实有数据（可用其他工具验证）
2. 检查过滤设置：`m_filtermode` 为 1（不接受IDs）时可能过滤了所有帧，改为 0（不过滤）
3. 确认波特率与总线匹配
4. 检查 "启动CAN" 是否已点击

### 6.7 高 DPI 显示异常

**问题**: 在高分辨率屏幕上界面显示模糊或错位

**说明**: 程序已在 `main.cpp` 中启用高 DPI 支持：
```cpp
QCoreApplication::setAttribute(Qt::AA_EnableHighDpiScaling);
QGuiApplication::setHighDpiScaleFactorRoundingPolicy(
    Qt::HighDpiScaleFactorRoundingPolicy::PassThrough);
```

---

## 附录A：Qt 5.15.2 详细安装步骤

### 下载 Qt 在线安装器

从 Qt 官方镜像下载（国内推荐清华镜像）：

```
https://mirrors.tuna.tsinghua.edu.cn/qt/official_releases/online_installers/
```

下载 `qt-unified-windows-x64-online.exe`。

### 运行安装器

1. 以管理员身份运行安装器，登录 Qt 账号（免费注册）
2. 选择安装目录，推荐 `C:\Qt`（路径不含中文和空格）
3. 展开 `Qt → Qt 5.15.2`，勾选以下组件：

| 组件 | 必选 |
|------|------|
| **MinGW 8.1.0 32-bit** | 必须 |
| Qt Charts | 可选 |
| Qt Creator | 建议 |

4. 展开 `Developer and Designer Tools`，勾选：

| 组件 | 说明 |
|------|------|
| **MinGW 8.1.0 32-bit** | 编译器工具链 |
| CMake | 可选 |

5. 完成安装后路径示例：

```
C:\Qt\5.15.2\mingw81_32\        <- Qt 库
C:\Qt\Tools\mingw810_32\        <- MinGW 工具链
C:\Qt\Tools\QtCreator\          <- IDE
```

### 验证安装

打开 Qt Creator，菜单 **工具 → 选项 → Kits**，确认存在自动检测到的 Kit，其中：
- 编译器：`MinGW 8.1.0 32-bit`
- Qt 版本：`Qt 5.15.2 (mingw81_32)`

## 附录B：插件部署说明

软件通过 `QPluginLoader` 在运行时加载扩展插件。**开发调试时**可将插件 DLL 放到 `CetCANTestTool-Release/plugins/` 目录下。

| 文件 | 功能 | 缺失影响 |
|------|------|----------|
| `CetLicensePlugin.dll` | 产品授权激活 | 弹出警告；缺失或激活失败均导致主界面禁用 |
| `CetUpdatePlugin.dll` | 在线版本更新检测 | 弹出警告，无更新检测 |
| `CetLogManagerPlugin.dll` | 日志管理窗口 | 构造时加载，缺失不警告但功能不可用 |
| `CetProgressPlugin.dll` | 进度显示 | 静默失败，不影响主功能 |
| `purchase.html` | 购买页面模板（试用提醒弹窗使用） | 试用购买页无法打开 |

> 插件加载受 SHA256 完整性校验保护：DLL 被替换或损坏时会拒绝加载并提示。加载失败时会显示 `QPluginLoader` 的详细错误信息（如依赖库缺失），而不是简单报告"缺少插件"。

## 附录C：运行验证与首次启动

**正常启动标志**：
- 主窗口出现，标题栏显示 `CAN测试工具 V3.7.x ...`
- 若插件已部署，启动后由 CetToolPluginContext 触发授权检测
- 激活成功后 centralWidget 可用

**启动故障排查**：

| 现象 | 原因 | 解决 |
|------|------|------|
| 启动闪退 | 缺少 Qt 或 MinGW 运行时 DLL | 用 `windeployqt.exe` 收集依赖 |
| 提示缺少 `ControlCAN.dll` | Release 目录中缺少该文件 | 从 `CetCANTestTool-Release/` 复制 |
| 弹出"缺少 CetLicensePlugin.dll" | 插件未部署 | 部署到 `plugins/` 目录 |
| 连接设备失败 | 驱动未安装或设备未插好 | 检查设备管理器 |

## 附录D：软件部署目录结构

将 `CetCANTestTool-Release/` 目录完整复制到目标路径，**不要单独移动 exe 文件**：

```
CetCANTestTool-Release/
├── CetCANTestTool.exe       <- 主程序
├── CetCommandLineTool.exe   <- 许可维护辅助工具（每日清理旧许可文件）
├── ControlCAN.dll           <- 设备通信库
├── CetProductWizard.dll     <- 产品向导组件（含完整性校验/试用提醒）
├── Qt5Core.dll              <- Qt 运行时
├── libgcc_s_dw2-1.dll       <- MinGW 运行时
├── LICENSE/                 <- 授权文件（license）
├── kerneldlls/              <- 各型号设备内核驱动
│   ├── CAN232.dll
│   ├── CANETE.dll
│   ├── CANET_TCP.dll
│   └── ...
├── platforms/               <- Qt 平台插件
├── imageformats/            <- Qt 图像格式插件
└── plugins/                 <- 功能插件（授权/升级/日志/进度）+ purchase.html
```
