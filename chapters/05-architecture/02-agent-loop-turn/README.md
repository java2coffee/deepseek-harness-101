# DSH-502 · Agent Loop：一个轮次如何组装请求、调用工具并推进

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-502`｜所属模块：模块五 DSH 技术架构与源码分析｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 准确区分 Step（一次模型请求及其工具调用）与 Turn（从领取输入到债务清空）。
- 按官方时序说明 Turn 的开启、上下文组装、请求准备、流式响应、工具执行与继续/关闭。
- 区分持久会话事件与只存在于运行时的扩展点/流式事件，避免混淆日志与钩子。
- 能在冻结源码中定位 `agent-loop` 与相关子系统，并用实际跟踪证据验证理解。

## 主要内容

1. 术语与不变量：Turn 包含零个或多个 Step；Step 由模型请求和其后的工具调用组成；模型可见输入需可回放。
2. 流程：`turn/start` → 领取输入和一条排队消息 → 组装系统上下文与工具 Schema → `agent/pre-step` 接纳/改写/拒绝 → `step/start` → 请求准备与历史派生 → 流式响应 → 工具调用与结果 → 下一步或 `turn/end`。
3. 分流：系统/用户/助手消息、工具调用/结果、`turn/*`、`step/*` 是持久事件；`agent/assistant-stream` 等是实时事件。
4. 错误与持久性：重试保留其组装与 ToolStep；失败尝试可记录 `assistant/attempt`；`turn` 结束/取消与日志恢复的关系。
5. 代码定位方法：从 `core/agent-loop` 的工厂、驱动循环和持久事件写入出发，与 `docs/agent-lifecycle.zh.md`、`docs/tool-execution-pipeline.zh.md` 对照。

## 前置条件

- 已完成 `DSH-501`，理解插件树和核心包职责。
- 能阅读 TypeScript 事件类型与状态机；需要可用的隔离测试会话。

## 实战案例

在隔离环境完成一个“读取一个文件并报告一行内容”的简单任务，从其会话日志中截取 `turn/start`、`step/start`、`tool/call`、`tool/result`、消息提交与 `turn/end` 的时间顺序，并与官方时序图逐项对应。对于请求准备、流式事件等非持久环节，只引用冻结源码或实际可观察的仪表化材料，不伪造日志事件。输出一张“实际事件—源码位置—职责”对照表。

## 技术依据

- `docs/architecture.zh.md` 的 Turn Flow、Events、Session Logs。
- `docs/agent-lifecycle.zh.md`：Agent 创建、恢复、取消与收尾时序。
- `@deepseek-ai/dsh-agent-loop`、`@deepseek-ai/dsh-agent` README。
- `docs/subsystems/core.zh.md` 和 `docs/tool-execution-pipeline.zh.md`。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-turn-sequence.png` | 把 Turn/Step、模型流、工具调用与持久事件放在同一时序图中，区分循环与分支 | 依据官方时序图和冻结源码绘制，标注来源 | 待制作 |
| `imges/02-real-session-trace.png` | 展示真实会话日志中一次简单任务的持久事件顺序，说明哪些结论能从日志直接验证 | 隔离会话运行后截取日志节选并脱敏 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- 不设置独立 `examples/`：正文基于冻结源码与只读会话日志进行追踪，不维护独立运行项目。
