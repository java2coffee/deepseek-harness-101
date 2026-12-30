---
layout: tutorial
title: "DSH-106 · 第一个代码任务：让 DSH 修改、运行并验证"
description: "DeepSeek Harness 101 教程：第一个代码任务：让 DSH 修改、运行并验证"
---

# DSH-106 · 第一个代码任务：让 DSH 修改、运行并验证

> **文章状态：READY**  
> 任务编号：`DSH-106`｜所属模块：模块一 DSH 快速入门｜最后更新：2026-12-28  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

DSH-105 解决了“在哪个目录、用哪种模式工作”。现在要完成第一个代码任务：把一句“帮我实现一下”改写成范围、约束和验收标准都明确的任务，观察 DSH 如何调用文件工具与命令工具，正确回应权限审批，最后用差异和测试结果验收。DSH 会告诉你它做了什么；但“模型说完成”和“代码通过验收”是两件事。

## 学习目标

读完本章，你应当能够：

- 把“修改代码”的目标写成可验证的任务，写清范围、约束和验收标准。
- 观察 DSH 通过文件工具和命令工具推进任务，区分模型说明、工具结果和用户审批。
- 在权限提示出现时判断请求是否必要，知道拒绝的理由和结果会反馈给模型。
- 接受结果前检查最终差异、测试输出和退出状态，不把模型自称完成当作通过。

## 环境及版本说明

| 项目 | 本次记录 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 和临时工作区 |
| 验证状态 | **部分验证**：示例起始测试 3 项失败、实现后 4 项通过均实际执行；默认 `workspace-write` 下用受控测试模型跑通读取、补丁、测试和差异，并用 `node --test; echo "exit=$?"` 显式得到 `exit=0`；另在 `Read Only` 下验证真实沙箱拒绝、升权申请、审批提示与 `Allow once`。模型侧是脚本化受控测试模型，不是真实推理；未验证真实模型、其他平台、更多边界输入、安装依赖、拒绝审批后的完整收敛路径与完整访问权限 |
| 最后验证日期 | 2026-12-28 |

受控测试模型是本机回环上的脚本化 OpenAI Chat Completions 兼容端点，只按预设发出 `read`、`bash`、`apply_patch` 等工具调用，不使用真实推理；截图中的 assistant 文字由脚本产生，工具执行、沙箱、审批、文件修改、测试和差异都由 DSH 实际完成。运行界面中的 `Usage 0 tok` 是因为该端点没有返回 usage，不代表真实 token 消耗。因此本文验证的是 DSH 的流水线和验收方法，不是某个真实模型的编码能力。

## 核心内容

### 把“改代码”写成可验收的任务

一个可执行的任务至少包含三部分：

- **范围**：只修改哪些文件。本章只改 `src/slugify.js` 和 `test/slugify.test.js`，范围之外的文件不应变化。
- **约束**：使用什么、不使用什么。本章要求不引入外部依赖，只使用 Node.js 内置能力，不安装包。
- **验收标准**：怎样算通过。本章要求实现 `slugify(text)` 的约定行为，补充空输入测试，现有测试与新增测试全部通过，测试进程退出码为 0。

把约定写在读者能核对的地方，例如示例的 `README.md` 和 `src/slugify.js` 注释：转小写、把 ASCII 字母或数字以外的字符连续段替换成一个连字符、去掉首尾连字符、清洗后为空就返回空字符串。没有约定，“实现 slugify”就只剩模型自行猜测；没有验收标准，“改完了”也无法判定。

### 工具轨迹：模型说明、工具结果、用户审批是三类信息

DSH 的模型只能通过工具读写文件、运行命令。模型先发出工具调用，工具流水线依次处理调用记录、前置处理（含权限与沙箱检查，必要时进入一次性审批）、实际执行和结果记录，再把工具结果交给模型；模型看不到面向人类的审批界面或审批审计事件，只看到最终工具结果与当前策略。官方流水线说明的顺序是 `tool/call` → `tools/pre-execute`（含权限、沙箱与可能的一次性审批）→ 执行 → `tool/result`。

在 Web UI 中要分清三类信息：

1. **模型说明**是 assistant 文字，例如“先运行测试，确认起始状态”或“4 个测试全部通过”。它表达计划或结论，可能正确，也可能不完整。
2. **工具结果**是 `read` 返回的文件内容、`bash` 的 stdout/stderr 与 `[exit code: N]`、`apply_patch` 的成功或失败信息。这部分由工具实际执行产生，是验收的主要依据。
3. **用户审批**是审批卡片上的决定，例如 `Reject` 或 `Allow once`。它只针对这一次请求；拒绝、取消或没有可用应答者都会让操作以拒绝方式结束，模型随后收到对应的工具结果。

