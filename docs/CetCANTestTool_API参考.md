# CetCANTestTool API 参考

> 版本: V3.6.0 | Qt 5.15.2 (MinGW, 32-bit) | ControlCAN API

## 1. 全局宏定义

### 1.1 版本宏 (`version.h`)

```cpp
#define APP_NAME            "CetCANTestTool"
#define VER_MAJOR           3
#define VER_MINOR           6
#define VER_MICRO           0
#define IS_RELEASE_VERSION  (0)     // 0=补丁版, 1=正式版
#define PATCH_PACKET        "XXXX"  // 补丁包号（仅补丁版，每次发布更新）
#define RELEASE_DATE        "(CXYQK5152.CCTT360.XXXX)"  // 日期编码
#define COMPANY_NAME        "CetXiyuan"

// APP_VERSION 条件定义:
#if (IS_RELEASE_VERSION > 0)
#define APP_VERSION  VERSION_STRING(VER_MAJOR, VER_MINOR, VER_MICRO)  // 正式版: "3.6.0"
#else
#define APP_VERSION  VERSION_STRING(VER_MAJOR, VER_MINOR, VER_MICRO) "." PATCH_PACKET  // 补丁版: "3.6.0.XXXX"
#endif

// 窗口标题版本（mainwindow.cpp）:
// 正式版: "CAN测试工具 V3.6.0 (CXYQK5152.CCTT360.G832)"
// 补丁版: "CAN测试工具 V3.6.0.8281 (CXYQK5152.CCTT360.G832) Patch-8281"

// 产品名（用于插件注册）:
#define PRODUCT_NAME  APP_NAME DIRECT_STRING(VER_MAJOR, VER_MINOR, 0)  // "CetCANTestTool360"

// 版本比较
#define VERSION_CHECK(major, minor, micro)  ((major<<16)|(minor<<8)|(micro<<0))
#define VERSION_STRING(major, minor, micro) __STR(major) "." __STR(minor) "." __STR(micro)
#define DIRECT_STRING(major, minor, micro) __STR(major) __STR(minor) __STR(micro)
```

## 2. ControlCAN API（外部库）

> 头文件: `includes/ControlCAN.h` | 动态库: `ControlCAN.dll`

### 2.1 设备类型枚举

```cpp
#define VCI_USBCAN1     3   // USBCAN-I / USBCAN-I+
#define VCI_USBCAN2     4   // USBCAN-II / USBCAN-II+
#define VCI_USBCAN2A    4   // USBCAN-2A
#define VCI_USBCAN_E_U  20  // USBCAN-E-U
#define VCI_USBCAN_2E_U 21  // USBCAN-2E-U
// ... 更多设备类型共 30 种
```

### 2.2 错误码

```cpp
#define ERR_CAN_OVERFLOW    0x0001  // CAN控制器内部FIFO溢出
#define ERR_CAN_ERRALARM    0x0002  // CAN控制器错误报警
#define ERR_CAN_PASSIVE     0x0004  // CAN控制器消极错误
#define ERR_CAN_LOSE        0x0008  // CAN控制器仲裁丢失
#define ERR_CAN_BUSERR      0x0010  // CAN控制器总线错误
#define ERR_CAN_BUSOFF      0x0020  // 总线关闭错误
#define ERR_DEVICEOPENED    0x0100  // 设备已经打开
#define ERR_DEVICEOPEN      0x0200  // 打开设备错误
#define ERR_DEVICENOTOPEN   0x0400  // 设备没有打开
#define ERR_BUFFEROVERFLOW  0x0800  // 缓冲区溢出
#define ERR_DEVICENOTEXIST  0x1000  // 此设备不存在
#define ERR_LOADKERNELDLL   0x2000  // 装载动态库失败
#define ERR_CMDFAILED       0x4000  // 执行命令失败
#define ERR_BUFFERCREATE    0x8000  // 内存不足
```

### 2.3 函数返回值

```cpp
#define STATUS_OK   1   // 操作成功
#define STATUS_ERR  0   // 操作失败
```

### 2.4 核心数据结构

#### VCI_CAN_OBJ（CAN 信息帧）

