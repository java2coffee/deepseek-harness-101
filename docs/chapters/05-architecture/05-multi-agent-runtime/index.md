---
layout: tutorial
title: "DSH-505 · 多智能体运行时：Subagent、Agent Teams 与协作边界"
description: "DeepSeek Harness 101 教程：多智能体运行时：Subagent、Agent Teams 与协作边界"
---

# DSH-505 · 多智能体运行时：Subagent、Agent Teams 与协作边界

> **文章状态：READY**  
> 任务编号：`DSH-505`｜所属模块：模块五 DSH 技术架构与源码分析｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

把任务拆给多个 Agent，难点不是多写几个提示词，而是身份、消息、工作状态和资源边界。DSH 的 Subagent 运行时维护一棵有名字和容量的成员树，每个成员拥有自己的持久会话；Agent Teams 再在这棵树上增加共享任务板。二者可以组合，但解决的问题不同。

## 学习目标

读完本文后，你将能够：

- 说明 Subagent 提供方 seam、成员树与 Spawn、Fork 两种上下文边界的关系。
- 区分 `list_agents`、`send_message`、`wait_agent` 与 Team 任务工具的职责。
- 解释共享任务板的 CAS 更新、依赖和提示性写入范围，以及容量与共享工作区限制。
- 从源码和实际运行中核对成员目录、子会话、消息通知与任务持久事实。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME`、临时工作区与临时 Documents |
| 验证状态 | **部分验证**：实际验证 `subagent` 与 `subagent_fork` 并行委派、`list_agents`、`send_message`、`wait_agent`、子成员目录、Team 工具注入与重启后 Team 任务板。未验证深度嵌套、容量耗尽、依赖阻塞、完成/释放/重开/改派/删除、任务上限、`interrupt_agent`、team 子成员认领、跨进程协调与并发写文件 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环上的受控测试模型：它按脚本发出工具调用，**不执行推理**；父会话、子代理和 Team 会话的 assistant 文字都由脚本给出，`Usage 0 tok` 不是真实消耗。委派、成员目录、消息投递、任务板、工具筛选、子会话持久化与完成通知均由 DSH 实际处理。

## 核心内容

### 委派建立在一棵成员树上

`@deepseek-ai/dsh-subagent` 是委派 seam：它通过具名提供方管理 activation，统一处理启动、名称、容量、消息和释放。进程内的 `spawn` 与 `fork` 后端创建的本地子级是可继续会话，外部后端只执行一次。每次委派会立即返回名称（如 `started subagent reviewer`），子级在自己的会话里继续工作；如果创建者仍在线，它结束后父级会收到完成通知。

成员的身份由运行时解析，而不是由 Team 另建名册。根名为 `lead`，子级名称在其创建者的子级之间唯一；完整名称是从根开始的斜杠路径，例如 `reviewer`、`reviewer/checker`。本次运行创建了两个直接子级：`reviewer` 与 `forked`。父会话日志的 `subagent/catalog` 记录了成员名、`childId`、`mode` 与显示标签；子会话自己的 `subagent/descriptor` 记录了提供方是 `spawn` 还是 `fork`。这两个目录事实分开保存，正好对应“父级发现成员”和“子级声明来源”两个方向。

控制工具分工明确：`list_agents` 列出整棵树并返回容量；`send_message` 按名称把消息送入目标收件箱，工作中的成员在下一步接收，空闲的本地成员会因此开始新轮次；`wait_agent` 等待当前调用者自己的下一步输入，包括成员消息与完成通知。`interrupt_agent` 是否出现取决于部署配置：`tool-subagent-control` 包允许用 `config.interrupt: false` 省略它（包 README 记录的默认值为 `true`），本次隔离 web profile 就是这样配置的，模型请求工具列表里也没有它。因此不能把“可中断”当成默认能力。

### Spawn 与 Fork 的上下文边界

`spawn` 创建的是一个全新子 Agent：它不继承父级对话，任务提示必须自包含，只继承工作目录、模型选择等运行时设置。`fork` 则把父级在委派步骤开始前已完成的日志作为 seed，子级因此能看到以前轮次和本轮先前步骤的结果；它看不到正在执行的步骤新增的输入、父级回复和这些工具调用。被 Fork 继承的未闭合轮次会在 seed 边界处收口。

本次实测直接读到了差异：`reviewer`（spawn）的子会话 header `isSeeded=false`，`forked` 的子会话 header `isSeeded=true`；两个 header 的 `delegationDepth` 都是 1，子会话 descriptor 的 `provider` 分别是 `spawn` 与 `fork`，`mode` 都是 `continuable`。Fork 子会话在 descriptor 之前已经包含从父级复制的轮次事件；spawn 子会话从自己的对话开始。两者仍然是独立会话：父级只在完成通知里得到最终回答，看不到子级中间步骤，除非子级主动发消息或父级读取其会话。

### Team 在树上增加任务板，而不是另一种运行时

开启 Team 后，根会话的模型工具增加 `team_task_create`、`team_task_get`、`team_task_list`、`team_task_update`；成员仍然是普通的 Subagent。任务包含标题、说明、状态、owner、revision、`blockedBy` 依赖与提示性的 `writeScopes`。每次修改都携带 `expected_revision`，由服务端做比较并交换；过期的写入会返回 `TEAM_TASK_STALE_REVISION`，不会静默覆盖。只有没有 owner 且所有依赖都完成的 pending 任务才能被认领；删除会保留为历史墓碑，不占用活动任务上限。

本次运行用 Team 会话创建了两个任务，列出任务板，然后由根代理认领第一个：工具结果是 `task-1` 从 revision 1 变为 revision 2、状态 `in_progress`、owner 为 lead；`task-2` 保持 pending。Team 请求的工具列表比普通运行多出四个 `team_task_*` 工具。重启并重新打开该会话后，Shared tasks 仍显示两项，展开第一项仍可见描述与 `Owner: lead`。这说明任务板状态来自根会话日志，不是页面临时变量。

消息与任务板必须分开理解。官方 team 文档说明：任务变更不会结束 `wait_agent`、不会向成员投递收件箱消息，也不会启动空闲 Agent；需要成员处理任务更新时，必须调用 `send_message`。任务板解决“谁负责、依赖是什么、当前处于什么状态”，不负责唤醒或交付。

### 容量、生命周期与共享工作区

Subagent 的并发上限是每棵树一份，配置项为 `maxActiveSubagents`，默认 `8`；根不占名额，启动中、空闲驻留、停止中和外部子级的数量都算在内。耗尽时新建与冷恢复都以 `ACTIVATION_LIMIT_REACHED` 拒绝，不会排队。单独读 `capacityOf()` 不会预留名额。委派深度是另一套策略：模型委派工具的设置默认 `maxDepth` 为 `1`，直接调用服务时可自行提供请求深度。Team 另有 `maxTasks`，默认 `256`。

本次运行把两个子代理停在 `wait_agent`，此时 `list_agents` 返回 `Subagent capacity: running=2, limit=8`，并列出根与两个成员均为 `running`；随后父代理发送两条 `send_message`，工具结果为 `message delivered to agent reviewer` 与 `message delivered to agent forked`；`wait_agent` 返回 `{"timedOut":false}`，随后父级收到两条完成通知。这验证了运行中的消息投递、等待与通知，不等同于验证容量上限或冷恢复后的继续执行。

Team 不创建隔离工作区，成员默认继承创建者的当前工作目录；模型侧委派工具也不接受目录参数。`writeScopes` 只是规范化路径前缀提示，用来在任务板上警告进行中工作的重叠，不阻止认领或授权写入。平台不跨进程协调，也不自动释放任务所有者。因此并行修改同一文件仍可能互相覆盖，应在主会话用 diff、测试和统一验收兜底。

## 技术原理

### 包与事件的对应关系

委派服务与管理器在 `packages/subagent/subagent`；`subagent-spawn-in-process` 与 `subagent-fork-in-process` 分别注册提供方；`tool-subagent` 注册委派工具，`tool-subagent-control` 注册身份、消息、等待和可选中断工具。Team 的共享任务在 `packages/team/agent-team`，模型工具在 `packages/team/tool-agent-team`，Web 任务面板属于 `packages/client/ui-agent-team`。`docs/tool-catalog.zh.md` 列出每个工具的参数与条件。

持久事实分属不同所有者：父级用 `subagent/catalog` 发现成员，子级用 `subagent/descriptor` 和 header 描述来源；消息写入目标成员的收件箱事件；Team 任务以完整快照追加到根会话的 `team/task` 事件，Team 开关写入 `team/mode`。`agentTeam` 投影从根会话日志重放未删除任务与模式，Web 面板读取投影；成员树由 subagent 发现与 `subagentCatalog` 投影维护。二者都是日志派生，不另建第二套成员权限来源。

### 激活过程与结果交付

管理器在启动前预留成员名与容量，随后创建本地子 Agent 或外部执行，接受初始任务；名称重复会在启动前以 `DUPLICATE_AGENT_NAME` 拒绝，名称不合法则以 `INVALID_AGENT_NAME` 拒绝。发布后的 activation 拥有自己的运行归属，调用方通过 `dispose()` 停止它；子级完成后，父级只有在创建者仍在线时才收到完成通知。父级投递会进入模型收件箱；调用方投递则只返回结果，不额外通知。宿主释放根句柄前必须等待并停止整棵树的成员。

这也解释了为什么“子代理结束”与“任务完成”不能互相替代：activation 的结束由运行时结算，任务状态由 Team 任务板记录；两者可能不同步。`list_agents` 中的 `inactive` 只表示此刻没有轮次执行，不表示任务成功、失败或结束。

## 技术图表

![Subagents 成员面板](images/01-subagent-members.png)

*图 1：受控运行的 Session panel。Subagents 2 显示“继承上下文核对”和“全新上下文核对”两个成员均已出现完成勾选；这是面板投影，具体名称与来源见工具结果和子会话日志。*

![Subagent 运行轨迹](images/02-subagent-runtime-trace.png)

*图 2：同一运行的 Trajectory。依次可见 `subagent`、`subagent_fork`、`list_agents`（`running=2, limit=8`）、两次 `send_message` 的 `message delivered` 结果、`wait_agent` 的 `{"timedOut":false}` 和两条 `Background subagent ... finished` 通知。*

![Team 共享任务板](images/03-team-task-board.png)

*图 3：Team 会话重启后的 Shared tasks。两项任务都在，第一项已展开，显示描述与 `Owner: lead`，第二项仍列出；任务来自根会话日志的重放。*

![Team 任务工具轨迹](images/04-team-task-trace.png)

*图 4：Team 运行的 Trajectory。可见两次 `team_task_create` 对 `task-1`、`task-2` 的返回、`team_task_list`，以及 `team_task_update` 调用后 `task-1` 返回 revision 2。右侧长参数与长结果被裁切，完整动作与所有权变化见公开证据。*

## 实际案例

运行 A 在隔离环境中发送任务，要求并行委派一个全新上下文的 `subagent` 和一个继承已完成步骤的 `subagent_fork`，再核对成员树与容量。受控模型依次调用 `subagent`（name=`reviewer`）、`subagent_fork`（name=`forked`）、`list_agents`、两次 `send_message` 与 `wait_agent`，会话为 1 turn、5 steps。父会话初始日志 52 个事件；重新打开后追加一个 `session/end-seed`。spawn 子会话有 27 个事件、`provider=spawn`、`isSeeded=false`；fork 子会话有 36 个事件、`provider=fork`、`isSeeded=true`。两个子会话都把父代理发来的任务和后续消息记录为 `Agent lead sent a message`，并各自记录调用 `wait_agent` 的过程。

运行 B 在模型菜单中开启 Agent teamwork 后发送任务：用共享任务板记录两个工作包，认领只读核对任务，核对状态后汇报。会话为 1 turn、4 steps，请求工具列表有 36 项，比运行 A 的 32 项多出 `team_task_create`、`team_task_get`、`team_task_list`、`team_task_update`。根会话日志记录了 `team/mode` 与三条 `team/task`：`task-1` revision 1、`task-2` revision 1，以及 `task-1` revision 2 的 `in_progress` 快照。两次运行都没有真实推理；脚本化的结论文字不应当作 DSH 的判断结果。

本次未验证：子代理在更深层级被创建、容量达到 8 后的拒绝、Team 任务的上限、依赖阻塞与各状态迁移、子成员认领任务、任务完成后继续消息、冷恢复子代理、子代理共享目录并发编辑、不同进程之间的协作，以及 `interrupt_agent` 的行为。共享工作区与容量结论有的来自官方源码和文档，有的来自本次运行，正文已分别标明。

## 本章小结

- Subagent 运行时维护有名称、可发现、有容量的成员树；每个成员拥有自己的持久会话，父级默认只收到完成通知。
- `spawn` 从空对话开始，`fork` 继承委派步骤之前的已完成历史；二者共享同一套 activation 与目录机制。
- Agent Teams 在既有树上增加带 revision 的共享任务板；任务更新不替代消息，任务完成也不等于成员结束。
- 并发容量属于当前进程中的整棵树；Team 成员共享工作目录，`writeScopes` 只是提示，验收仍需主会话完成。

## 参考资料

1. [架构总览：Subagent 与 Agent Teams](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/architecture.zh.md)
2. [子代理子系统](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/subagent.zh.md)
3. [Agent Teams 子系统](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/agent-team.zh.md)
4. [工具目录](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md)
5. [subagent 运行时包](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subagent/subagent/README.zh.md)
6. [委派工具包](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subagent/tool-subagent/README.zh.md)
7. [Subagent 控制工具包](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subagent/tool-subagent-control/README.zh.md)
8. [进程内 spawn 提供方](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subagent/subagent-spawn-in-process/README.zh.md)
9. [进程内 fork 提供方](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subagent/subagent-fork-in-process/README.zh.md)
10. [Agent Teams 任务板包](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/team/agent-team/README.zh.md)
11. [Team 任务工具包](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/team/tool-agent-team/README.zh.md)
12. [Web Agent Teams 面板](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-agent-team/README.zh.md)
13. [公开证据：DSH-505 多智能体运行时隔离实测](../../../evidence/dsh505-multi-agent-runtime.txt)

## 章节导航

[← 上一篇：DSH-504 会话日志与持久化](../04-session-persistence/) ｜ [返回目录](../../../) ｜ [下一篇：DSH-601 项目上下文设计 →](../../06-best-practices/01-project-context/)