Chat 视图里的 `Completed in 1s` 是折叠的步骤摘要，不是全部证据；展开或切到 **Trajectory** 才能看到工具调用与输出。**Review** 面板则把文件修改显示为差异。

### 权限审批何时出现

Web UI 默认给新会话 `workspace-write` 文件策略和 `ask` 审批策略，界面上的权限名是 **Workspace Write**。官方说明和本次实测都表明：工作区内的文件修改与命令通常直接执行，**不会为每次编辑弹出确认**。本次默认运行读了四个文件、修改两个文件、运行四次命令，结束时为 7 步；界面按步骤计数，四个 `read` 合并在一个步骤里。整个运行没有出现审批提示。

需要审批的典型情况是权限不够。例如把会话切到 **Read Only** 后，首次 `apply_patch` 会被沙箱拒绝，工具结果包含 `[sandbox: file access denied under read-only mode]` 和升权提示。模型若要在当前轮次继续，必须用 `sandbox_permissions` 申请更宽的模式并给出理由；这次申请会显示为审批卡片。批准覆盖这一次精确重试；若再次重试、更换命令或进行下一次修改，需要重新申请。更宽的模式还意味着更大的文件访问范围，应在读清工具、目标和理由后再决定；与任务无关的操作不需要批准。

审批策略只有一次性结果，没有“永远允许”的规则。用户拒绝或请求被取消时，模型收到的是拒绝结果而不是成功输出；没有可用应答者时也会按失败关闭。拒绝本身是反馈的一部分，模型可以据此改用更窄的权限或不同的命令，而不是假装操作已经完成。

### 验收：差异、测试输出与退出状态

验收至少看三件事：

- **差异范围**：只改了该改的文件，改动内容与约定一致。本次最终统计为 `Edited 2 files`、`+8 -1`：`src/slugify.js` 为 `+4 -1`，`test/slugify.test.js` 为 `+4 -0`。
- **测试输出**：`node --test` 的输出为 `tests 4`、`pass 4`、`fail 0`，没有跳过或待办项。
- **退出状态与命令上下文**：默认运行最后一条命令 `node --test; echo "exit=$?"` 的实际输出为 `tests 4`、`pass 4`、`fail 0` 与 `exit=0`；`git diff --stat` 显示两个文件、8 行新增、1 行删除；没有引入依赖文件。

测试失败时，先读失败信息和错误位置，再决定修改什么；不要因为 assistant 说“应该没问题”就跳到结论。`bash` 把非零退出码作为工具结果返回（模型看到 `[exit code: 1]`），这表示命令失败，不是工具故障。只有实际结果、差异和验收标准逐项对上，才可以接受完成。

## 操作步骤

### 前置条件

- 已完成 DSH-105，能添加工作区、新建会话并选择 Standard mode。
- 本机有可用的 Node.js；本次验证版本为 `v26.14.0`。
- 有本章 [examples 目录](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/01-quick-start/06-first-code-task/examples/README.md) 中的最小项目。不要直接在教程仓库里运行任务，先复制到独立工作区。

### 1. 准备独立工作区

在教程仓库根目录进入本章目录，把示例复制到一个与教程仓库分离的目录，例如 `$HOME/DSH/demo-workspace`，并在副本中初始化 Git：

```sh
cd chapters/01-quick-start/06-first-code-task
mkdir -p "$HOME/DSH/demo-workspace"
cp -R examples/. "$HOME/DSH/demo-workspace/"
cd "$HOME/DSH/demo-workspace"
git init
git add .
git commit -m "chore: add failing slugify exercise"
```

起始仓库只有 `package.json`、`src/slugify.js`、`test/slugify.test.js` 和说明文件。先运行一次基线：

```bash
node --test
```

本次实际结果是 3 个测试全部失败，退出码 1，失败原因是 `Error: slugify() is not implemented`。这个失败是练习的预期起点：实现尚未完成，不是环境坏了。在另一个临时副本中应用参考实现并补充空输入测试后，`node --test` 输出 `tests 4`、`pass 4`、`fail 0`，退出码 0。

### 2. 启动 DSH 并发送任务

启动 DSH Web UI，进入 **Standard mode**，确认权限为 **Workspace Write**（这是默认值），在新的工作区会话中发送：

> 请在当前工作区完成这个任务：实现 `src/slugify.js` 里的 `slugify(text)`，补充空输入的测试，运行现有测试并确认通过。不要引入外部依赖，只修改必要的文件。

任务点明实现文件与“只修改必要的文件”的约束；“补充空输入的测试”确定测试文件，实际改动因此集中在两个文件。其余约束与验收标准也在同一段文字中。如果使用 Read Only 权限，先考虑是否真的需要更宽权限；本章的审批演练刻意从 Read Only 开始，见下一步。

