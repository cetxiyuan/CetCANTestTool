# CetCANTestTool 架构设计

> 版本: V3.4.0 | 基于 Qt 5.15.2 (MinGW, 32-bit) | Windows

## 1. 整体架构概览

CetCANTestTool 是一个基于 Qt Widgets 的 Windows 桌面 CAN 总线测试工具，使用周立功 USBCAN 系列设备通过 ControlCAN API 进行 CAN 报文的收发、过滤、触发与分析。

```
┌──────────────────────────────────────────────────────────────┐
│                       MainWindow (UI层)                       │
│  ┌──────────┬──────────┬──────────┬──────────┬────────────┐  │
│  │ 设备管理  │  CAN配置  │ 报文显示  │ 过滤/触发 │  日志/保存  │  │
│  └──────────┴──────────┴──────────┴──────────┴────────────┘  │
├──────────────────────────────────────────────────────────────┤
│                    插件系统 (Plugin Layer)                     │
│  ┌──────────────┬──────────────┬──────────────┬────────────┐  │
│  │ LicensePlugin │ UpdatePlugin │ LogManager   │ Progress   │  │
│  └──────────────┴──────────────┴──────────────┴────────────┘  │
├──────────────────────────────────────────────────────────────┤
│                    线程层 (Thread Layer)                       │
│  ┌──────────────────────────┐ ┌───────────────────────────┐  │
│  │       RecvThread          │ │       SendThread          │  │
│  │  (QThread, HighestPrior)  │ │  (QThread, NormalPrior)   │  │
│  └──────────────────────────┘ └───────────────────────────┘  │
├──────────────────────────────────────────────────────────────┤
│                   驱动层 (Driver Layer)                        │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │        ControlCAN.dll (周立功 USBCAN API)                  │ │
│  │   VCI_OpenDevice / VCI_InitCAN / VCI_StartCAN              │ │
│  │   VCI_Transmit / VCI_Receive / VCI_ResetCAN                │ │
│  └──────────────────────────────────────────────────────────┘ │
├──────────────────────────────────────────────────────────────┤
│                   硬件层 (Hardware Layer)                      │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │   USBCAN-I / USBCAN-II+ / USBCAN-2A / USBCAN-E-U / ...   │ │
│  └──────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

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

## 2. 模块划分与职责

| 模块 | 目录 | 职责 |
|------|------|------|
| `mainwindow` | `mainwindow/` | 主窗口 UI、设备连接管理、报文显示、插件加载、日志保存 |
| `thread` | `thread/` | CAN 数据收发后台线程（RecvThread / SendThread） |
| `filter` | `filter/` | CAN ID 过滤对话框，支持过滤规则导入导出 |
| `trigger` | `trigger/` | 条件触发发送对话框，支持 CSV 持久化 |
| `includes` | `includes/` | 周立功 ControlCAN.h API 头文件 |

### 2.1 主窗口模块（mainwindow）

- **MainWindow**：核心主窗口，管理所有 UI 组件、设备连接生命周期、收发帧数统计
- **外部依赖**：链接 `CetProductWizard.dll` 获取 ProductWizard 组件；授权/更新/日志插件通过 `QPluginLoader` 从 `plugins/` 目录动态加载
- **ProductWizard**：产品向导控件（功能定制对话框）

### 2.2 线程模块（thread）

- **RecvThread**：继承 `QThread`，循环调用 `VCI_Receive()` 接收 CAN 报文，通过信号通知主线程
- **SendThread**：继承 `QThread`，维护发送队列，循环调用 `VCI_Transmit()` 发送 CAN 报文

### 2.3 过滤模块（filter）

- **FilterDialog**：CAN ID 过滤设置对话框，支持"不接受/仅接收"两种过滤模式，过滤规则可导入导出（`.filter` 文件）

### 2.4 触发模块（trigger）

- **TriggerDialog**：条件触发设置对话框，配置触发条件（CAN ID/帧类型/数据）与对应的触发发送帧

## 3. 核心类/组件

### 3.1 MainWindow

**继承**: `QMainWindow`

**职责**: 应用程序主窗口，管理设备连接、报文收发、过滤/触发、插件系统。

**重要公共方法**:

| 方法 | 说明 |
|------|------|
| `void initFeaturesPlugin()` | 初始化插件系统（License/Update/LogManager/Progress） |
| `void insertInfoViewCanInfo(bool isSend, const VCI_CAN_OBJ *info)` | 向报文列表视图中插入一条 CAN 报文 |
| `void setInfoViewHeader()` | 设置报文列表视图的表头（序号/时间/方向/帧ID 等 8 列） |
| `void keyPressEvent(QKeyEvent *event)` | 键盘事件处理（支持多行 Ctrl+C 复制） |
| `void closeEvent(QCloseEvent *event)` | 关闭事件处理（退出确认对话框） |

**信号**:

| 信号 | 说明 |
|------|------|
| `void signalActivate()` | 触发激活流程 |

**公共槽**:

| 槽函数 | 说明 |
|--------|------|
| `void slotConnectButton()` | 连接/断开 CAN 设备，执行 `VCI_OpenDevice` → `VCI_InitCAN` → `VCI_StartCAN` |
| `void slotStartCANButton()` | 启动 CAN（`VCI_StartCAN` + 启动收发线程）；停止时仅暂停接收信号，发送功能保持可用 |
| `void slotResetCANButton()` | 复位 CAN 控制器（`VCI_ResetCAN` → `VCI_StartCAN`） |
| `void slotSendDataButton()` | 构造 SEND_DATA_T 并加入发送队列 |
| `void slotRecvDataHandle(const VCI_CAN_OBJ *info, int recvlen)` | 接收数据处理：过滤 → 触发判断 → 显示 |
| `void slotShowSendFrame(const VCI_CAN_OBJ &info)` | 已发送帧显示到报文列表 |
| `void slotFilterDialog()` | 打开过滤对话框，读取过滤参数 |
| `void slotTriggerDialog()` | 打开触发对话框，读取触发参数 |
| `void slotSaveLogButton()` | 将报文列表导出为 TXT 日志文件 |
| `void slotBaudrateIndex(int index)` | 切换波特率时更新 Timing0/Timing1 显示 |
| `void slotClearCountButton()` | 清零收发帧计数器 |
| `void slotClearInfoButton()` | 清空报文列表视图 |
| `void slotSendTextChanged(const QString &text)` | 发送数据输入变化时自动计算 DLC |
| `void slotThreadMessage(const QString &message)` | 线程错误消息弹窗 |

**关键成员**:

```cpp
DWORD m_devtype;           // 设备类型 (VCI_USBCAN1, VCI_USBCAN2 ...)
DWORD m_device;            // 设备索引号
DWORD m_chanel;            // CAN 通道号
uint m_recvFrameCount;     // 接收帧计数
uint m_sendFrameCount;     // 发送帧计数
int m_filtermode;          // 过滤模式 (0=不过滤 1=不接受IDs 2=仅接收IDs)
int m_triggermode;         // 触发模式
QMap<QString, QList<SEND_DATA_T>> m_trigmap;  // 触发条件→发送数据映射
```

### 3.2 RecvThread

**继承**: `QThread`

**职责**: 后台线程持续从 CAN 设备接收报文。

**公共方法**:

| 方法 | 说明 |
|------|------|
| `void setDevParam(DWORD devtype, DWORD device, DWORD chanel)` | 设置设备参数 |
| `void setThrowRecvSignal(bool throwrecvsignal)` | 控制接收信号发射开关 |

**信号**:

| 信号 | 触发时机 |
|------|----------|
| `void signalRecvData(const VCI_CAN_OBJ *info, int recvlen)` | 每次 `VCI_Receive()` 成功获取数据后发射 |

**关键常量**:

```cpp
#define THREAD_SLEEP_US 20    // 接收循环间隔 20μs
#define RECV_MAX_NUM 500      // 单次最大接收帧数
```

### 3.3 SendThread

**继承**: `QThread`

**职责**: 后台线程维护发送队列并逐帧发送 CAN 报文。

**公共方法**:

| 方法 | 说明 |
|------|------|
| `void setDevParam(DWORD devtype, DWORD device, DWORD chanel)` | 设置设备参数 |
| `void setThrowSendSignal(bool throwsendsignal)` | 控制发送信号发射开关 |
| `void addSendData(const SEND_DATA_T *send)` | 向发送队列添加待发送帧（线程安全，使用 `QMutex`） |

**信号**:

| 信号 | 触发时机 |
|------|----------|
| `void signalSendData(const VCI_CAN_OBJ &info)` | 每次 `VCI_Transmit()` 发送前发射（用于 UI 回显） |
| `void signalMessage(const QString &message)` | `VCI_Transmit()` 返回失败时发射错误信息 |

**数据结构 SEND_DATA_T**:

```cpp
struct SEND_DATA_T {
    VCI_CAN_OBJ can;      // CAN 帧内容
    ULONG sendnum;        // 发送帧数
    int intervalms;       // 发送间隔(毫秒)
};
```

### 3.4 FilterDialog

**继承**: `QDialog`

**职责**: CAN ID 过滤配置对话框。支持两种过滤模式（不过滤/不接受指定IDs/仅接收指定IDs），支持过滤规则 CSV 导入导出。

**公共方法**:

| 方法 | 说明 |
|------|------|
| `int getFilterMode()` | 获取当前过滤模式 (0/1/2) |
| `int getFilterParam(uint32_t *fromLowHex, uint32_t *toHighHex)` | 获取过滤 ID 范围数组，返回条目数 |

**槽函数**:

| 槽 | 说明 |
|----|------|
| `void slotModeComboBox(int index)` | 切换过滤模式 |
| `void slotAdditionButton()` | 添加一条过滤规则 |
| `void slotClearButton()` | 清空所有过滤规则 |
| `void slotExportButton()` | 导出过滤规则为 `.filter` 文件 |
| `void slotImportButton()` | 从 `.filter` 文件导入过滤规则 |
| `void slotDelTableWidget(int row, int column)` | 点击删除列删除对应行 |

### 3.5 TriggerDialog

**继承**: `QDialog`

**职责**: 条件触发发送配置对话框。配置接收报文触发的条件（CAN ID、帧类型、数据匹配）与对应的响应发送帧。

**公共方法**:

| 方法 | 说明 |
|------|------|
| `int getTriggerMode()` | 获取触发模式 (0=关闭) |
| `void getTriggerParam(QMap<QString, QList<SEND_DATA_T>> &trigmap)` | 获取触发配置映射表 |
| `void exportToFileCSV(const QString &filepath, const QTableWidget *tableWidget)` | 导出配置为 CSV |
| `void importFromFileCSV(const QString &filepath, QTableWidget *tableWidget)` | 从 CSV 导入配置 |

## 4. 关键数据流

### 4.1 接收数据流

```
┌──────────┐     VCI_GetReceiveNum()      ┌──────────┐
│  CAN总线  │ ──────────────────────────→ │ RecvThread│
│ (硬件设备) │                              │  ::run()  │
└──────────┘                              └────┬─────┘
                                               │ recvNum > 0
                                               ↓
                                        VCI_Receive(frameinfo)
                                               │
                                               │ emit signalRecvData(frameinfo, rcvLength)
                                               ↓
                                     ┌─────────────────────┐
                                     │ MainWindow::        │
                                     │ slotRecvDataHandle() │
                                     └─────────┬───────────┘
                                               │
                          ┌────────────────────┼────────────────────┐
                          ↓                    ↓                    ↓
                    ┌──────────┐        ┌──────────────┐    ┌──────────┐
                    │ 过滤判断  │        │  触发匹配判断  │    │ UI 显示  │
                    │ isInRange│        │  isTrigger()  │    │ insertInfo│
                    └──────────┘        └──────┬───────┘    │ ViewCanInfo│
                                               │ 命中          └──────────┘
                                               ↓
                                        SendThread::
                                        addSendData()