```cpp
typedef struct _VCI_CAN_OBJ {
    UINT  ID;           // CAN 帧 ID
    UINT  TimeStamp;    // 时间戳（0.1ms 单位）
    BYTE  TimeFlag;     // 时间标识
    BYTE  SendType;     // 发送类型（0=正常 1=单次 2=自发自收 3=单次自发自收）
    BYTE  RemoteFlag;   // 远程帧标识（0=数据帧 1=远程帧）
    BYTE  ExternFlag;   // 扩展帧标识（0=标准帧 1=扩展帧）
    BYTE  DataLen;      // 数据长度 (0-8)
    BYTE  Data[8];      // 数据字节
    BYTE  Reserved[3];  // 保留
} VCI_CAN_OBJ;
```

#### VCI_INIT_CONFIG（CAN 初始化配置）

```cpp
typedef struct _VCI_INIT_CONFIG {
    DWORD AccCode;      // 验收码
    DWORD AccMask;      // 屏蔽码
    DWORD Reserved;     // 保留
    UCHAR Filter;       // 过滤方式 (0=单滤波 1=双滤波)
    UCHAR Timing0;      // 波特率定时器 0
    UCHAR Timing1;      // 波特率定时器 1
    UCHAR Mode;         // 工作模式 (0=正常 1=只听)
} VCI_INIT_CONFIG;
```

#### VCI_BOARD_INFO（设备信息）

```cpp
typedef struct _VCI_BOARD_INFO {
    USHORT hw_Version;          // 硬件版本
    USHORT fw_Version;          // 固件版本
    USHORT dr_Version;          // 驱动版本
    USHORT in_Version;          // 接口版本
    USHORT irq_Num;             // IRQ 号
    BYTE   can_Num;             // CAN 通道数
    CHAR   str_Serial_Num[20];  // 序列号
    CHAR   str_hw_Type[40];     // 硬件类型
    USHORT Reserved[4];         // 保留
} VCI_BOARD_INFO;
```

#### VCI_ERR_INFO（错误信息）

```cpp
typedef struct _VCI_ERR_INFO {
    UINT  ErrCode;              // 错误码
    BYTE  Passive_ErrData[3];   // 被动错误数据
    BYTE  ArLost_ErrData;       // 仲裁丢失数据
} VCI_ERR_INFO;
```

#### VCI_CAN_STATUS（CAN 状态）

```cpp
typedef struct _VCI_CAN_STATUS {
    UCHAR ErrInterrupt;   // 错误中断
    UCHAR regMode;        // 模式寄存器
    UCHAR regStatus;      // 状态寄存器
    UCHAR regALCapture;   // 仲裁丢失捕获
    UCHAR regECCapture;   // 错误捕获
    UCHAR regEWLimit;     // 错误警告限制
    UCHAR regRECounter;   // 接收错误计数器
    UCHAR regTECounter;   // 发送错误计数器
    DWORD Reserved;       // 保留
} VCI_CAN_STATUS;
```

#### VCI_FILTER_RECORD（过滤记录）

```cpp
typedef struct _VCI_FILTER_RECORD {
    DWORD ExtFrame;   // 是否为扩展帧
    DWORD Start;      // 起始 ID
    DWORD End;        // 结束 ID
} VCI_FILTER_RECORD;
```

#### VCI_AUTO_SEND_OBJ（自动发送配置）

```cpp
typedef struct _VCI_AUTO_SEND_OBJ {
    BYTE        Enable;    // 使能
    BYTE        Index;     // 报文编号 (最大 32)
    DWORD       Interval;  // 发送间隔(ms)
    VCI_CAN_OBJ obj;       // 报文内容
} VCI_AUTO_SEND_OBJ;
```

### 2.5 API 函数一览

