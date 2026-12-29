---
layout: tutorial
title: "DSH-204 · 委派与协作：Subagent、Agent Teams 与共享任务板"
description: "DeepSeek Harness 101 教程：委派与协作：Subagent、Agent Teams 与共享任务板"
---

# DSH-204 · 委派与协作：Subagent、Agent Teams 与共享任务板

> **文章状态：READY**  
> 任务编号：`DSH-204`｜所属模块：模块二 DSH 核心功能｜最后更新：2026-12-28  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

当一个任务可以拆成独立调查、限定实现或交叉审查时，把所有步骤都塞进主会话会快速消耗上下文。Subagent 把子任务交给拥有独立上下文的 agent；Agent Teams 则在这棵 agent 树上增加一个可共享、可认领、带 revision 的任务板。前者是委派机制，后者是协作协调机制。

## 学习目标

读完本章，你应当能够：

- 区分全新上下文委派的 `subagent` 与继承已完成步骤的 `subagent_fork`。
- 用 `list_agents`、`send_message`、`wait_agent` 理解成员发现、沟通与结果收集。
- 通过模型菜单为会话树开启 Team 模式，并区分“共享任务板”与“任务已完成”。
- 知道 Team 共享工作区、不隔离目录、不自动释放所有权，写入范围只是提示，协作仍要设置验收点。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：实际验证 `subagent` 委派、`wait_agent` 等待、子代理完成通知与 Session panel 的 Subagents 分栏；实际验证通过菜单开启 Team、共享任务板的创建与列表，以及 `team_task_update` 的 claim/CAS revision。子代理只做脚本化说明，未执行文件工具；未验证 `subagent_fork`、`send_message`、依赖、并发写入、所有权释放、默认值保存、共享任务持久性与关闭 Team 的确认；其余边界见公开证据。模型侧为脚本化受控测试模型 |
| 最后验证日期 | 2026-12-28 |

受控测试模型同时处理父会话和子会话请求，按脚本发出 `subagent`、`wait_agent`、`team_task_*` 调用，不执行推理。父会话与子代理的文字均由脚本给出；委派、成员目录、通知和共享任务板由 DSH 实际处理。界面里的 `Usage 0 tok` 不代表真实 token 消耗。

## 核心内容

### Subagent：把独立任务交给另一个上下文

`subagent` 从全新上下文开始，工具不接受目录参数；子级从调用者的工作区目录启动。由于子级不共享主会话历史，`prompt` 必须自含：目标、输入、约束和输出形式都要写清。`subagent_fork` 面向另一种情况：后续分析或审查需要利用已完成步骤（包括本轮先前工具结果）时，继承父级上下文。它仍然是一个独立管理的 agent，而不是主会话中的普通工具调用。

委派在运行时接受任务后，工具立即返回 `started subagent <name>`，例如 `started subagent reviewer`。这不表示任务完成。运行时会在子代理结束时发送完成通知；若父级仍在线，通知会以一条新消息送入，并携带子代理的最终回答；例外是子任务结束前刚向父级发过消息，此时最终回答以那条消息为准，通知不再重复携带。父级可以调用 `wait_agent` 等待下一步收件箱，也可以在只等结果时结束本轮，让通知在下一轮触发；不要用循环轮询代替通知。

本次运行中，主会话工具列表包含 `subagent`、`subagent_fork`、`list_agents`、`send_message`、`wait_agent`。实际调用了 `subagent` 与 `wait_agent`；子代理返回的 closing message 被父级收到，Session panel 显示一个成员。

### 成员发现与沟通

`list_agents` 列出根代理和可继续的后代，包含名称、描述与状态；根名为 `lead`，后代名称是从根开始的路径，例如 `reviewer` 或 `reviewer/checker`。`running` 表示正在工作，`inactive` 只表示当前没有轮次执行，不表示任务成功或失败。

`send_message` 向同一棵树中的另一个 agent 发消息：工作中的目标在下一步接收，空闲的本地子代理可用消息启动新轮次；返回只确认收件箱接受，不返回回复。`interrupt_agent` 用于请求后代停止当前工作，但它属于可选控制工具，本次没有验证。不要把“消息已发送”当成“任务已完成”。

### Agent Teams：在树上增加共享任务板