### 3. 读工具轨迹

在 Chat 视图点击 `Completed in 1s` 展开步骤，或切到 **Trajectory** 查看每次工具调用及其输出。本次默认运行的实际顺序是：

1. `read README.md`、`read package.json`、`read src/slugify.js`、`read test/slugify.test.js`。
2. `bash` 运行 `node --test`，返回退出码 1，3 个测试失败。
3. `apply_patch` 修改 `src/slugify.js` 与 `test/slugify.test.js`，返回成功信息。
4. 再运行 `node --test`，4 个测试全部通过。
5. 运行 `git diff --stat && git diff`，统计为 2 个文件、8 行新增、1 行删除。
6. 运行 `node --test; echo "exit=$?"`，4 个测试通过并显式打印 `exit=0`。

模型在各次测试之间说了什么并不重要，重要的是调用、参数、退出码与输出。图 3 展示的是 Trajectory，保留了读取、失败、补丁、通过、差异命令和退出码确认的实际记录。

### 4. 在审批出现时作出决定

默认 Workspace Write 运行没有出现审批。为了验证审批流程，本次另起隔离实例，先把会话权限切到 **Read Only**，再发送同一个任务。受控测试模型第一次 `apply_patch` 收到沙箱拒绝和升权提示，随后请求 `sandbox_permissions: workspace-write`，并说明需要修改两个文件。Web UI 显示：

> Allow this operation with workspace-write permissions: 需要在当前工作区内修改 src/slugify.js 和 test/slugify.test.js 以完成任务。

卡片底部是 `Reject` 与 `Allow once`。本次点击 `Allow once` 后，补丁实际执行，后续测试 4 项全部通过；最终差异与默认运行一致。按官方审批语义，若选择 `Reject`，模型会收到拒绝结果，修改不会发生；本轮实测的是 `Allow once` 路径，没有验证拒绝后的完整收敛过程。审批只影响本次调用，不能把它理解为永久放宽权限。

### 5. 验收最终差异与测试

回到 Chat 视图，点击 `Edited 2 files` 的汇总卡片打开 **Review** 面板，查看每个文件的差异。本次 `src/slugify.js` 的差异是把抛出的未实现错误替换为清洗逻辑：转小写、把 ASCII 字母或数字以外的字符连续段替换为连字符、去掉首尾连字符。`test/slugify.test.js` 增加了 `slugify("")` 返回空字符串的测试。

再确认测试输出和退出码。默认运行的最后一次测试为 `tests 4`、`pass 4`、`fail 0`，并用 `node --test; echo "exit=$?"` 显式打印 `exit=0`；`git diff --stat` 为 `2 files changed, 8 insertions(+), 1 deletion(-)`。这些结果与验收标准逐项对应，才接受任务完成。

### 常见失败与清理

| 现象 | 处理 |
| --- | --- |
| 测试仍失败 | 读失败信息和堆栈，确认是实现错误、测试错误还是命令/环境问题；修复后重新运行，不以模型说明替代结果。 |
| 补丁因上下文不匹配被拒绝 | 工具会报告不匹配的 hunk，预检失败时不会修改文件；重新读取目标文件，修正上下文后重试。 |
| 审批被拒绝 | 模型收到拒绝结果，操作没有执行。确认是否真的需要更宽权限；能缩小范围就缩小，然后重新提出请求。 |
| `bash` 输出了非零退出码 | 这是工具结果中的失败信号，先读输出定位，不要当成工具异常跳过。 |
| 想清理练习 | 关闭 DSH 后删除临时 `demo-workspace`；本练习没有外部依赖，无需 `npm install`。 |

## 技术图表

![Read Only 会话中的真实审批提示](imges/01-first-task-approval.png)

*图 1（局部截图）：在 Read Only 权限下，第一次 `apply_patch` 被沙箱拒绝；受控测试模型按工具返回的升权提示申请 `workspace-write`，Web UI 显示真实审批卡片。该图来自单独的权限演练；审批卡取代了输入区，画面没有显示权限标签，Read Only 设置记录在公开证据中。*

![最终差异的 Review 面板](imges/02-first-task-diff.png)

*图 2（局部截图）：默认 Workspace Write 运行的 Review 面板，显示 `src/slugify.js` 的差异。长行在面板中被截断；`Edited 2 files` 与 `+8 -1` 的汇总在 Chat 视图，测试文件的 4 行新增见公开证据记录。*

![工具轨迹中的失败测试、补丁、通过测试与差异命令](imges/03-first-task-trace.png)