```cpp
// 设备管理
DWORD VCI_OpenDevice(DWORD DeviceType, DWORD DeviceInd, DWORD Reserved);
DWORD VCI_CloseDevice(DWORD DeviceType, DWORD DeviceInd);

// CAN 初始化与控制
DWORD VCI_InitCAN(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd, PVCI_INIT_CONFIG pInitConfig);
DWORD VCI_StartCAN(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd);
DWORD VCI_ResetCAN(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd);

// 数据收发
ULONG VCI_Transmit(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd, PVCI_CAN_OBJ pSend, ULONG Len);
ULONG VCI_Receive(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd, PVCI_CAN_OBJ pReceive, ULONG Len, INT WaitTime);

// 状态查询
DWORD VCI_ReadBoardInfo(DWORD DeviceType, DWORD DeviceInd, PVCI_BOARD_INFO pInfo);
DWORD VCI_ReadErrInfo(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd, PVCI_ERR_INFO pErrInfo);
DWORD VCI_ReadCANStatus(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd, PVCI_CAN_STATUS pCANStatus);

// 辅助
ULONG VCI_GetReceiveNum(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd);
DWORD VCI_ClearBuffer(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd);
DWORD VCI_GetReference(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd, DWORD RefType, PVOID pData);
DWORD VCI_SetReference(DWORD DeviceType, DWORD DeviceInd, DWORD CANInd, DWORD RefType, PVOID pData);
```

## 3. 核心类 API

### 3.1 MainWindow

**文件**: `mainwindow/mainwindow.h` | **继承**: `QMainWindow`

**用途**: 应用程序主窗口，所有 CAN 操作和 UI 功能的入口。

#### 公共方法

```cpp
explicit MainWindow(QWidget *parent = 0);
~MainWindow();
void insertInfoViewCanInfo(bool isSend, const VCI_CAN_OBJ *info);
void setInfoViewHeader();
void keyPressEvent(QKeyEvent *event);
void closeEvent(QCloseEvent *event);
```

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `MainWindow` | `parent`: 父窗口 | - | 构造函数，创建所有子组件，通过 CetToolPluginContext 初始化插件和信号连接 |
| `insertInfoViewCanInfo` | `isSend`: true=发送 false=接收; `info`: CAN 帧指针 | `void` | 向报文列表插入一行数据，自动更新收发计数 |
| `setInfoViewHeader` | - | `void` | 设置 QTableView 8 列表头（序号/时间/方向/帧ID/帧类型/帧格式/长度/数据） |
| `keyPressEvent` | `event`: 键盘事件 | `void` | 重写键盘事件，支持多行 Ctrl+C 复制（带制表符） |
| `closeEvent` | `event`: 关闭事件 | `void` | 重写关闭事件，弹出退出确认对话框 |

#### 公共槽

```cpp
void slotStyleActions(QAction *action);
void slotConnectButton();
void slotStartCANButton();
void slotResetCANButton();
void slotClearInfoButton();
void slotSendDataButton();
void slotFilterDialog();
void slotTriggerDialog();
void slotClearCountButton();
void slotSaveLogButton();
void slotRecvDataHandle(const VCI_CAN_OBJ *info, int recvlen);
void slotShowSendFrame(const VCI_CAN_OBJ &info);
void slotBaudrateIndex(int index);
void slotThreadMessage(const QString &message);
void slotSendTextChanged(const QString &text);
```

| 槽函数 | 触发时机 | 逻辑 |
|--------|----------|------|
| `slotConnectButton` | 点击"连接/断开"按钮 | 连接: `VCI_OpenDevice` → `VCI_InitCAN` → `VCI_StartCAN` → 启动线程; 断开: `VCI_CloseDevice` → 停止线程 |
| `slotStartCANButton` | 点击"启动CAN/停止CAN"按钮 | 启动: `VCI_StartCAN` → 启动收发线程; 停止: `recvThread->setThrowRecvSignal(false)`（仅暂停接收显示，发送功能仍可用） |
| `slotResetCANButton` | 点击"复位"按钮 | `VCI_ResetCAN` → `VCI_StartCAN` |
| `slotSendDataButton` | 点击"发送"按钮 | 解析 UI 参数 → 构造 `SEND_DATA_T` → `sendThread->addSendData()` |
| `slotRecvDataHandle` | `RecvThread::signalRecvData` 信号 | 遍历接收帧 → 跳过 `DataLen==0` 的帧（远程帧不显示）→ 过滤判断 → 触发判断 → UI 显示 |
| `slotShowSendFrame` | `SendThread::signalSendData` 信号 | 如果"隐藏发送帧"未勾选，将发送帧插入报文列表 |
| `slotFilterDialog` | 点击"过滤"按钮 | 以模态方式打开 `FilterDialog`，读取过滤参数 |
| `slotTriggerDialog` | 点击"触发"按钮 | 以模态方式打开 `TriggerDialog`，读取触发参数 |
| `slotSaveLogButton` | 点击"保存日志"按钮 | 弹出文件保存对话框 → 遍历 `m_model` 导出为 TXT |
| `slotBaudrateIndex` | `baudrateComboBox` 的 `activated(int)` 信号 | 根据索引更新 `timer0LineEdit` / `timer1LineEdit` 显示 |
| `slotSendTextChanged` | `sendDataLineEdit` 文本变化 | 自动计算十六进制数据字节数，更新 DLC 显示 |
| `slotClearCountButton` | 点击"清空计数" | 重置 `m_recvFrameCount` / `m_sendFrameCount` |
| `slotClearInfoButton` | 点击"清空报文" | 清空计数 + 清空 `m_model` |