Team 模式不是另一种 agent 运行时，也不是子代理的替代品。它建立在 subagent 运行时之上，使用根会话的任务板协调成员。界面的入口在模型与推理等级菜单：选择 **Agent teamwork**，进入二级面板打开 **Enable agent teamwork**。面板说明它通过共享任务板协调复杂任务，同时带来更高的 token 成本。

开启后，根会话的模型工具增加 `team_task_create`、`team_task_get`、`team_task_list` 与 `team_task_update`；Session panel 会增加 **Shared tasks** 分栏。任务有标题、完整说明、状态、owner、revision、`blocked_by` 依赖与提示性的 `write_scopes`。更新必须带 `expected_revision`，过期更新会返回 `TEAM_TASK_STALE_REVISION`，从而避免两个成员静默覆盖。

官方说明，Team 模式可以用模型菜单切换，并把选择保存为新根会话的默认值；新模式对当前会话树的后续步骤生效。本次没有验证默认值保存。官方说明，已有会话在记录过模型请求后关闭 Team 需要确认，因为工具、协作指引和提示词缓存都会变化；本次只在空白会话中开启，没有验证关闭确认。

### 协作不等于隔离

Team 不创建隔离工作目录，不跨进程协调，也不自动释放任务所有者。成员共享同一棵树的身份和工作区；`write_scopes` 只是重叠提示，不阻止认领，也不是写入锁。两个成员并行修改同一文件仍可能互相覆盖。任务板解决的是“谁负责、处于什么状态、依赖是什么”，不是文件系统隔离。

因此协作任务应拆成低冲突的单元，例如只读调查、测试缺口整理与文档核对，并在主会话统一验收。若需要实际并发写代码，应配合版本控制、分支或独立工作区，并在合并前检查 diff 与测试。

## 操作步骤

### 前置条件

- 已完成 [DSH-105](../../01-quick-start/05-first-code-task/)，知道如何启动 Standard mode 会话并查看 Session panel。
- 当前 profile 支持 Subagent；使用 Team 时，确认对应服务与工具可用。
- 子任务应可自含，并且不与其他成员并发修改同一文件。

### 1. 委派一个只读子任务

在 Standard mode 会话发送：

```text
请把核对测试覆盖的工作委派给一个名为 reviewer 的子代理，等它完成后只汇报结论；
主会话不要重复它的中间步骤。
```

父会话应调用 `subagent`，并给 `reviewer` 一份包含输入、范围和输出形式的完整任务。观察工具结果与 Session panel：出现 `started subagent reviewer`，Subagents 分栏出现成员；子代理结束后，父级收到完成通知，再决定是否验收。

### 2. 把结果收回来

如果只要等子代理结束，可以像本次一样调用 `wait_agent`；如果主会话还有独立工作，就继续做。无论哪种方式，都要在最终回答前核对子代理交付的证据。子代理只返回结论时，结论不是原始证据；需要它回报文件、测试或命令输出，或让主会话复核。

### 3. 开启 Team 并建立共享任务

在空白根会话的模型菜单中打开 **Agent teamwork**，再打开 **Enable agent teamwork**。确认模型按钮出现 Team 标记，Session panel 出现 Shared tasks 后，发送：

```text
请用共享任务板记录这次修复的两个工作包，认领只读核对任务，
核对任务状态后只汇报任务板状态，不要修改文件。
```

本次工具实际完成：创建 task-1 与 task-2；`team_task_list` 显示两条 pending、无 owner；对 task-1 以 `expected_revision=1` 执行 `claim`，返回 revision=2、`in_progress`、owner=`lead`，task-2 仍为 pending。

### 4. 由成员执行并收回任务

本次只验证了创建与认领，没有让成员真正执行任务。实际协作时，应由 owner 根据最新 `team_task_get`/`team_task_list` 的 revision 执行 `complete`、`release` 或重新打开，并让主会话检查文件与测试。官方说明，依赖未完成时认领会失败，不能靠修改任务板绕过依赖；本次没有验证这条负例。

## 技术原理

Subagent 运行时按 provider 管理委派；本地 spawn/fork 子代理保留持久会话，可接受后续消息，外部后端通常只执行一次并自动汇报。完成通知由运行时投递；等待工具只监听下一步收件箱，不消费消息，也不启动 agent。Team 服务以根 Session 为任务板所有者，任务变更是版本化快照，依赖按 DAG 校验；根或 owner 可以变更任务，只有 Lead 可以 `reassign`。

