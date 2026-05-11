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