#### 信号

```cpp
void signalActivate();
```

| 信号 | 触发时机 |
|------|----------|
| `signalActivate` | 触发激活流程时发射（由 CetToolPluginContext 内部管理） |

#### 重要私有成员

| 成员 | 类型 | 说明 |
|------|------|------|
| `m_toolPluginCtx` | `CetToolPluginContext*` | 插件上下文管理器（SHA256 完整性校验 + 统一加载） |
| `recvThread` | `RecvThread*` | 接收线程 |
| `sendThread` | `SendThread*` | 发送线程 |
| `filterDlg` | `FilterDialog*` | 过滤对话框 |
| `triggerDlg` | `TriggerDialog*` | 触发对话框 |
| `m_model` | `QStandardItemModel*` | 报文列表数据模型 (8 列) |
| `m_devtype` | `DWORD` | 设备类型 |
| `m_device` | `DWORD` | 设备索引号 |
| `m_chanel` | `DWORD` | CAN 通道号 |
| `m_recvFrameCount` | `uint` | 接收帧计数 |
| `m_sendFrameCount` | `uint` | 发送帧计数 |
| `m_filtermode` | `int` | 过滤模式 (0/1/2) |
| `m_triggermode` | `int` | 触发模式 |

### 3.2 CetToolPluginContext

**文件**: `mainwindow/cettoolplugincontext.h` | **继承**: `QWidget` | **实现**: `CetProductWizard.dll`（`PRODUCTWIZARD_EXPORT`）

**用途**: 插件上下文管理器，统一负责所有插件的 SHA256 完整性校验、加载和接口访问。头文件在项目中声明，实现体编译在外部的 `CetProductWizard.dll` 中。

#### 公共方法

```cpp
explicit CetToolPluginContext(const QString &selfHash, QWidget *parent = nullptr);
~CetToolPluginContext();
void initFeatures(QMenu *logManagerMenu, QMenu *licenseMenu,
                  const QString &productName, const QString &versionTitle,
                  const QString &appName, const QString &appVersion,
                  std::function<void(bool activated)> onActivated = nullptr);
QObject *loadPlugin(const QString &dllName, QString *errInfo = nullptr);
CetLogManagerInterface *logManager() const;
CetLicenseInterface  *license()   const;
CetUpdateInterface   *updater()   const;
CetProgressInterface *progress()  const;
```

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `CetToolPluginContext` | `selfHash`: CetProductWizard.dll 的 SHA256 哈希; `parent`: 父窗口 | - | 构造函数，校验自身 DLL 完整性 |
| `initFeatures` | `logManagerMenu`, `licenseMenu`: 菜单指针; `productName`, `versionTitle`, `appName`, `appVersion`: 产品信息; `onActivated`: 激活状态回调 | `void` | 初始化所有功能插件（替代旧版 initFeaturesPlugin） |
| `loadPlugin` | `dllName`: DLL 文件名; `errInfo`: 错误信息输出 | `QObject*` | 带 SHA256 完整性校验的插件加载，校验失败返回 nullptr |
| `logManager` | - | `CetLogManagerInterface*` | 获取日志管理接口 |
| `license` | - | `CetLicenseInterface*` | 获取授权接口 |
| `updater` | - | `CetUpdateInterface*` | 获取更新接口 |
| `progress` | - | `CetProgressInterface*` | 获取进度接口 |

#### 完整性校验机制

