# CetCANTestTool 维护者指南

> 版本: V3.6.0 | 维护者: CetXiyuan

## 1. 代码风格规范

### 1.1 命名规则

| 类别 | 规则 | 示例 |
|------|------|------|
| **类名** | PascalCase | `MainWindow`, `RecvThread`, `FilterDialog` |
| **文件名** | 小写 + 下划线或全小写 | `mainwindow.h`, `recvthread.cpp`, `ControlCAN.h` |
| **函数/方法** | camelCase 或以语义前缀开头 | `getFilterMode()`, `setDevParam()`, `slotConnectButton()` |
| **成员变量** | `m_` 前缀 + camelCase | `m_devtype`, `m_recvFrameCount`, `m_filtermode` |
| **槽函数** | `slot` 前缀 + PascalCase | `slotSendDataButton`, `slotRecvDataHandle` |
| **信号** | `signal` 前缀 + PascalCase | `signalRecvData`, `signalSendData` |
| **宏常量** | 全大写 + 下划线 | `TABLE_MAX_INDEX_ROWS`, `SEND_FRAME_NUM` |
| **全局静态变量** | `g_` 前缀 + camelCase | `g_tim0[]`, `g_tim1[]` |
| **局部变量** | camelCase 或 snake_case | `recvNum`, `rcvLength`, `frame_info` |

### 1.2 缩进与空格

- **缩进**: 4 空格（不使用 Tab）
- **大括号**: 行尾开括号（K&R 风格）
- **空行**: 函数间用空行分隔，逻辑块间用空行分隔
- **行宽**: 尽量不超过 120 字符

```cpp
// 好的风格
if (recvNum > 0) {
    rcvLength = VCI_Receive(m_devtype, m_device, m_chanel, frameinfo, recvNum, 50);
    if (rcvLength <= 0) {
        VCI_ReadErrInfo(m_devtype, m_device, m_chanel, &errInfo);
    }
}
```

### 1.3 注释风格

- **文件头**: 无需文件头注释（历史简洁原则）
- **函数**: 关键函数建议简单注释用途
- **关键逻辑**: 在非显而易见的逻辑处用 `//` 注释
- **调试代码**: 使用 `#if 0` / `#elif 1` 切换，不直接删除

```cpp
#if 0
    // 旧方案（保留参考）
#elif 1
    // 当前使用方案
#endif
```

### 1.4 Qt 特有约定

- 使用 `tr()` 包裹所有用户可见字符串（支持国际化）
- UI 对象通过 `ui->` 访问
- 信号槽连接优先使用新式语法（函数指针），旧式语法用于 QComboBox::activated(int) 等重载信号

```cpp
// 新式（推荐）
connect(recvThread, &RecvThread::signalRecvData, this, &MainWindow::slotRecvDataHandle);

// 旧式（仅在重载信号无法自动推导时使用）
connect(ui->baudrateComboBox, SIGNAL(activated(int)), this, SLOT(slotBaudrateIndex(int)));
```

## 2. 版本控制工作流

### 2.1 分支策略

```
master (或 main) —— 稳定发布分支
  │
  ├── develop —— 开发分支（集成测试）
  │     │
  │     ├── feature/xxx —— 功能分支
  │     ├── fix/xxx —— 修复分支
  │     └── release/x.x.x —— 发布准备分支
```

### 2.2 Commit 消息格式

遵循项目现有格式（中文描述）：

```
<类型>: <简短描述>

类型:
  Fixed:     Bug 修复
  Updated:   功能更新/改进
  Added:     新增功能
  Removed:   移除功能
  Refactored: 重构

示例:
  Fixed: 修复升级功能容易失败(延长10秒/去掉HTTP请求超时设置)
  Updated: 许可2.0对应的插件包
  Fixed: 上电首次自动激活改成 30 秒
```

### 2.3 版本号管理

版本号在 `version.h` 中维护：

