# DSH-304 · MCP 扩展：接入外部工具、资源与项目记忆

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-304`｜所属模块：模块三 DSH 扩展与定制｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 理解 DSH 作为 MCP 客户端时负责什么：解析配置、启动或连接服务器、发现工具，并以 `mcp__<serverName>__<tool>` 暴露。
- 区分 stdio 与 Streamable HTTP 两种传输方式及其进程、凭据、上游运行责任。
- 能通过隔离配置接入一个官方测试过的第三方记忆服务器，并在新会话中验证写入与召回。
- 理解第三方 MCP 服务器是外部代码和外部数据源，需审阅来源、固定版本并限制凭据暴露。

## 主要内容

1. DSH 的 MCP 边界：不下载服务器、不初始化其数据库、不选择模型/embedding、不管理远程 HTTP 进程；这些由部署方负责。
2. stdio：DSH 随插件生命周期启动/停止子进程；启动前移除疑似凭据的环境变量和 `DSH_*`，剩余环境按规定继承。HTTP：上游服务须已运行，配置 `url` 与 headers。
3. 工具和资源：发现的 MCP 工具以命名空间前缀显示；如需访问 MCP 资源，可使用 `list_mcp_resources`、`list_mcp_resource_templates`、`read_mcp_resource` 等已组合工具。
4. 记忆案例：官方记录过 Memorix、MCP Reference Memory、Engram 的测试版本；本教程优先选用其中一个固定版本，不假设“任意版本都兼容”。
5. 验证方法：会话 A 写入唯一测试值 → 新建会话 B 搜索/召回 → 继续使用召回值；确认调用来自记忆服务器工具。
6. 安全与失败：服务器来源、工具描述、沙箱/审批、重连和令牌环境变量；不把密钥写进 YAML，不连接不可信远端。

## 前置条件

- 已完成 `DSH-301`，能管理隔离 Profile 的配置/扩展。
- 按所选记忆服务器官方要求安装固定版本并准备运行环境；只使用隔离测试目录和数据文件。
- 能读取 YAML 配置与 JSON 工具结果。

## 实战案例

使用官方指南列出的 MCP Reference Memory 固定版本，在隔离 DSH Home 中通过 stdio 接入测试服务器：会话 A 写入一个带随机后缀的“验证饮品”值，确认工具成功；不复制会话 A 的内容，另开会话 B 查询并实际使用该值。记录启动配置、工具名称、两次调用的真实结果以及关闭后的资源清理；不将测试数据混入用户日常记忆。

## 技术依据

- `docs/user/guide/mcp-memory.zh.md`：三种测试过的记忆服务器、stdio/Streamable HTTP、启停、A/B 验证与通用配置。
- `@deepseek-ai/dsh-mcp-client` README：客户端配置、生命周期、错误/重连边界。
- `docs/tool-catalog.zh.md`：`mcp__*` 工具及 `list_mcp_resources` 等资源工具。
- `@deepseek-ai/dsh-mcp-resources`、`@deepseek-ai/dsh-mcp-manager` README（若当前组合提供）。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-mcp-tools-discovered.png` | 展示隔离会话里实际出现的 `mcp__<serverName>__*` 工具或调用结果，确认 MCP 服务已连接 | 接入固定版本服务器后截图并标注 | 待制作 |
| `imges/02-memory-cross-session.png` | 展示会话 A 写入与会话 B 召回同一验证值的真实结果，证明持久化由上游提供而不是当前对话上下文 | 两次隔离会话的工具结果截图，去除无关隐私 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- `examples/`：当前仅含 `.gitkeep`，计划放入通用 MCP 客户端 overlay、固定版本验证说明与脱敏调用记录。