- DLL SHA256 哈希预编译在 `cettooldlls_hashes.h`（由调用方编译进 exe）
- `loadPlugin()` 加载前计算文件 SHA256，与预存值比对
- 校验失败拒绝加载，防止 DLL 被恶意替换
- 加载失败时通过 `QPluginLoader::errorString()` 输出详细错误（区分"插件缺失"与"依赖库缺失"），并通过 `errInfo` 参数返回给调用方

### 3.3 RecvThread

**文件**: `thread/recvthread.h` | **继承**: `QThread`

**用途**: 后台接收线程，持续从 CAN 设备读取报文。

#### 公共方法

```cpp
RecvThread();
~RecvThread();
void setDevParam(DWORD devtype, DWORD device, DWORD chanel);
void setThrowRecvSignal(bool throwrecvsignal);
void setFilterParam(int mode, const UINT *fromLowHex, const UINT *toHighHex, int len);
```

| 方法 | 参数 | 说明 |
|------|------|------|
| `setDevParam` | `devtype`: 设备类型; `device`: 设备索引; `chanel`: CAN 通道 | 设置 CAN 设备参数 |
| `setThrowRecvSignal` | `throwrecvsignal`: 是否发射接收信号 | 控制信号发射开关（用于暂停接收） |
| `setFilterParam` | `mode`: 过滤模式; `fromLowHex`: 起始ID数组; `toHighHex`: 结束ID数组; `len`: 数组长度 | 设置过滤参数（预留接口） |

#### 信号

```cpp
void signalRecvData(const VCI_CAN_OBJ *info, int recvlen);
```

| 信号 | 参数 | 触发时机 |
|------|------|----------|
| `signalRecvData` | `info`: 接收帧数组; `recvlen`: 帧数量 | 每轮 `VCI_Receive()` 成功获取数据后发射 |

#### 运行逻辑

```cpp
void run() {
    // 循环: usleep(20μs) → VCI_GetReceiveNum()
    //       → 若 recvNum > 0: VCI_Receive()
    //       → 若成功: emit signalRecvData(frameinfo, rcvLength)
}
```

**关键常量**:
- `THREAD_SLEEP_US = 20` —— 接收轮询间隔（μs）
- `RECV_MAX_NUM = 500` —— 单次最大接收帧数

### 3.4 SendThread

**文件**: `thread/sendthread.h` | **继承**: `QThread`

**用途**: 后台发送线程，维护发送队列并逐帧发送。

#### 公共方法

```cpp
SendThread();
~SendThread();
void setDevParam(DWORD devtype, DWORD device, DWORD chanel);
void setThrowSendSignal(bool throwsendsignal);
void addSendData(const SEND_DATA_T *send);
```

| 方法 | 参数 | 说明 |
|------|------|------|
| `setDevParam` | 同上 | 设置 CAN 设备参数 |
| `setThrowSendSignal` | `throwsendsignal`: 是否发射发送信号 | 控制信号发射开关 |
| `addSendData` | `send`: 待发送数据指针 | 将发送数据加入队列（线程安全，`QMutex` 保护） |

#### 信号

```cpp
void signalSendData(const VCI_CAN_OBJ &info);
void signalMessage(const QString &message);
```

| 信号 | 参数 | 触发时机 |
|------|------|----------|
| `signalSendData` | `info`: 待发送帧的引用 | `VCI_Transmit()` 调用前发射（UI 回显） |
| `signalMessage` | `message`: 错误描述 | `VCI_Transmit()` 返回非 1 时发射 |

#### 数据结构 SEND_DATA_T

```cpp
struct SEND_DATA_T {
    VCI_CAN_OBJ can;      // CAN 帧内容
    ULONG sendnum;        // 发送帧数（>0 才入队）
    int intervalms;       // 帧间间隔（毫秒）
};
```

### 3.5 FilterDialog

**文件**: `filter/filterdialog.h` | **继承**: `QDialog`

**用途**: CAN ID 过滤规则配置对话框。

#### 公共方法

```cpp
explicit FilterDialog(QWidget *parent = 0);
~FilterDialog();
int getFilterMode();
int getFilterParam(uint32_t *fromLowHex, uint32_t *toHighHex);
```

