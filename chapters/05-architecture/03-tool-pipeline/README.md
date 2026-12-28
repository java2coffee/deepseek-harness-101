# DSH-503 · 工具系统：注册表、执行流水线、策略钩子与结果记录

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-503`｜所属模块：模块五 DSH 技术架构与源码分析｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 理解工具注册表如何按作用域组装 Schema，并把当前工具能力提供给模型。
- 掌握 `tools/pre-execute`、`tools/execute`、`tools/post-execute` 三段流水线及 waterfall 的委托语义。
- 理解工具错误、取消、审批、沙箱与工具结果记录之间的边界。
- 能通过官方工具目录和源码解释“一个工具为什么可用/不可用、为什么被拒绝”。

## 主要内容

1. 工具注册表：工具声明包含名称、描述、参数 JSON Schema 和输出 schema/render；注册作用于特定 Scope，所有者退出后撤销。
2. 模型看到什么：工具 Schema 参与系统组装；工具名称和描述是模型选择工具的依据，权限拒绝会作为真实工具结果返回。
3. 执行流水线：`tools/pre-execute`（可拒绝/转化）→ `tools/execute` → `tools/post-execute`（可检查/替换结果）；waterfall 监听器必须调用 `next()` 才能继续。
4. 执行语义：异步执行、取消信号、超时策略、异常/`isError`、结构化错误码、输出渲染；错误不影响整个会话日志被记录。
5. 审批与沙箱不是同一层：审批是单次人类或自动应答决策，沙箱限制文件/进程边界，工具层消费它们的最终决定；具体记录在会话审计事件中。
6. 可观察结果：`tool/call` 与 `tool/result` 是持久事件；pre/post 钩子是运行时扩展点，二者不能混成同一类证据。

## 前置条件

- 已完成 `DSH-502`，理解 Turn/Step 与工具调用时序。
- 能阅读 TypeScript 类型/接口；有一份隔离测试会话或官方源码可核对。

## 实战案例

选一次真实的 `read`（或安全的自定义工具）调用，结合其日志里的 `tool/call` 与 `tool/result`，在冻结源码中定位该工具的 `defineTool` 定义、注册位置和流水线消费方；再解释如果权限策略拒绝或工具抛出异常，模型最终会看到什么类型的结果。所有运行时阶段均以可观察日志或明确标注的源码阅读为证，不编造未采集的钩子事件。

## 技术依据

- `docs/tool-execution-pipeline.zh.md`：前置/执行/后置阶段、策略与结果处理。
- `docs/tool-catalog.zh.md`：各工具 Schema、注册条件与作用域。
- `docs/architecture.zh.md` 与 `docs/subsystems/core.zh.md`：工具注册表、事件域、Agent Loop 关系。
- `@deepseek-ai/dsh-tools`、`@deepseek-ai/dsh-user-approval`、`@deepseek-ai/dsh-sandbox-policy` README。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-tool-pipeline.png` | 展示三段 waterfall、审批/沙箱介入点、最终工具结果和持久事件的关系 | 依据官方流水线文档与冻结源码绘制并标注 | 待制作 |
| `imges/02-tool-call-evidence.png` | 展示真实工具定义片段与对应会话中的调用/结果节选，让“声明—执行—记录”可相互印证 | 冻结源码只读截图 + 隔离会话日志截图，脱敏 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- 不设置独立 `examples/`：以官方源码定位和真实会话日志为主线，不另建工具项目；可运行插件示例由 `DSH-302`、`DSH-405` 提供。