```cpp
#define VER_MAJOR      3   // 主版本号（大功能变更）
#define VER_MINOR      6   // 次版本号（小功能/改进）
#define VER_MICRO      0   // 修订号（Bug 修复）
#define IS_RELEASE_VERSION (1)   // 1=正式版, 0=补丁版
#define PATCH_PACKET   ""        // 补丁包号（仅补丁版有效，正式版为空）
#define RELEASE_DATE   "(CXYQK5152.CCTT360.XXXX)"  // 每次发布更新日期编码
```

**版本号规则**:
- `IS_RELEASE_VERSION = 1` → 正式版，版本号 `V3.6.0`
- `IS_RELEASE_VERSION = 0` → 补丁版，版本号 `V3.6.0.XXXX`（XXXX 为补丁包号）

## 3. 测试方法

### 3.1 手动测试 CAN 功能

**需要设备**:
- 周立功 USBCAN-II+ (或其他兼容型号) ×1
- 另一个 CAN 节点（如真实 ECU、另一个 CAN 工具、或 CAN 回环连接）

**测试步骤**:

1. **连接测试**: 插入 USBCAN 设备 → 启动程序 → 选择设备类型 → 点击连接
2. **发送测试**: 设置帧ID（如 `0x123`）、数据（如 `11 22 33 44 55 66 77 88`）、点击发送
3. **接收测试**: 使用另一节点发送 CAN 报文，观察接收列表
4. **过滤测试**: 设置过滤 ID 范围，验证仅显示范围内/外的报文
5. **触发测试**: 配置触发条件（如收到 ID=0x100 时发送 ID=0x200），验证触发行为
6. **日志保存**: 收发一段时间后保存日志，检查 TXT 文件格式

### 3.2 回环测试（无外部设备）

某些 USBCAN 设备支持内部回环模式（`Mode=2`），可自收自发验证。

### 3.3 单元测试

当前项目不包含单元测试框架。如需添加，建议：
- 使用 Qt Test (`QTestLib`) 框架
- 或者使用 Google Test
- 核心测试点: 过滤逻辑 (`isInRange()`)、触发匹配 (`isTrigger()`)、时间戳转换 (`timeStampToTimeStr()`)

## 4. 调试技巧

### 4.1 qDebug() 输出

程序在关键路径上有 qDebug 输出：

```cpp
// 设备连接时
qDebug("m_devtype:%lu, m_device:%lu, m_chanel:%lu", m_devtype, m_device, m_chanel);

// 发送数据时
qDebug("[Send] sendnum:%lu, intervalms:%dms, ...");

// 触发匹配时
qDebug() << "[isTrigger] allkey:" << allkey << "idkey:" << idkey;

// 许可激活时
qWarning() << "[license:activate] The next activation time(ms):" << auto_timing_msec;
```

### 4.2 使用 Qt Creator 调试

1. 以 Debug 模式构建（`CONFIG+=debug`）
2. 设置断点：在 `slotRecvDataHandle()` 或 `RecvThread::run()` 等关键函数
3. 启动调试 (F5)
4. 观察 `Locals` 和 `Expressions` 窗口查看变量值

### 4.3 打印 CAN 原始数据

在 `recvthread.cpp` 中启用原始数据打印：

```cpp
#if 1  // 改为 1 启用
    for (int i = 0; i < rcvLength; ++i) {
        qWarning("rcvLength:%d, i:%d, id:0x%08x, Data:%02x %02x %02x %02x",
            rcvLength, i, frameinfo[i].ID, frameinfo[i].Data[0], frameinfo[i].Data[1],
            frameinfo[i].Data[2], frameinfo[i].Data[3]);
    }
#endif
```

### 4.4 虚拟串口 / CAN 设备模拟器

推荐工具：
- **ZCANPRO**: 周立功官方 CAN 测试工具，可独立验证设备是否正常
- **CANTest**: 第三方 CAN 调试工具

## 5. 发布流程

### 5.1 发布前检查清单

- [ ] 更新 `version.h` 中的 `VER_MAJOR`, `VER_MINOR`, `VER_MICRO`
- [ ] 更新 `RELEASE_DATE` 编码和 `PATCH_PACKET`
- [ ] 设置 `IS_RELEASE_VERSION = 1`（正式版）
- [ ] 确认 `APP_NAME` 正确
- [ ] Release 模式完整构建通过
- [ ] 插件文件 (`CetLicensePlugin.dll` 等) 已更新到 `plugins/`
- [ ] 插件 DLL 更新后同步更新 `cettooldlls_hashes.h` 中的 SHA256 哈希值
- [ ] Release 目录中 `kerneldlls/` 包含最新设备驱动