| 方法 | 返回值 | 说明 |
|------|--------|------|
| `getFilterMode` | `int` | 0=不过滤, 1=不接受指定IDs, 2=仅接收指定IDs |
| `getFilterParam` | `int` (条目数) | 填充 `fromLowHex[]` / `toHighHex[]` 数组，返回有效条目数量 |

#### 公共槽

| 槽 | 说明 |
|----|------|
| `slotModeComboBox(int index)` | 切换过滤模式 (0→禁用控件; 1/2→启用) |
| `slotAdditionButton()` | 添加一行过滤规则 (最多 100 行) |
| `slotClearButton()` | 清空所有过滤规则 |
| `slotExportButton()` | 导出为 `.filter` 文件 (CSV 格式) |
| `slotImportButton()` | 从 `.filter` 文件导入 |
| `slotOkButton()` | 确认并保存当前规则 |
| `slotCancelButton()` | 取消并回滚至上次确认状态 |
| `slotDelTableWidget(int row, int column)` | 点击 `[Del]` 列删除对应行 |

### 3.6 TriggerDialog

**文件**: `trigger/triggerdialog.h` | **继承**: `QDialog`

**用途**: 条件触发发送规则配置对话框，规则持久化到 `./USER_FILE/triggerset.csv`（`TRIGGERSET_PATH` 宏定义）。


#### 公共方法

```cpp
explicit TriggerDialog(QWidget *parent = 0);
~TriggerDialog();
int getTriggerMode();
void getTriggerParam(QMap<QString, QList<SEND_DATA_T>> &trigmap);
void exportToFileCSV(const QString &filepath, const QTableWidget *tableWidget);
void importFromFileCSV(const QString &filepath, QTableWidget *tableWidget);
```

| 方法 | 返回值 | 说明 |
|------|--------|------|
| `getTriggerMode` | `int` | 0=关闭触发, >0=启用触发 |
| `getTriggerParam` | `void` | 填充 `trigmap` (key → SEND_DATA_T 列表) |
| `exportToFileCSV` | `void` | 导出表格数据为 CSV |
| `importFromFileCSV` | `void` | 从 CSV 导入表格数据 |

#### 公共槽

| 槽 | 说明 |
|----|------|
| `slotCurrentMode(int index)` | 切换触发模式 |
| `slotBoxButton(QAbstractButton*)` | 处理 OK/Cancel 按钮 |
| `slotExportButton()` | 导出触发规则为 CSV |
| `slotImportButton()` | 从 CSV 导入触发规则 |
| `slotAdditionButton()` | 添加一条触发规则（最多 100 行） |
| `slotUpdateButton()` | 更新当前选中行的规则 |
| `slotDeleteButton()` | 删除当前选中行的规则 |
| `slotCondDataTextChanged(const QString &text)` | 条件数据变化时自动计算 DLC |
| `slotTrigDataTextChanged(const QString &text)` | 触发数据变化时自动计算 DLC |
| `slotCellDoubleClicked(int row)` | 双击行回填编辑控件 |

### 3.7 插件接口

#### CetLicenseInterface

**文件**: `mainwindow/cetlicenseinterface.h` | **Q_DECLARE_INTERFACE**: `"org.qter.plugin.CetLicenseInterface"`

```cpp
class CetLicenseInterface {
public:
    enum ActivateResult {
        ACTIVATE_CANCEL = 0,  // 激活取消
        ACTIVATE_OK,          // 激活成功
        ACTIVATE_ER           // 激活失败
    };

    virtual void initialize(const QString &productId) = 0;
    virtual int activate() = 0;
    virtual int activateWindow() = 0;
    virtual QString resultString() = 0;
    virtual QString solidKey() = 0;
};
```

#### CetUpdateInterface

**文件**: `mainwindow/cetupdateinterface.h` | **Q_DECLARE_INTERFACE**: `"org.qter.plugin.CetUpdateInterface"`

```cpp
typedef void (*callback_t)(void);

class CetUpdateInterface {
public:
    virtual void checkUpdate(const QString &appName, const QString &appVersion,
        callback_t callback = nullptr) = 0;
    virtual bool inUpdating(QString &newVersion) = 0;
};
```

#### CetLogManagerInterface

