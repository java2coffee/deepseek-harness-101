---
layout: tutorial
title: "DSH-203 · 长任务管理：计划模式、Goal 与待办清单"
description: "DeepSeek Harness 101 教程：长任务管理：计划模式、Goal 与待办清单"
---

# DSH-203 · 长任务管理：计划模式、Goal 与待办清单

> **文章状态：READY**  
> 任务编号：`DSH-203`｜所属模块：模块二 DSH 核心功能｜最后更新：2026-12-28  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

任务变长后，最常见的问题不是“工具不够”，而是方向尚未确认、目标在轮次之间丢失、步骤没有留下可核对的状态。DSH 用三种不同机制处理这些问题：计划模式先提交方案由你批准，Goal 记住跨轮次目标并按预算续行，待办清单展示当前步骤。它们不能互相替代。

## 学习目标

读完本章，你应当能够：

- 区分计划模式、Goal 和待办清单各自解决的问题。
- 会用 `/plan` 进入计划模式，评审计划并批准，或要求继续规划。
- 理解 Goal 的单会话持久性、Round 上限与自动续行边界，只在确有跨轮次目标时创建。
- 会用 `todo_write` 的整表更新说明步骤进度，并知道它不是权限审批或验收结论。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：实际验证 `/plan` 进入计划模式、提交计划、点击 Approve 后的 `Plan approved — plan mode exited` 工具结果；验证 `todo_write` 的三项清单与展开显示；通过 `create_goal` 创建上限为 1 轮的 Goal，观察到一次自动续行与上限后的 `Blocked Goal`。`/goal` 命令、人工暂停/恢复/清除、`update_goal` 的完成与人工阻塞、revision 冲突、恢复会话后的续行边界未实测，依据官方文档说明；其余未验证项见公开证据。模型侧为脚本化受控测试模型 |
| 最后验证日期 | 2026-12-28 |

受控测试模型只按脚本发出 `exit_plan_mode`、`todo_write`、`create_goal` 等调用，不执行推理，也没有真正修复代码。截图中的 assistant 文字由脚本产生；计划模式、Goal 状态和待办投影由 DSH 实际处理。界面里的 `Usage 0 tok` 表示端点未返回 usage。

## 核心内容

### 计划模式：先提交方案，再决定是否执行

输入 `/plan` 进入计划模式；`/plan <message>` 会把该消息作为受计划引导的下一条请求；`/plan off` 直接离开，并取消尚未生效的进入。模型完成探索后，以 Markdown 提交计划，并从标题开始书写。评审时，本版本 Web UI 提供 **Request changes** 与 **Approve** 两个按钮；官方 `plan-mode` README 将这两个动作写作 Keep planning 与 Approve，界面的 Request changes 对应文档中的 Keep planning。

批准后，工具结果返回 `Plan approved — plan mode exited; carry out the plan starting with your next step.`，模型在之后的步骤按计划执行。若选择要求修改，反馈会通过工具结果返回，模型修订后重新提交。若没有可用的交互评审，`exit_plan_mode` 不能运行，但 `/plan off` 仍可离开。

**计划模式是引导，不是权限沙箱。** 它不禁止工具调用；需要强制只读规划时，应组合沙箱与审批。计划模式也会改变系统提示词，影响请求前缀，但不会自动扩大或缩小工具权限。

### Goal：跨自动轮次记住一个完成目标

Goal 是会话日志中的持久目标。每个会话至多保留一个当前 Goal；持久 phase 有 `active`、`paused`、`blocked`、`complete` 四种，并记录已开始的 Round 数与上限。默认上限为 256；`create_goal` 可以显式指定 `max_goal_rounds`。模型工具是 `create_goal`、`get_goal` 与 `update_goal`；人可以用 `/goal` 系列命令创建、编辑、暂停、恢复或清除 Goal，界面的 Goal 条带也提供编辑、暂停/恢复与清除。`complete` 由模型通过 `update_goal` 报告；`blocked` 既可能来自模型报告，也会由驱动器在 Round 上限耗尽等策略条件下写入。界面条带不提供完成动作。

Goal 适合“完成一次迁移”或“修复所有失败门禁”这类需要跨多个自动轮次的目标，不适合普通单轮小任务。`create_goal` 需要人类直接发起的顶层轮次；自动续行会在每个会话开始边界后停用，即使持久状态仍为 `active`，也需要显式恢复后才能继续。这个设计避免无人监督时无限执行。

