# CetCANTestTool

CAN 总线测试工具，主要用于 CAN 数据采集和过滤分析，支持 UDS 自动应答分帧功能。

## 功能特性

- 支持 USBCAN-I+、USBCAN-II+、USBCAN2A、USBCAN_E_U、USBCAN_2E_U 等设备
- CAN 报文实时接收与显示
- 软件层 ID 过滤（黑名单/白名单）
- 触发自动回复功能（模拟 ECU 应答）
- 日志导出（Tab 分隔文本）
- UDS 自动分帧发送

## 文档

- [用户使用手册](docs/用户使用手册.md)
- [开发环境搭建指南](docs/开发环境搭建指南.md)
- [软件架构和功能模块说明](docs/软件架构和功能模块说明.md)

## 版本

当前版本：V3.3.1

基于 Qt 5.15.2 (MinGW, 32-bit) 开发，运行于 Windows 平台。