```

### 4.2 发送数据流

```
用户点击"发送"按钮
    │
    ↓
MainWindow::slotSendDataButton()
    │  解析 frameID, sendData, frameType, sendNum, intervalms
    │  构造 SEND_DATA_T send
    ↓
SendThread::addSendData(&send)
    │  QMutex 保护, push_back 到 m_sendlist
    ↓
SendThread::run()
    │  while(true) 循环, usleep(20)
    │  遍历 m_sendlist
    │
    ├─→ emit signalSendData(senddata.can)    // UI 回显
    └─→ VCI_Transmit(devtype, device, chanel, &senddata.can, 1)
        │
        ├── 成功: 间隔等待后发送下一帧
        └── 失败: emit signalMessage("发送失败!")
```

## 5. 依赖关系

### 5.1 外部库

| 库 | 用途 | 路径 |
|----|------|------|
| `ControlCAN.dll` / `ControlCAN.lib` | 周立功 USBCAN 设备驱动 API | `libs/`（编译时链接）, 运行时与 exe 同目录 |
| `CetProductWizard.dll` | 产品向导组件（链接时依赖） | 运行时与 exe 同目录 |
| 插件 DLL（License/Update/Log/Progress） | 授权/更新/日志管理（动态加载） | `plugins/` |
| Qt 5.15.2 (MinGW 32-bit) | GUI 框架 | 系统安装 |

### 5.2 Qt 模块

```pro
QT += core gui network widgets
```

| 模块 | 用途 |
|------|------|
| `QtCore` | QThread, QMutex, QTimer, QSettings, 信号/槽 |
| `QtGui` | QKeyEvent, 剪贴板, 高DPI 缩放 |
| `QtWidgets` | QMainWindow, QDialog, QTableView, QStatusBar, QActionGroup |
| `QtNetwork` | QNetworkInterface（插件网络相关） |

### 5.3 内部模块依赖

```mermaid
graph TD
    mainwindow --> thread
    mainwindow --> filter
    mainwindow --> trigger
    thread --> includes
    filter --> includes
    trigger --> thread
    trigger --> includes
