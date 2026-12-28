# DSH-505 · 多智能体运行时：Subagent、Agent Teams 与协作边界

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-505`｜所属模块：模块五 DSH 技术架构与源码分析｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 说明 Subagent 提供方 seam 与运行时树的关系，区分 Spawn（全新上下文）和 Fork（继承已完成步骤）。
- 理解 Team 模式如何在既有成员树上增加共享任务板、所有权和比较并交换更新。
- 识别消息通信与共享任务这两个机制为何分离，以及等待/收件箱/中断的行为边界。
- 能定位相关源码包和持久事实，比较普通委派与 Team 的增量能力。

## 主要内容

1. 运行时关系：每个根 Agent 及其后代构成树；Subagent 运行时解析成员身份，工具通过名称寻址；成员可以有自己的作用域和工具集合。
2. 委派提供方：`subagent` 与 `subagent_fork` 的行为差异；返回子代理名称后由主会话通过控制工具沟通并收集结果。
3. 控制工具：`list_agents`、`send_message`、`wait_agent` 的职责；中断工具 `interrupt_agent` 是否出现取决于部署配置，不在正文里默认承诺。
4. Team 增量：根会话开启 Team 后共享任务板可用；任务支持依赖、认领、释放、完成、重开，更新带版本比较；任务不是消息，`wait_agent` 不会因为任务变化自动唤醒另一个 Agent。
5. 边界：Team 成员共享同一检出目录；不跨进程协调，也不自动释放任务所有权；并发写入可能重叠，任务提示不阻止冲突。
6. 证据链：子会话与根会话的日志、消息与任务事实如何持久化；用源码/真实运行验证成员树和任务板，而非只看 UI 标签。

## 前置条件

- 已完成 `DSH-204` 与 `DSH-502`，理解 Team 交互与 Agent Loop。
- 能阅读 TypeScript，并准备一个启用 Team 的隔离测试会话；不修改用户生产 Profile。

## 实战案例

在同一示例任务上分别使用“普通 Subagent”和“启用 Team 的 Subagent”做只读调查：前者仅完成委派与结果收集，后者在共享任务板上创建/认领一项任务并完成。对照两种情况的工具列表、成员树与持久事实，标出 Team 增加了什么、没有增加什么；不演示未配置的 `interrupt_agent`，不以 UI 任务“完成”代替主会话验收。

## 技术依据

- `docs/architecture.zh.md` 的 Subagent、Agent Teams 与事件。
- `@deepseek-ai/dsh-agent-team` README：任务板、成员关系、消息与限制。
- `docs/tool-catalog.zh.md`：委派、控制与 Team 工具的名称/条件。
- `@deepseek-ai/dsh-subagent`、`@deepseek-ai/dsh-subagent-spawn-in-process`、`@deepseek-ai/dsh-subagent-fork-in-process`、`@deepseek-ai/dsh-web-app` README。

## 配图计划

> 当前均未制作。正文完成时至少落地两张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-multi-agent-runtime.png` | 展示根 Agent、后代、消息、共享任务与持久日志的实体关系，并标出 Spawn/Fork 的差异 | 根据官方架构与包 README 绘制，注明源码出处 | 待制作 |
| `imges/02-team-runtime-evidence.png` | 展示一次真实 Team 运行的成员树与任务状态变化，把设计模型与实际工具结果对应起来 | 隔离环境运行后截图/日志节选并脱敏 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- 不设置独立 `examples/`：本章以官方源码与真实会话轨迹分析为主；Team 项目示例见 `DSH-402`。