*图 3（局部截图）：默认运行的 Trajectory。受控测试模型读取四个文件，先运行测试得到 3 个失败，再 `apply_patch`，随后 `node --test` 得到 4 个通过，执行 `git diff --stat && git diff`，最后用 `node --test; echo "exit=$?"` 显式得到 `exit=0`。完整运行记录显示 `1 turns 7 steps`，无审批提示；本图未包含状态栏。画面右侧会截断长结果，完整输出见公开证据。*

## 实际案例

**输入。** 受控测试模型收到的任务是：实现 `src/slugify.js` 的 `slugify(text)`，补充空输入测试，运行现有测试并确认通过，不引入外部依赖，只修改必要的文件。起始状态为 3 个失败测试。

**默认权限流程。** 会话使用 Standard mode 和 Workspace Write。模型先读取 `README.md`、`package.json`、`src/slugify.js`、`test/slugify.test.js`，然后运行 `node --test`。第一次测试退出码为 1，3 个测试都报 `Error: slugify() is not implemented`。随后模型调用 `apply_patch`，工具返回两个文件已更新。第二次运行 `node --test` 得到 `tests 4`、`pass 4`、`fail 0`；`git diff --stat` 显示 `2 files changed, 8 insertions(+), 1 deletion(-)`；最后 `node --test; echo "exit=$?"` 显式打印 `exit=0`。整个运行 7 步，没有审批提示。

**权限演练。** 另一个隔离实例把会话切到 Read Only 后重复同一任务。第一次补丁被拒绝并返回升权提示；模型申请 `workspace-write`，界面出现审批卡片。本次批准一次后补丁执行成功，后续测试与差异和默认运行一致。若审批被拒绝，操作不会执行。

**可核对结果与限制。** 示例的起始测试与实现后的测试都由 Node.js `v26.14.0` 实际运行；参考实现只在临时副本中独立验证，补充空输入测试后同样为 4 项通过。模型回答是受控脚本，不能据此判断真实模型的编码质量或是否会正确重试；也没有验证其他平台、更多边界输入、安装依赖、拒绝审批后的完整收敛路径和完整访问权限。完整记录见 [dsh106-first-code-task.txt](../../../evidence/dsh106-first-code-task.txt)。

## 本章小结

- 任务要写清范围、约束和验收标准；`slugify` 的例子把约定放在示例说明和源码注释中，便于逐项核对。
- 模型说明、工具结果和用户审批是三回事。`Completed` 是折叠摘要，Trajectory 才保留实际调用、输出和退出码。
- 默认 Workspace Write 下，工作区内的修改和测试通常直接执行；权限不足时才会出现升权审批。批准只对本次调用生效，拒绝也会反馈给模型。
- 验收看差异范围、测试输出和退出状态。模型说“完成了”不等于通过；只有实际结果与验收标准一致才能接受。

## 参考资料

以下官方资料均固定到本次核验的 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-28。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`；本机 `dsh --version` 为 `0.4.0-rc.1`，Node.js 为 `v26.14.0`。
2. 工具清单：[docs/tool-catalog.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md) 中的 `read`、`write`、`edit`、`apply_patch` 与 `bash`。
3. 工具流水线：[docs/tool-execution-pipeline.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-execution-pipeline.zh.md)，说明 `tool/call`、`tools/pre-execute`、审批、执行、文件系统守卫与 `tool/result` 的顺序。
4. 文件工具：[packages/fs/tool-fs/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/fs/tool-fs/README.zh.md)，说明工具参数、观察与版本策略、补丁语法和失败信息。
5. 命令工具：[packages/shell/tool-bash/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/shell/tool-bash/README.zh.md)，说明退出码、超时、后台任务与沙箱升权。
6. 审批与权限：[packages/interaction/user-approval/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/interaction/user-approval/README.zh.md)、[docs/subsystems/approval.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/approval.zh.md)、[docs/subsystems/permission-presets.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/permission-presets.zh.md) 与 [docs/subsystems/sandbox.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/sandbox.zh.md)。
7. 沙箱文件与命令：[packages/fs/fs-sandbox/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/fs/fs-sandbox/README.zh.md) 与 [packages/shell/bash-sandbox/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/shell/bash-sandbox/README.zh.md)。
8. Web UI 使用指南：[docs/user/guide/index.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/index.zh.md) 的“运行任务”与权限审批。
9. 本文示例与实测记录：[示例说明](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/01-quick-start/06-first-code-task/examples/README.md)、[dsh106-first-code-task.txt](../../../evidence/dsh106-first-code-task.txt)。

## 章节导航

[← 上一篇](../05-workspace-and-modes/) ｜ [返回目录](../../../) ｜ [下一篇 →](../../02-core/01-files-and-code-context/)