**文件**: `mainwindow/cetlogmanagerinterface.h` | **Q_DECLARE_INTERFACE**: `"org.qter.plugin.CetLogManagerInterface"`

```cpp
class CetLogManagerInterface {
public:
    virtual void show() = 0;
};
```

#### CetProgressInterface

**文件**: `mainwindow/cetprogressinterface.h` | **Q_DECLARE_INTERFACE**: `"org.qter.plugin.CetProgressInterface"`

```cpp
class CetProgressInterface {
public:
    virtual ~CetProgressInterface() { }
};
```

## 4. 信号/槽连接关系图

```
RecvThread::signalRecvData(VCI_CAN_OBJ*, int)
    → MainWindow::slotRecvDataHandle(VCI_CAN_OBJ*, int)

SendThread::signalSendData(VCI_CAN_OBJ&)
    → MainWindow::slotShowSendFrame(VCI_CAN_OBJ&)

SendThread::signalMessage(QString)
    → MainWindow::slotThreadMessage(QString)

QActionGroup::triggered(QAction*)
    → MainWindow::slotStyleActions(QAction*)

ui->connectButton::clicked()
    → MainWindow::slotConnectButton()

ui->startCANButton::clicked()
    → MainWindow::slotStartCANButton()

ui->resetCANButton::clicked()
    → MainWindow::slotResetCANButton()

ui->sendDataButton::clicked()
    → MainWindow::slotSendDataButton()

ui->baudrateComboBox::activated(int)
    → MainWindow::slotBaudrateIndex(int)

ui->sendDataLineEdit::textChanged(QString)
    → MainWindow::slotSendTextChanged(QString)

ui->filterButton::clicked()
    → MainWindow::slotFilterDialog()

ui->triggerButton::clicked()
    → MainWindow::slotTriggerDialog()

ui->saveLogButton::clicked()
    → MainWindow::slotSaveLogButton()

ui->clearMsgButton::clicked()
    → MainWindow::slotClearInfoButton()

clearCountButton::clicked()
    → MainWindow::slotClearCountButton()
```

## 5. 波特率配置表

| 索引 | 波特率 | Timing0 | Timing1 |
|------|--------|---------|---------|
| 0 | 1000 Kbps | 0x00 | 0x14 |
| 1 | 800 Kbps | 0x00 | 0x16 |
| 2 | 500 Kbps | 0x00 | 0x1C |
| 3 | 250 Kbps | 0x01 | 0x1C |
| 4 | 125 Kbps | 0x03 | 0x1C |
| 5 | 100 Kbps | 0x04 | 0x1C |
| 6 | 50 Kbps | 0x09 | 0x1C |
| 7 | 20 Kbps | 0x18 | 0x1C |
| 8 | 10 Kbps | 0x31 | 0x1C |
| 9 | 5 Kbps | 0xBF | 0xFF |

---

## 附录A：功能使用参考

> 以下内容来自用户使用手册，描述各 API 组件的实际使用方法。

### A.1 设备连接与参数配置

**设备参数**：

| 参数 | 说明 | 取值 |
|------|------|------|
| 设备类型 | 选择适配器型号 | `VCI_USBCAN1(I+)` / `VCI_USBCAN2(II+)` / ... |
| 设备索引 | 同类型多设备区分 | 通常为 `0` |
| CAN 通道 | 双通道设备选通道 | `0` 或 `1` |

**CAN 初始化参数**：

| 参数 | 说明 | 典型值 |
|------|------|--------|
| 验收码(AccCode) | 硬件过滤接收码 | `00000000`（全接收） |
| 屏蔽码(AccMask) | 硬件过滤屏蔽码 | `FFFFFFFF`（全接收） |
| 滤波方式 | 单滤波/双滤波 | 单滤波 |
| 模式 | 正常/只听 | 正常 |
| 波特率 | 必须与总线一致 | 500 Kbps |

**连接流程**：选择参数 → 点击"连接" → `VCI_OpenDevice` → `VCI_InitCAN` → `VCI_StartCAN` → 收发线程启动

### A.2 发送 CAN 报文

对应 API: `MainWindow::slotSendDataButton()` → `SendThread::addSendData(SEND_DATA_T*)`