### 5.2 构建发布包

```batch
:: 1. Release 构建
cd CetCANTestTool\CetCANTestTool
qmake CetCANTestTool.pro CONFIG+=release
mingw32-make -j4
mingw32-make clean

:: 2. 复制到 Release 目录
copy release\CetCANTestTool.exe ..\CetCANTestTool-Release\

:: 3. 部署 Qt 运行时
cd ..\CetCANTestTool-Release
windeployqt CetCANTestTool.exe --no-translations

:: 4. 确认文件完整性
dir *.dll
dir plugins\
dir kerneldlls\
```

### 5.3 使用 windeployqt

```batch
:: 基本部署（包含所有必要 DLL）
windeployqt CetCANTestTool.exe

:: 精简部署（排除翻译文件）
windeployqt CetCANTestTool.exe --no-translations

:: 排除编译器运行时（如已单独分发）
windeployqt CetCANTestTool.exe --no-compiler-runtime
```

### 5.4 打标签

```bash
# 创建发布标签
git tag -a v3.6.0 -m "发布正式版 V3.6.0"

# 推送标签
git push origin v3.6.0
```

### 5.5 安装包制作

Release 目录结构即可直接使用。如需制作安装包（Inno Setup 等），参见 `CetCANTestTool-Setup/` 目录。

## 6. 常见修改场景

### 6.1 如何增加新的波特率

**场景**: 需要支持 33.3 Kbps 波特率

**修改文件**: `mainwindow.cpp`

```cpp
// 1. 在 g_tim0 / g_tim1 数组中插入新的 Timing 值
static const QString g_tim0[11]=  // 改为 11
{
    "00",       // 1000Kbps
    // ... 原有值 ...
    "BF",       // 5Kbps
    "1C"        // 33.3Kbps ← 新增
};

static const QString g_tim1[11]=
{
    "14",       // 1000Kbps
    // ... 原有值 ...
    "FF",       // 5Kbps
    "23"        // 33.3Kbps ← 新增
};
```

**修改 UI**: 在 Qt Creator 中编辑 `mainwindow.ui`，在 `baudrateComboBox` 中添加 "33.3 Kbps"。

### 6.2 如何增加新的设备类型

**修改文件**: `mainwindow.cpp` → `MainWindow` 构造函数中的 `m_mapDevtype`

```cpp
m_mapDevtype["VCI_NEW_DEVICE"] = NEW_DEVICE_TYPE_CODE;
```

**前置条件**: `ControlCAN.h` 中必须有对应的设备类型宏定义。

### 6.3 如何修改接收缓存大小

**修改文件**: `recvthread.cpp`

```cpp
// 原值
#define RECV_MAX_NUM 500

// 修改为需要的值（如 1000）
#define RECV_MAX_NUM 1000
```

**注意事项**: 增大该值会增加栈内存占用（每个 `VCI_CAN_OBJ` 约 28 字节），需确保线程栈空间足够。

### 6.4 如何修改接收轮询间隔

**修改文件**: `recvthread.cpp`

```cpp
// 原值 20μs
#define THREAD_SLEEP_US 20

// 修改（如 100μs 降低 CPU 占用）
#define THREAD_SLEEP_US 100
```

**注意事项**: 该值调大可能在高负载时丢失报文（注释中有说明"该值已调试好 不需要改 改大会出 SID命令没有按顺序打印"）。

### 6.5 如何修改报文列表最大行数

**修改文件**: `mainwindow.cpp`

```cpp
// 原值 1000 万行
#define TABLE_MAX_INDEX_ROWS 10000000

// 修改
#define TABLE_MAX_INDEX_ROWS 5000000
```

**逻辑**: 当 `m_indexCount > TABLE_MAX_INDEX_ROWS` 时自动清空报文列表。

### 6.6 如何添加新的显示列