```

- **mainwindow → thread**: MainWindow 持有 RecvThread/SendThread 指针，连接信号槽
- **mainwindow → filter**: MainWindow 持有 FilterDialog 指针，读取过滤参数
- **mainwindow → trigger**: MainWindow 持有 TriggerDialog 指针，读取触发参数
- **trigger → thread**: TriggerDialog 包含 sendthread.h (使用 SEND_DATA_T 结构)
- **全模块 → includes**: 所有模块依赖 ControlCAN.h (VCI_CAN_OBJ, VCI_* API)

## 6. 设计决策与取舍

### 6.1 收发线程独立分离

**决策**: 接收线程和发送线程作为两个独立的 `QThread` 子类分离。

**理由**:
- **优先级独立**: 接收线程使用 `HighestPriority` 确保数据不丢失，发送线程使用 `NormalPriority`
- **解耦**: 接收和发送互不阻塞，避免高负载发送导致接收丢帧
- **简单**: 相比使用单个线程+事件循环，独立线程更直观，调试更容易

**权衡**: 增加了线程间同步的复杂度（主线程与收发线程通过信号/槽通信，Qt 自动处理线程安全）

### 6.2 使用 USBCAN 设备（而非 CANalyst/PCAN 等）

**决策**: 选择周立功 USBCAN 系列设备，使用 ControlCAN.dll 驱动。

**理由**:
- 国内工业领域广泛使用，采购方便
- ControlCAN API 提供完善的 C 接口（`VCI_OpenDevice`, `VCI_Receive`, `VCI_Transmit` 等）
- 支持多设备类型（USBCAN1/2/E-U/2E-U 等），兼容性好

**权衡**: 绑定周立功厂商生态，迁移到其他厂商设备需要重写驱动层

### 6.3 插件化扩展功能

**决策**: 授权、更新、日志管理等功能通过 `QPluginLoader` 动态加载外部 DLL。

**理由**:
- 核心主程序保持精简（仅 CAN 收发功能）
- 插件可独立更新升级，无需重新编译主程序
- 不同产品线可复用相同插件

**权衡**: 增加了运行时依赖，缺少插件时需优雅降级

### 6.4 QStandardItemModel 作为报文列表数据模型

**决策**: 使用 `QStandardItemModel` 管理 CAN 报文列表数据。

**理由**:
- Qt 内置，无需额外依赖
- 支持行操作（添加、排序），满足需求
- 配合 `QTableView` 直接显示

**权衡**: 当报文行数超过 1000 万行时自动清空（`TABLE_MAX_INDEX_ROWS`），避免内存溢出

## 7. 扩展点

| 扩展点 | 说明 | 涉及文件 |
|--------|------|----------|
| 新增设备类型 | 在 `m_mapDevtype` 中添加新设备类型映射 | `mainwindow.cpp:234-252` |
| 新增波特率 | 在 `g_tim0[]` / `g_tim1[]` 数组及 `baudrateComboBox` 中增加条目 | `mainwindow.cpp:46-72`, UI 文件 |
| 新增发送模式 | 修改 `SendType` 发送类型处理（0=正常/1=单次/2=自发自收/3=单次自发自收） | `mainwindow.cpp:621`, `triggerdialog.cpp` |
| 新增插件接口 | 继承 `QObject`，实现纯虚接口类，使用 `Q_DECLARE_INTERFACE` | `mainwindow/*interface.h` |
| 接收缓存调整 | 修改 `RECV_MAX_NUM` (当前 500) | `recvthread.cpp:6` |
| 接收循环间隔 | 修改 `THREAD_SLEEP_US` (当前 20μs) | `recvthread.cpp:4` |
| 表格最大行数 | 修改 `TABLE_MAX_INDEX_ROWS` (当前 10,000,000) | `mainwindow.cpp:44` |
| UI 样式扩展 | 添加 `QStyleFactory` 新样式方案 | `mainwindow.cpp:214-220` |

---

## 附录A：项目定位

CetCANTestTool 是一款面向嵌入式开发工程师的 **CAN 总线报文收发与分析工具**，基于周立功 USBCAN 系列适配器（USBCAN-I+、USBCAN-II+、USBCAN2A、USBCAN_E_U、USBCAN_2E_U）与 ControlCAN 驱动库开发。支持 CAN 报文实时接收/过滤/触发自动回复/日志导出等核心功能，并通过插件机制集成授权、在线升级、日志管理等扩展能力。

## 附录B：插件授权检测机制

主窗口通过 `loadPlugin(dllName)` 使用 `QPluginLoader` 动态加载插件：

```
插件加载路径（优先）: D:/Program Files (x86)/CetXiyuan/CetToolDLLs/plugins/
备用路径:           ./plugins/
```

**授权检测流程**：
- 启动 30 秒后首次静默激活
- 每次激活失败，下次等待时间翻倍（30min → 60min → 120min ...）
- 未激活时 `centralWidget` 整体禁用
- 用户可手动点击菜单 **授权 → 激活** 触发窗口式激活

**激活结果枚举**：

```cpp
enum ActivateResult {
    ACTIVATE_CANCEL = 0,  // 激活取消
    ACTIVATE_OK,          // 激活成功
    ACTIVATE_ER           // 激活失败
};
```

## 附录C：版本号编码规则

版本号编码格式（`RELEASE_DATE` 宏）：

```
(CXYQKXXX.CCTTnnn.YMD)
  CXYQKXXX = CetXiyuan Qt Kernel + Qt版本 (如 5152 = Qt 5.15.2)
  CCTTnnn  = CetCANTestTool + 版本序号 (如 340 = V3.4.0)
  YMD      = 年月日编码 (如 G631 = 2026年6月25日)
```

| 宏 | 说明 |
|----|------|
| `IS_RELEASE_VERSION` | 1=正式版, 0=补丁版 |
| `VER_MAJOR/MINOR/MICRO` | 主/次/小版本号 |
| `PATCH_PACKET` | 补丁包号（仅补丁版追加） |
| `APP_VERSION` | 最终版本字符串 |

## 附录D：支持的设备型号（当前启用）

| 设备名称 | 枚举值 | 说明 |
|---------|--------|------|
| VCI_USBCAN1(I+) | VCI_USBCAN1 (3) | USB CAN 单通道 |
| VCI_USBCAN2(II+) | VCI_USBCAN2 (4) | USB CAN 双通道 |
| VCI_USBCAN2A | VCI_USBCAN2A (4) | USB CAN 2A 型 |
| VCI_USBCAN_E_U | VCI_USBCAN_E_U (20) | USB CAN E 系列 |
| VCI_USBCAN_2E_U | VCI_USBCAN_2E_U (21) | USB CAN 2E 系列 |

> 注：其他设备型号（PCI、ISA、CANET等）已在 `#if 0` 分支中保留定义，需要时可启用。

## 附录E：日志导出格式

- 格式：Tab 分隔的纯文本（.txt）
- 文件名默认：`CETCAN-TT-DIR/CAN-LOG-yyyy-MM-dd hh-mm-ss.txt`
- 实际保存路径由用户在文件对话框中选择
- 包含表格全部 8 列：序号、时间、方向、帧ID、帧类型、帧格式、长度、数据
- 可直接用 Excel 打开（Tab 分隔自动识别为列）
