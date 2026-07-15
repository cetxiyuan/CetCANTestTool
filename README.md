# CetCANTestTool

CAN 总线测试工具，主要用于 CAN 数据采集和过滤分析，支持 UDS 自动应答分帧功能。

## 功能特性

- 支持 USBCAN-I+、USBCAN-II+、USBCAN2A、USBCAN_E_U、USBCAN_2E_U 等设备
- CAN 报文实时接收与显示
- 软件层 ID 过滤（黑名单/白名单）
- 触发自动回复功能（模拟 ECU 应答）
- 日志导出（Tab 分隔文本）
- UDS 自动分帧发送
- 插件化扩展（授权激活、在线更新、日志管理）
- 插件 DLL 完整性校验（SHA256）

## 文档

- [架构设计](docs/CetCANTestTool_架构设计.md)
- [API 参考](docs/CetCANTestTool_API参考.md)
- [构建与运行指南](docs/CetCANTestTool_构建与运行指南.md)
- [维护者指南](docs/CetCANTestTool_维护者指南.md)

## 版本

当前版本：V3.5.0

基于 Qt 5.15.2 (MinGW, 32-bit) 开发，运行于 Windows 平台。