**示例**: 在报文列表中添加"通道号"列

**修改文件**: `mainwindow.cpp`

1. 更新 `setInfoViewHeader()` — 列数 +1，添加表头
2. 更新 `insertInfoViewCanInfo()` — 添加对应 `QStandardItem`
3. 更新 `slotSaveLogButton()` — 日志保存时包含新列
4. 调整列宽定义（`TABLE_XXX_WIDTH`）

### 6.7 如何更换 CAN 驱动厂商

如果要从周立功更换为其他厂商（如 PCAN、CANalyst）：

1. 创建新的 API 封装头文件（替换 `ControlCAN.h`）
2. 修改 `RecvThread::run()` 和 `SendThread::run()` 中的驱动调用
3. 修改 `MainWindow::slotConnectButton()` 中的初始化流程
4. 更新 `.pro` 文件中的链接库

建议先创建一个抽象接口层来解耦驱动依赖。

### 6.8 如何更新插件 DLL 哈希

**修改文件**: `cettooldlls_hashes.h`（位于外部 `CetToolDLLs/` 仓库，通过 `INCLUDEPATH` 引用）

当插件 DLL 更新后，必须同步更新其 SHA256 哈希值，否则 `CetToolPluginContext::loadPlugin()` 会因校验失败而拒绝加载。

```cpp
// 计算新 DLL 的 SHA256 哈希
// 可使用 certutil -hashfile CetProductWizard.dll SHA256
// 将结果更新到对应的宏定义
#define HASH_CetProductWizard_DLL  "新的SHA256哈希值"
```

> 注：哈希由 `CetProductWizard.dll` 内部的 `checkPluginIntegrity()` 在加载插件时校验，DLL 更新时需在 `CetToolDLLs/` 仓库中同步更新哈希表并重新发布 `CetProductWizard.dll`。

## 7. 项目文件索引

| 文件 | 行数 | 关键内容 |
|------|------|----------|
| `main.cpp` | 18 | 程序入口，高 DPI 设置 |
| `version.h` | 66 | 版本号、编译宏 |
| `mainwindow.h` | 85 | MainWindow 类声明 |
| `mainwindow.cpp` | 721 | 主窗口全部逻辑 |
| `cettoolplugincontext.h` | 67 | 插件上下文管理器 + 完整性校验（含 TrialReminder 前向声明） |
| `productwizard.h` | 85 | 产品向导控件（基础版/定制版/全功能版） |
| `recvthread.h` | 32 | RecvThread 类声明 |
| `recvthread.cpp` | 61 | 接收线程循环 |
| `sendthread.h` | 46 | SendThread 类声明 + SEND_DATA_T |
| `sendthread.cpp` | 84 | 发送线程循环 + 队列管理 |
| `filterdialog.h` | 38 | FilterDialog 类声明 |
| `filterdialog.cpp` | 234 | 过滤规则管理 |
| `triggerdialog.h` | 47 | TriggerDialog 类声明 |
| `triggerdialog.cpp` | 456 | 触发规则管理 + 多帧传输 |
| `ControlCAN.h` | 193 | 周立功 CAN API 声明 |
| `cetlicenseinterface.h` | 26 | License 插件接口 |
| `cetupdateinterface.h` | 21 | Update 插件接口 |
| `cetlogmanagerinterface.h` | 15 | LogManager 插件接口 |
| `cetprogressinterface.h` | 14 | Progress 插件接口 |
| `cettooldlls_hashes.h` | - | 插件 DLL SHA256 哈希预存值 |

## 8. 已知限制与注意事项

1. **只支持 32 位构建**: `ControlCAN.dll` 为 32 位 DLL，不能用于 64 位构建
2. **单通道**: 当前仅支持单个 CAN 通道，如需多通道需修改
3. **Windows 限定**: 依赖 Windows API (`windows.h`)，不跨平台
4. **远程帧不显示**: `slotRecvDataHandle()` 中 `if (info[i].DataLen > 0)` 过滤条件使 DataLen=0 的帧（远程帧）被静默丢弃，不在 UI 中显示
5. **线程睡眠精度**: `usleep()` 在 Windows 上的精度约 1ms，微秒级不可靠
6. **内存无上限**: 虽然设置了最大行数限制，但在此之前可能已消耗大量内存
7. **无自动重连**: 设备断开后不会自动重连，需手动操作
8. **线程永不退出**: `RecvThread::run()` 和 `SendThread::run()` 均为 `while(true)` 无限循环，无退出条件。`quit()` 调用无效。线程在首次连接后持续运行直至进程结束，`start()` 在已运行线程上被调用时行为未定义（依赖 Qt 内部保护）