本次测试把 `max_goal_rounds` 设为 1。第一次完成后，界面出现 `Continuing goal`，随后又完成一次，最终 Goal 条带显示 `Blocked Goal`，界面总计 2 turns 3 steps。该会话日志记录的 `blockedReason.code` 为 `round-limit`、说明为 `Goal reached its configured limit of 1 rounds.`，即驱动器在轮次上限处写入了 blocker，而不是受控模型调用了 `update_goal`。它说明自动续行有预算，达到上限后不会无限运行。

### 待办清单：让步骤进度可见

`todo_write` 每次提交完整列表，新列表替换旧列表；每个条目只有简短描述和 `pending`、`in_progress`、`completed` 三种状态。成功返回 `Updated todo list: <pending> pending, <inProgress> in progress, <completed> completed.`，界面随即显示检查清单。列表属于一个 agent；subagent 各自维护自己的列表，不共享。

待办是计划与展示工具，不是权限审批，也不阻止模型调用其他工具。它可以向用户展示当前步骤进度，但“列了待办并标记完成”不能代替测试和差异验收。

## 操作步骤

### 前置条件

- 已完成 [DSH-106](../../01-quick-start/06-first-code-task/)，能在 Standard mode 会话中完成一个小任务。
- 使用支持斜杠命令的 Web UI；Goal 与待办工具需当前 preset 实际提供。
- 准备一个只读示例仓库；本章实测复用 [DSH-201 的 examples](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/02-core/01-files-and-code-context/examples/README.md)。不要直接在教程仓库中运行任务，先复制到独立工作区，以免计划或 Goal 测试意外修改文件。

### 1. 进入计划模式并提交计划

在会话中输入：

```text
/plan 请为这个仓库的 slugify 缺陷制定修复计划：
先定位实现与测试，再给出最小修改和验收步骤。不要修改文件。
```

本次界面显示 `plan` 徽章与 `Plan mode on. Use /plan off to leave.`；模型调用 `exit_plan_mode`，提交包含目标、五个步骤和验收标准的 Markdown 计划。底部 **Plan review** 卡片提供 Request changes 与 Approve，右侧显示计划全文。

### 2. 评审并批准

阅读“步骤”和“验收”后，决定批准还是要求修改。本次点击 Approve，工具结果确认计划模式退出。需要修改时使用 Request changes，并在界面中给出可操作反馈，例如“补上失败测试的当前输出与退出码检查”；让模型修订后再批准。不要只看计划标题就批准。

### 3. 用待办跟踪步骤

建立一个独立会话，发送：

```text
请为这次修复建立待办清单，列出三个步骤，然后只报告清单状态，不要修改文件。
```

本次 `todo_write` 返回 `2 pending, 1 in progress, 0 completed`，底部 **To-dos** 显示 `1 in progress · 2 pending`，展开后为“定位 slugify 缺陷”“修复实现并补充回归测试”“运行测试并核对差异”。每次状态变化都应整表提交，并在完成前核对证据。

### 4. 用有限 Goal 演示自动续行

只有在你确实希望跨轮次继续时才创建 Goal。本次为了可验证且不无限运行，发送：

```text
请创建一个最多 1 个自动续行轮次的持久目标：
完成示例仓库的 slugify 修复并验证所有测试。只记录目标，不要修改文件。
```

模型调用 `create_goal(objective, max_goal_rounds=1)`；工具返回 `phase: active`、`roundsStarted: 0`、`maxGoalRounds: 1`、`activation: armed`。界面出现 `Continuing goal` 后达到上限，最终显示 `Blocked Goal`。实验结束后，不要把这个演示 Goal 留在真实会话中。

## 技术原理

计划模式在进入时加入条件式的 `plan:policy` 系统提示，退出时在步骤边界记录停用。`exit_plan_mode` 从会话首次进入计划模式起出现在 schema 中；此后即使离开计划模式也会保留，以避免工具目录额外变化。首次进入前的调用返回 `UNKNOWN_TOOL`，退出后的调用因当前不处于计划模式而失败。批准或继续规划由交互评审 seam（界面中的评审交互通道）处理；计划状态按标签页同步并可在重启后保留。

