# DSH-504 · 会话日志与持久化：模型可见即已记录

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-504`｜所属模块：模块五 DSH 技术架构与源码分析｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 理解 DSH 会话日志是模型上下文的来源：模型看到的内容必须能由持久事件重放。
- 能区分持久 SessionEvent、实时流事件和供 UI 使用的投影，避免把三者混为一层。
- 理解恢复、Fork、压缩和持久化 provider 如何依赖同一份日志。
- 能从实际日志中核对持久性和恢复，而不只是观察当前页面显示。

## 主要内容

1. 事件模型：`turn/*`、`step/*`、系统/用户/助手消息、工具调用/结果、Goal 等持久事实；实时事件只是进程内观察。
2. “模型可见即已记录”：系统提示组装、用户输入、工具结构变化和压缩等模型输入都要能从日志重建；纯 UI 投影不能成为模型上下文唯一来源。
3. 日志、投影与恢复：`deriveMessages()` 从日志投影历史；Go/Fork/项目恢复从同一日志派生；`session/created` 等生命周期和持久化组合。
4. 存储格式与代际：持久化后端、JSONL framing/压缩/版本迁移；当前主版本如何决定文件格式以冻结版本源码为准，不在正文中猜测未来格式。
5. 压缩：压缩保留完整日志、改变后续模型可见历史；区分“日志归档”和“上下文缩短”。

## 前置条件

- 已完成 `DSH-502`，理解 Turn/Step 和持久事件。
- 有可用的隔离测试会话；只读分析官方源码和日志，不修改真实会话存储。

## 实战案例

在隔离测试 Home 中完成一个小任务，记录其会话 ID，定位应用实际写入的日志文件，按官方格式说明只读列出关键事件，随后重启/重新打开同一会话验证历史一致。若当前默认后端产生压缩格式，则按官方工具链解码或改用明确启用未压缩 JSONL 的隔离 Profile 取证；不从不可读的二进制片段推测内容。

## 技术依据

- `docs/architecture.zh.md` 的 Events、Turn Flow、Session Logs 与 Projection seam。
- `docs/agent-lifecycle.zh.md`：创建、导入、Fork、恢复和收尾。
- `docs/persistence-catalog.zh.md` 与 `docs/subsystems/session.zh.md`。
- `@deepseek-ai/dsh-session`、`@deepseek-ai/dsh-session-store`、`@deepseek-ai/dsh-session-persistence`、`@deepseek-ai/dsh-session-persistence-jsonl`、`@deepseek-ai/dsh-session-persistence-sqlite` README。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-session-log-to-context.png` | 展示持久事件、投影、模型请求和 UI 视图之间的关系，区分事实来源与派生视图 | 根据架构/会话文档绘制，标注源码出处 | 待制作 |
| `imges/02-restored-session-evidence.png` | 展示真实日志文件节选与重启后恢复的同一会话，说明可恢复性而非仅前端缓存 | 隔离测试环境实际运行后截图，脱敏 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- 不设置独立 `examples/`：以真实会话日志与官方源码为主；可运行会话示例由入门和项目模块提供。
