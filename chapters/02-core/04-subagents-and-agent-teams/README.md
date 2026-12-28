# DSH-204 · 委派与协作：Subagent、Agent Teams 与共享任务板

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-204`｜所属模块：模块二 DSH 核心功能｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 知道普通 Subagent 与 Agent Teams 的关系：Team 在 Subagent 树上增加共享任务板，而不是另一个独立运行时。
- 会根据任务选择全新上下文委派或继承已完成步骤的 Fork；能读取成员树、发送消息并等待结果。
- 理解 Team 的共享任务认领、依赖、所有权和写入冲突提示，避免把并行协作当成互不干扰的并行编辑。
- 了解成员共享检出目录、默认中断工具关闭等边界，并为协作任务设置验收点。

## 主要内容

1. 委派工具：`subagent` 从全新上下文开始，`subagent_fork` 继承已完成步骤；`list_agents`、`send_message`、`wait_agent` 用于成员发现与沟通。
2. 子代理返回与结果收集：委派立即返回名称；主会话需要收集结果并完成最终验收，不把“已派出”当作“已交付”。
3. Agent Teams：通过模型/推理菜单为当前会话树开启 Team 模式，或设置新根会话默认值；任务板提供创建、读取、更新、认领等能力。
4. 共享任务板：任务标题/详情、依赖关系与文件触及提示；依赖未完成时认领失败；成员共享同一工作树和身份树。
5. 协作限制：Team 不隔离工作目录、不跨进程协调、不自动释放所有权；随附预设默认不提供中断工具，需在变更配置前评估。

## 前置条件

- 已完成 `DSH-105`，理解普通会话、工具调用与结果验收。
- 当前 profile 支持并启用了 Subagent；使用 Team 时需确认对应服务与工具当前可用。

## 实战案例

对一个示例仓库做“只读调查 + 建议”的小型协作：主会话派一个子智能体梳理测试缺口，另一个整理文档不一致之处，再由主会话汇总并核对证据。随后在 Team 模式下创建两项有依赖的共享任务，由成员认领、完成后由主会话验收；该案例明确不并发修改同一文件，以免把写入冲突当作能力展示。

## 技术依据

- `@deepseek-ai/dsh-agent-team` README：Team 模式、任务认领、依赖、所有权、共享目录与限制。
- `docs/tool-catalog.zh.md`：`subagent`、`subagent_fork`、`list_agents`、`send_message`、`wait_agent`、`team_task_*` 与可选 `interrupt_agent`。
- `@deepseek-ai/dsh-web-app` README：Subagent/Agent Teams UI、Team 模式入口和中断工具默认关闭。
- `docs/architecture.zh.md` 与 `@deepseek-ai/dsh-subagent`、`@deepseek-ai/dsh-tool-subagent`、`@deepseek-ai/dsh-tool-subagent-control` README：运行时成员关系和提供方边界。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-subagent-tree.png` | 展示真实父会话、子智能体及各自职责的成员树，说明谁委派了谁 | 在测试会话中运行后截图并脱敏 | 待制作 |
| `imges/02-team-task-board.png` | 展示 Agent Teams 共享任务板上的任务状态、依赖或文件触及提示，说明协作与任务归属 | Team 模式实际执行后截图 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- 不设置独立 `examples/`：本章聚焦委派与协作交互，示例任务、提示词和验证记录在正文中给出。
