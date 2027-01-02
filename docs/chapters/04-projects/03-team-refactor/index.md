---
layout: tutorial
title: "DSH-403 · 项目三：用 Agent Teams 完成跨模块重构"
description: "DeepSeek Harness 101 教程：项目三：用 Agent Teams 完成跨模块重构"
---

# DSH-403 · 项目三：用 Agent Teams 完成跨模块重构

> **文章状态：READY**  
> 任务编号：`DSH-403`｜所属模块：模块四 DSH 项目实战｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

重构最大的风险不是代码改错，而是“每个任务都完成了，合起来却改变了外部行为”。本章在 `ledger-demo` 的扩展仓库里，把重复的金额格式化逻辑抽成共享模块，并迁移两个调用方；同时启用 Agent Teams 的共享任务板，记录任务依赖、所有权、写入范围和 revision。任务板负责协调，测试和差异才负责验收。

## 学习目标

读完本文后，你将能够：

- 把跨模块重构拆成可独立验收、依赖清晰的 Team 任务。
- 使用共享任务板的创建、认领、依赖和完成流程，并把最终集成责任保留在主会话。
- 识别共享工作树下的写入冲突风险，理解 `writeScopeWarnings` 只是提示，并用依赖、串行任务或拆分写入范围降低风险。
- 用回归测试、差异复核和行为一致性证明重构“没有改变外部行为”。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME`、隔离工作区与临时 Documents；Team 在会话内由开关启用 |
| 验证状态 | **部分验证**：实际把 `Enable agent teamwork` 从 Off 切到 On，确认请求工具出现 `team_task_create`、`team_task_get`、`team_task_list`、`team_task_update`；创建两个任务、设置依赖、依次认领并完成，根会话执行了真实的文件迁移与测试。基线 12 个测试通过，重构后 16 个测试全部通过。未验证多成员并行写入、CAS 冲突、reassign/release/reopen、成员崩溃恢复或跨进程协调。 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环受控测试模型：不执行推理，assistant 文字与工具调用为脚本；`apply_patch`、`bash`、`team_task_*`、测试与差异由 DSH 实际处理。界面里的 `Usage 0 tok` 是因为端点没有返回 usage，不代表真实消耗。本次验证没有启动额外的 Team 成员，两个任务都由根会话按顺序执行，因此验证的是任务板、依赖和 CAS 流程，而不是多成员并行协作能力。

## 核心内容

### 先固定重构的不变量

`examples/` 中有两个重复的金额格式化实现：`src/report.js` 的 `formatMoney` 与 `src/invoice.js` 的 `formatInvoiceMoney`。它们都把整数“分”格式化为带美元符号和千分位的字符串，并保留负号。重构目标是把实现抽到 `src/money.js` 的 `formatMoney(cents)`，再让两个调用方导入它；`renderMonthlyReport`、`invoiceTotalCents`、`renderInvoice`、`renderInvoiceTotal` 的名称、参数与返回值不能改变。

开始前先运行基线：

```sh
node --test; echo "exit=$?"
```

本次得到 12 个测试全部通过、`exit=0`。这 12 项不是装饰，它们固定了现有外部行为：账本 7 项、月度报表 2 项、发票 3 项。重构后新增 `test/money.test.js` 的 4 个直接测试，目标变为 16 项全部通过。如果只有 12 项通过而新增测试没有出现，可能只是没有真正跑新文件；如果新增测试改变了旧断言，则要先判断是行为约定变了，还是测试写错了。

### Team 开启与任务板

在会话的模型菜单里打开 `Agent teamwork` 开关后，composer 的模型按钮出现 Team 标记；本次请求的工具列表也随后出现四个 `team_task_*` 工具。共享任务板挂在 subagent 树的根会话上，任务由 `team_task_create` 创建为无 owner 的 pending 任务，再用 `team_task_update` 的 `claim`、`complete`、`release`、`reopen` 等动作推进。每次更新都带 `expected_revision`，服务端执行 CAS；revision 过期的更新会失败，必须先重新读取任务。

本次创建了两个任务：

1. **建立共享 money 模块并迁移 report.js**：写入范围是 `src/money.js`、`src/report.js`、`test/money.test.js`。
2. **迁移 invoice.js 到共享 money 模块**：写入范围是 `src/invoice.js`，并设置 `blocked_by: ["task-1"]`。

任务 1 先被认领为 `in_progress`，完成后变为 `completed`；任务 2 在依赖解除后认领、完成后也变为 `completed`。根会话在任务 1 第一次测试 16 项通过后执行 `complete`，在任务 2 第二次测试 16 项通过后再执行一次 `complete`，最后用 `team_task_list` 核对两个任务都是完成状态。

需要区分“协调”和“隔离”。Team 不会为每个任务创建独立工作目录，两个任务默认共享同一个工作树；`write_scopes` 只是提示性范围，不是写入锁，也不会阻止两个成员同时改同一文件。官方说明明确指出，Team 不跨进程协调，也不会自动释放任务所有者。本章的两个任务通过“任务 2 依赖任务 1”和互不重叠的写入范围来降低冲突，但真正的安全仍要靠主会话在集成时复核差异与测试。

### 迁移、测试与差异

任务 1 的应用补丁新增 `src/money.js`，把 `src/report.js` 的本地实现删掉并改为 `import { formatMoney } from "./money.js"`，同时新增 4 个直接测试：零、分、千分位与负数。任务 2 删除 `src/invoice.js` 的本地实现，把行项目金额与合计都改为调用共享函数。

两次测试都显示 16 个测试、16 个通过、0 个失败。最后的 `git diff --stat` 只统计已跟踪文件的修改：`src/invoice.js` 与 `src/report.js` 共 2 个文件、4 行新增、17 行删除。新增的 `src/money.js` 与 `test/money.test.js` 还没有 `git add`，因此不在 `git diff` 中；会话的 `Edited 4 files` 卡片会列出它们。判断重构范围时要把两者结合起来，否则会误以为只改了两个文件。

## 操作步骤

### 前置条件

- 已完成 `DSH-204` 与 `DSH-402`，理解 Subagent、Team 任务板与可复现修复。
- 使用可打开模型菜单的 DSH Web UI；Team 模式在会话内开启，不需要另找 Team Profile。示例仓库是 Node.js 项目，基线测试不依赖第三方包。
- 只在隔离工作区练习；示例的金额是教学数据，不对接真实账务系统。

### 步骤

1. 把本章 `examples/` 复制到临时工作区，必要时初始化 Git 并做一次基线提交，确认 12 个测试通过。不要在共享工作树上同时让多个成员修改同一目录。
2. 打开模型菜单，进入 `Agent teamwork`，把 `Enable agent teamwork` 从 Off 切到 On。确认会话出现 Team 标记，再发送重构请求。
3. 先让 DSH 创建任务板，再读取任务列表；本次请求文本是：

```text
请用共享任务板记录并完成这次跨模块金额重构：先建立共享 money 模块并迁移 report.js，
再迁移 invoice.js；保持基线行为，补充共享模块测试，最后只汇报任务板与测试结果。
```

4. 核对任务 1、任务 2 的 id、初始 revision、写入范围与依赖。让 DSH 把任务 2 的 `blocked_by` 设为 `["task-1"]`，再认领任务 1。
5. 让 DSH 执行任务 1 的文件修改并运行测试。只有测试结果达到 16 个通过，才让它把任务 1 标记完成；随后认领依赖已解除的任务 2。
6. 让 DSH 迁移 `src/invoice.js`，再次运行测试。通过后把任务 2 标记完成，读取任务板确认两个任务都是 `completed`，再运行 `git status --short` 与 `git diff --stat && git diff` 复核变更范围。

### 常见失败与清理

- **认领被依赖阻止**：先完成或释放阻塞任务，再重新读取任务 revision；不要绕过依赖直接改任务 2。
- **更新返回 revision 冲突**：重新用 `team_task_get` 或 `team_task_list` 读取最新 revision 后再操作，不要猜 revision。
- **测试没有达到 16 项**：检查新测试文件是否真的被 Node 测试运行器发现；不要只看到旧 12 项通过就标记任务完成。
- **两个成员改到同一文件**：`write_scopes` 不是锁。应改为串行任务，或让一个成员负责写入、另一个成员只读审查。
- **清理**：结束 DSH 进程；若按本章方式使用受控测试模型，一并结束其进程。删除临时副本。本次没有创建重构提交或推送；临时副本仅有一次用于产生 diff 的基线提交，Team 开关与任务状态只在隔离会话内生效。

## 技术原理

`team_task_*` 工具让 Team 在 subagent 树之上共享任务板。任务有 owner、status、blockedBy、revision、ready 与 writeScopeWarnings；更新使用 compare-and-set，避免两个成员基于旧 revision 互相覆盖任务元数据。子代理的控制工具仍负责身份，根会话可以在 Team 模式之外委派子代理；Team 模式额外提供任务板指导。

本次验证中，Team 工具只在开关打开后出现；创建任务返回 `pending`、`revision=1`、`ready=true`。设置 `blocked_by` 后任务 2 先不可就绪，任务 1 完成后才能认领。任务标记只说明协调状态，不检查文件内容；因此主会话仍要自己运行测试并查看差异。受控模型把这些调用写成脚本，但任务板状态、依赖判断、CAS 与测试结果都是真实的 DSH 行为。由于没有启动额外成员，本章不能证明并行效率或冲突处理效果，只能把共享任务板作为可追溯的协调记录来使用。

## 技术图表

![启用 Agent teamwork](images/01-enable-agent-teamwork.png)

*图 1：模型菜单的二级面板。`Enable agent teamwork` 开关已从 Off 切到 On，面板说明共享任务板用于协调多个 agent 的工作，并提示 token 成本会相应提高。*

![两个 Team 任务完成与四处文件修改](images/02-team-tasks-and-edits.png)

*图 2：重构结束后的会话。右侧 `Shared tasks` 显示任务数 2，两个任务都带勾选标记；左侧对话与 `Edited 4 files` 卡片列出 `src/invoice.js`、`src/money.js`、`src/report.js` 与 `test/money.test.js`。最终文字说明两个 Team 任务均已完成；图中 assistant 文字为受控测试模型脚本，模型不执行推理。用量说明见环境表与正文，裁切不含状态栏。*

![最终重构差异](images/03-refactor-diff.png)

*图 3：`git diff` 工具详情。差异统计为 `src/invoice.js` 与 `src/report.js` 两个已跟踪文件，`src/invoice.js` 的差异显示删除本地实现并改为 `import { formatMoney } from "./money.js"`。*

![16 个测试全部通过](images/04-final-tests-16.png)

*图 4：迁移 invoice.js 后的测试工具详情。Result 显示 16 个测试、16 个通过、0 个失败；Raw result 的 `exitCode` 为 0。*

## 实际案例

本次运行在隔离副本中从 12 个基线测试开始，启用 Team 后创建了“共享模块 + report.js”和“invoice.js”两个任务，并把后者声明为依赖前者。根会话依次认领、修改、测试、完成两个任务；两次测试都达到 16 个通过，最后任务板显示两个任务完成，`Edited 4 files` 列出四处变动。

这个案例证明了共享任务板可以承载依赖、CAS revision 与完成状态，也证明了重构后的测试结果与差异范围可复核。它没有验证多成员并行写文件、任务被其他 agent 认领后的所有权变化、失败任务的重新打开，或真实大型仓库的重构风险。示例的重构把重复函数提取为单文件，规模很小；真实项目中还要考虑导出路径、循环依赖、格式化的区域设置、类型声明与包边界。这些都不在本次实测范围内。

公开工具结果与隔离记录见 [dsh403 实测记录](../../../evidence/dsh403-team-refactor.txt)，示例与生成/验证说明见 [ledger-refactor-demo 示例说明](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/03-team-refactor/examples/README.md)。

## 常见问题

### Team 和普通 Subagent 有什么区别？

Team 在 subagent 树之上增加共享任务板与 `team_task_*` 工具，适合把多步工作登记成带依赖和写入范围的任务；普通 Subagent 主要解决独立子任务委派。两者都不创建隔离工作目录，Team 也不提供跨进程写入锁。

### 任务标记完成后，为什么还要运行测试和查看差异？

`complete` 是协调状态更新，不会验证代码。必须由主会话运行完整测试并复核差异；本次两个任务只有在两次测试都达到 16 项通过后才标记完成。任务板是过程记录，不是质量门禁。

### 为什么 `git diff` 里看不到新增的 `src/money.js` 与 `test/money.test.js`？

它们还没有被 `git add`，属于未跟踪文件。`git diff` 只显示已跟踪文件的修改；应同时查看 `git status --short` 或会话的 `Edited files` 卡片。这不是 DSH 漏报，而是 Git 的默认行为。

## 本章小结

- 重构前固定外部行为与测试基线，重构后用完整测试与差异共同验收。
- Team 任务板用依赖与 CAS revision 协调工作，但共享工作树没有自动隔离，`write_scopes` 只是提示。
- 任务完成只表示协调状态；主会话必须保留测试、差异与风险说明的最终责任。
- 本次验证覆盖任务板流程与真实代码迁移，不覆盖多成员并行写入；不要把工具流程验证当作团队效率结论。

## 参考资料

1. [Agent Teams 子系统说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/agent-team.zh.md)
2. [Agent Team 包说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/team/agent-team/README.zh.md)
3. [Agent Team UI 说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-agent-team/README.zh.md)
4. [Agent Team 工具说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/team/tool-agent-team/README.zh.md)
5. [工具目录（中文）](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md)
6. [公开实测记录 dsh403](../../../evidence/dsh403-team-refactor.txt)
7. [本章可运行示例 ledger-refactor-demo](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/03-team-refactor/examples/README.md)

## 章节导航

[← 上一篇：DSH-402 接手陌生仓库，完成可复现的缺陷修复](../02-bugfix-and-regression/) ｜ [返回目录](../../../) ｜ [下一篇：DSH-404 用 Office 技能生成并校验项目周报 →](../04-office-weekly-report/)