| 参数 | 说明 | 示例 |
|------|------|------|
| 帧ID | 十六进制 CAN ID | `18DA00F1` |
| 帧类型 | 标准帧(11bit) / 扩展帧(29bit) | 扩展帧 |
| 帧格式 | 数据帧 / 远程帧 | 数据帧 |
| 发送类型 | 0=正常 / 1=单次 / 2=自发自收 / 3=单次自发自收 | 正常 |
| 数据 | 十六进制字节，空格可选 | `02 10 03 AA BB CC` |
| DLC | 自动计算（只读） | -- |
| 发送帧数 | 发送总帧数 | `1` |
| 时间间隔(ms) | 帧间等待时间，0=连续 | `10` |

> **限制**：选择标准帧时帧ID不能超过 `0x7FF`。

### A.3 接收 CAN 报文

报文列表显示格式（`QStandardItemModel` 8列）：

| 列名 | 宽度(px) | 说明 |
|------|----------|------|
| 序号 | 70 | 收发帧总计数，超过 10,000,000 自动清空 |
| 时间 | 160 | 系统时间或硬件时间戳（可切换） |
| 方向 | 40 | 发送 / 接收 |
| 帧ID | 80 | 十六进制，支持大/小写切换 |
| 帧类型 | 50 | 标准帧 / 扩展帧 |
| 帧格式 | 50 | 数据帧 / 远程帧 |
| 长度 | 40 | DLC (0-8) |
| 数据(十六进制) | 160 | 空格分隔字节 |

**快捷键**：`Ctrl+C` 复制选中行（多行以 `\n` 分隔，同行列间以 `\t` 分隔），可直接粘贴到 Excel。

### A.4 过滤配置（FilterDialog 使用）

| 模式值 | 行为 |
|--------|------|
| 0 | 不过滤（接收全部） |
| 1 | 黑名单：丢弃指定 ID 范围帧 |
| 2 | 白名单：只接收指定 ID 范围帧 |

**操作流程**：
1. 输入 ID 范围（低/高，8位十六进制）
2. 点击"添加"加入列表（最多100条）
3. 点击列表中 `[Del]` 删除规则
4. 点击"确定"生效，"取消"回滚
5. 支持 `.filter` 文件导入/导出

### A.5 触发配置（TriggerDialog 使用）

触发功能在接收到特定 CAN 帧时自动发送预设帧序列。规则持久化到 `./USER_FILE/triggerset.csv`。

**触发条件匹配优先级**（`isTrigger()` 函数）：

| 键类型 | 格式 | 说明 |
|--------|------|------|
| allkey | `frameid:framelen:frametype:frameformat:framecontent` | 完整精确匹配 |
| idkey | `frameid:00:frametype:frameformat` | 仅ID匹配 |
| contentkey | `framelen:frametype:frameformat:framecontent` | 数据内容匹配 |
| typeformatkey | `00:frametype:frameformat` | 帧类型/格式匹配 |

> 所有键值比较均忽略大小写（`Qt::CaseInsensitive`）

**条件字段（接收帧匹配）**：

| 字段 | 说明 |
|------|------|
| 条件-帧ID | 要匹配的 CAN ID（留空不匹配） |
| DLC | 自动计算（只读） |
| 帧类型 | 0=标准帧, 1=扩展帧 |
| 帧格式 | 0=数据帧, 1=远程帧 |
| 数据(HEX) | 要匹配的数据（留空不匹配） |

**触发字段（自动发送）**：

| 字段 | 说明 |
|------|------|
| 触发-帧ID | 回复帧 CAN ID |
| 数据(HEX) | 回复帧数据（≤8字节直接发；>8字节按 ISO 15765-2 分帧） |
| 发送格式 | 0=正常, 1=单次, 2=自发自收, 3=单次自发自收 |
| 发送次数 | 触发后发送帧数 |
| 时间间隔(MS) | 每帧间隔毫秒数 |

### A.6 日志保存（slotSaveLogButton 使用）

- 点击"保存日志"弹出文件保存对话框
- 默认文件名：`CETCAN-TT-DIR/CAN-LOG-yyyy-MM-dd hh-mm-ss.txt`
- 格式：Tab 分隔文本，包含 8 列表头 + 全部数据行
- 可直接用 Excel 打开