共享任务板的事实写入根 Session 日志，每个 Agent 自己的消息属于该 Agent。成员资格来自 subagent 树，Team 不维护第二套成员权限来源。`maxTasks` 默认 256；达到上限会返回类型化错误，而不是复用 id。

## 技术图表

![Subagent 结果与成员面板](imges/01-subagent-result.png)

*图 1：真实父会话局部。父级先说明委派，随后收到 reviewer 的完成通知；Session panel 显示 Subagents 1 与成员“核对测试覆盖”。子代理返回的是脚本化结论，没有调用文件工具。*

![模型菜单中的 Team 开关](imges/02-enable-agent-teams.png)

*图 2：模型菜单二级面板，Enable agent teamwork 开关处于 On；该面板同时说明共享任务板的作用与更高的 token 成本。开关前后的 aria-checked 记录见公开证据。*

![Team 共享任务板](imges/03-shared-task-board.png)

*图 3：Team 模式下的真实会话。Session panel 的 Shared tasks 分栏列出两个任务；会话文字说明第一个任务已 claim 为 in_progress、第二个仍为 pending。Team 模型按钮标记与 task-1 revision=2、owner=lead 的工具结果见 [公开证据](../../../evidence/dsh204-subagents-and-teams.txt)。*

## 实际案例

案例的第一部分只委派了一项只读核对，父会话最终只保留结论；这验证了“立即返回名称、完成后通知、父会话接收结论”的路径；真实子代理的代码审查与主会话验收仍需另行执行并核对文件、测试或命令证据。第二部分开启 Team，创建两个共享任务，其中一个由根代理认领，另一个保持待处理。没有并发写文件，也没有让成员真正修改仓库。

能证明的是：本次版本中 Subagent 委派、完成通知、成员面板，以及 Team 的开关、任务创建、列表和 CAS claim 可以协同工作。不能证明的是：子代理真实检查质量、`subagent_fork` 的继承、依赖约束、写入警告、关闭 Team 的确认或并发协作的正确性。把“任务板显示两个任务”当成“两个工作包已完成”尤其错误。

## 常见问题

### 子代理结束后，主会话为什么没有自动显示结果？

子代理立即返回名称，完成通知会在结束时递送。主会话若正在等待，可以用 `wait_agent`；若它已经结束本轮，通知到达后会启动下一次模型请求。无论哪种方式，都要检查最终回答是否真的包含验收所需的信息。

### Team 能防止两个子代理改同一个文件吗？

不能。Team 不隔离工作目录，`write_scopes` 只提供重叠提示，不阻止认领或写入。需要在协作前划分文件边界，并通过版本控制或审核合并。

### 为什么不建议在普通单轮任务里打开 Team？

Team 会注入任务板工具与协作提示，增加 token 成本，也会改变请求前缀。任务无法真正拆分时，普通 Subagent 或单会话更合适。

## 本章小结

- `subagent` 使用全新上下文，`subagent_fork` 继承已完成步骤；本地子代理结束时通过通知交付结果。
- `list_agents` 看树，`send_message` 发消息，`wait_agent` 等下一步收件箱，不把派出当成交付。
- Team 在 subagent 树上增加共享任务板，工具按 Team 模式启用，任务更新带 revision 校验。
- Team 不隔离工作区、不自动释放 owner；写入范围只是提示，协作要有人类验收。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-28。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 委派与控制工具：[packages/subagent/tool-subagent/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subagent/tool-subagent/README.zh.md)、[packages/subagent/tool-subagent-control/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subagent/tool-subagent-control/README.zh.md)、[packages/subagent/subagent/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subagent/subagent/README.zh.md)。
3. Agent Teams：[packages/team/agent-team/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/team/agent-team/README.zh.md)、[packages/client/ui-agent-team/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-agent-team/README.zh.md)、[docs/subsystems/agent-team.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/agent-team.zh.md)。
4. 子系统说明：[docs/subsystems/subagent.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/subagent.zh.md)。
5. 工具清单：[docs/tool-catalog.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md) 中的 `subagent`、`subagent_fork`、`list_agents`、`send_message`、`wait_agent` 与 `team_task_*`。
6. 本文实测：[dsh204-subagents-and-teams.txt](../../../evidence/dsh204-subagents-and-teams.txt)。

## 章节导航

[← 上一篇](../03-plan-goal-todo/) ｜ [返回目录](../../../) ｜ [下一篇 →](../05-web-image-office/)