Goal 的持久状态来自会话日志中的 `goal/change` 事件；每次变更带精确的 `id` 与 `revision`，陈旧引用会被拒绝。`activation` 的 armed/disarmed 是进程本地缓存，不写入 revision。Goal Round 通过带来源的 `user/message` 推进，并在上限与连续阻塞规则下停止。待办清单则是单个 agent 的会话投影，整表替换，适合展示但不应作为跨 agent 的共享任务板。

## 技术图表

![计划评审卡片](imges/01-plan-review.png)

*图 1：计划模式提交后的真实 Plan review 卡片。本版本按钮为 Request changes 与 Approve；官方 README 写作 Keep planning / Approve。*

![右侧的完整计划](imges/02-plan-document.png)

*图 2：同一会话右侧显示的计划全文，含目标、五个步骤和验收标准。受控模型没有在批准后继续修改文件。*

![Goal 条带与上限后的状态](imges/03-goal-blocked.png)

*图 3：Goal 创建后发生一次 Continuing goal，达到设定的 1 轮上限后，composer 上方显示 Blocked Goal。完整工具结果见 [公开证据](../../../evidence/dsh203-plan-goal-todo.txt)。*

![展开的待办清单](imges/04-todo-list.png)

*图 4：待办清单展开后的真实界面。三项任务中一项 in progress、两项 pending；它显示步骤进度，不是权限或验收结论。*

## 实际案例

计划案例从“先定位实现与测试、给最小修改和验收步骤”开始，模型提交五步计划，批准后返回计划已退出的工具结果。Goal 案例使用 `max_goal_rounds=1`，观察到创建、自动续行一次和上限后的 Blocked 状态。待办案例记录三项清单，界面计数与工具返回一致。

这三项能力验证的共同点是“状态转换可观察”，但边界不同：计划模式验证了进入、提交与批准，没有验证 Request changes 反馈回路；Goal 验证了创建和轮次上限，没有验证 `/goal` 命令、人工暂停/恢复/清除或 `update_goal` 的完成与人工阻塞；待办验证了记录与显示，没有验证提醒、并行进行中限制或跨 agent 共享。真实模型中这些机制是否被正确使用，仍需读者按任务目标判断。

## 常见问题

### 计划模式能不能保证模型不改文件？

不能。官方明确说明它是引导而非执行沙箱，工具仍然可调用。需要强制只读时，请使用只读文件策略、沙箱或审批。检查计划是否被执行，也要看后续工具调用和差异。

### 为什么 Goal 重启后不自动继续？

Goal 的持久 phase 会保留，但自动续行是进程本地标志；任何会话开始边界后都会停用，需要人显式恢复。这样避免重启后在无人监督下继续执行。普通单轮任务不应创建 Goal。

### 待办清单能共享给子代理吗？

不能。待办列表属于创建它的 agent，每个子代理各自维护列表。需要共享任务、所有权和依赖时，应使用 DSH-204 的 Agent Teams 共享任务板。

## 本章小结

- 计划模式让方案先评审；它改变引导，不改变权限。
- Goal 持久记录跨轮次目标、phase 与 Round 预算；续行需要显式启用并受上限约束。
- 待办清单用整表更新展示步骤状态，不替代验收。
- 先确认目标，再用计划；确有跨轮次目标才建 Goal；执行步骤用待办跟踪。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-28。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 计划模式：[packages/plan/plan-mode/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/plan/plan-mode/README.zh.md)、[packages/client/ui-plan/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-plan/README.zh.md)。
3. Goal 服务、工具、命令与驱动器：[packages/goal/goal/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/goal/goal/README.zh.md)、[packages/goal/tool-goal/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/goal/tool-goal/README.zh.md)、[packages/goal/command-goal/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/goal/command-goal/README.zh.md)、[packages/goal/goal-round-driver/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/goal/goal-round-driver/README.zh.md)、[packages/client/ui-goal/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-goal/README.zh.md)。
4. 待办工具：[packages/todo/tool-todo/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/todo/tool-todo/README.zh.md)。
5. 工具清单：[docs/tool-catalog.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md) 中的 `exit_plan_mode`、`create_goal`、`get_goal`、`update_goal` 与 `todo_write`。
6. 本文实测：[dsh203-plan-goal-todo.txt](../../../evidence/dsh203-plan-goal-todo.txt)。

## 章节导航

[← 上一篇](../02-shell-and-jobs/) ｜ [返回目录](../../../) ｜ [下一篇 →](../04-subagents-and-agent-teams/)