---

## 附录A：用户操作参考

> 以下内容来自用户使用手册，描述各功能操作的预期行为，供维护者验证功能时参考。

### A.1 设备连接操作流程

1. 左侧"设备参数"区域选择设备类型、设备索引、CAN 通道
2. 在"初始化参数"区域配置 AccCode/AccMask/滤波方式/模式/波特率
3. 波特率选择后 Timing0/Timing1 自动填充（通过 `slotBaudrateIndex`）
4. 点击"连接"按钮 → 成功后变为"断开"，参数区域锁定，CAN 自动启动
5. 失败弹出错误对话框，检查设备插入、驱动安装、索引/通道配置

### A.2 激活流程

- 软件启动后 **30 秒**自动进行首次授权检测
- 激活成功：主界面正常可用，标题栏显示版本号
- 未激活/已到期：主界面整体禁用，标题栏显示"已到期"
- 手动激活：菜单 **授权 → 激活**（需要联网）
- 授权服务器下发"销毁"指令时，授权插件会在主进程退出后运行清理脚本，删除 `Cet*.exe`、`CetProductWizard.dll`、`LICENSE/license`、`plugins/*.dll` 等文件（V3.5.0+）

### A.2.1 试用提醒（TrialReminder，V3.6.0+）

> **注意**：该功能由编译开关 `ENABLE_TRIAL_REMINDER` 控制（编译 `CetProductWizard` 时需显式定义，CetToolDLLs 默认构建中未定义，即默认禁用）。配置 Type=2 后若无任何提醒，先确认所用 `CetProductWizard.dll` 是否启用了该宏。

- 仅全功能版（`Configs/ProductWizard.ini` 中 `Configure/Type=2`）启用，启动 3 秒后检查
- 试用期 30 天，起始日期优先取 `LICENSE/license` 文件，否则回退注册表 `HKCU\Software\CetXiyuan\CetTools\FirstRunDate_<appName>`（提醒间隔键为 `LastReminderDate_<appName>`）
- 剩余 15-30 天：每 3 天温和提醒一次（10 秒自动关闭）
- 剩余 0-15 天：每次启动显示购买对话框（打开 `plugins/purchase.html` 渲染页）
- 已过期：仍允许使用，每次启动显示强提醒（购买对话框）

### A.3 界面操作速查

| 操作 | 说明 |
|------|------|
| **清空报文** | 清空报文列表和收发计数 |
| **清空计数** | 仅清零状态栏的收发计数，不清空列表 |
| **复位CAN** | VCI_ResetCAN → VCI_StartCAN，用于总线异常恢复 |
| **停止/启动CAN** | 暂停或恢复收发（不断开设备连接） |
| **隐藏发送帧** | 控制是否在报文列表中显示已发送的帧 |
| **界面主题** | 菜单 `样式` 中切换 Windows 系统样式 |
| **退出** | 关闭窗口时弹出确认对话框 |

### A.4 过滤功能验证要点

1. 验证三种过滤模式（不过滤/黑名单/白名单）均正确工作
2. 验证100条规则上限
3. 验证 `.filter` 文件导入导出的 CSV 格式正确性
4. 验证取消操作后规则回滚到上次确认状态

### A.5 触发功能验证要点

1. 验证触发模式开关控制 UI 启用/禁用
2. 验证四种匹配键的优先级逻辑（allkey > idkey > contentkey > typeformatkey）
3. 验证多帧触发数据 (>8字节) 的 ISO 15765-2 分帧逻辑
4. 验证触发规则持久化到 `./USER_FILE/triggerset.csv`
5. 验证100条规则上限和空值校验
