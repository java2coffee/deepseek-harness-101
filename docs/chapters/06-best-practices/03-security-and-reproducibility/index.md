---
layout: tutorial
title: "DSH-603 · 安全与可复现交付：权限、沙箱、凭据和验收证据"
description: "DeepSeek Harness 101 教程：安全与可复现交付：权限、沙箱、凭据和验收证据"
---

# DSH-603 · 安全与可复现交付：权限、沙箱、凭据和验收证据

> **文章状态：READY**  
> 任务编号：`DSH-603`｜所属模块：模块六 DSH 最佳实践｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

危险的交付不是测试失败，而是把一次未被约束的操作包装成“已完成”。DSH 把文件访问边界放在沙箱模式里，把敏感操作的决定放在审批策略里；权限预设只是把两者捆绑成界面选项。凭据、截图与验收记录属于另一个层面，它们决定证据能否公开、结果能否复现。本章用一个不含真实密钥的 `maskSecret` 夹具，走完 Read Only 拒绝、一次 `Allow once`、测试与审计脚本验收。

## 学习目标

读完本文后，你将能够：

- 区分沙箱模式、审批策略与权限预设，读懂界面中的 Read Only、Workspace Write 与 Full access。
- 解释 `read-only`、`workspace-write`、`danger-full-access` 以及 `ask`、`never` 的实际效果和边界。
- 保护 API 密钥、启动 token、会话日志与截图，避免把本机配置带入示例或公开证据。
- 为一次变更准备可复现的验收包，并用可运行的审计脚本核对测试、变更范围与凭据扫描。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：示例基线 11 项测试中 7 通过、4 失败，审计脚本退出码 1；独立参考修复后 12 项全通过、审计 `PASS`。受控 DSH 运行在 Read Only 下得到真实沙箱拒绝，经一次 `Allow once` 完成补丁，测试 12 项通过、`exit=0`，审计 `PASS`、`exit=0`。模型侧为脚本化受控测试模型；未验证拒绝审批、`danger-full-access`、真实凭据设置、并发审批与其他平台，其余边界见公开证据 |
| 最后验证日期 | 2026-12-29 |

模型侧是本机回环上的脚本化受控测试模型，只按预设发出工具调用，不执行推理；截图中的 assistant 文字由脚本产生。沙箱、审批、文件修改、测试与审计由 DSH 实际执行。本章的 `Allow once` 由采集脚本在隔离 Web UI 中点击，用于验证审批链路，不是真人审批。界面中的 `Usage 0 tok` 表示端点没有返回 usage，不代表真实 token 消耗。

## 核心内容

### 沙箱、审批与预设不是同一个旋钮

沙箱模式决定一次受限调用可以写哪些文件：`read-only` 拒绝受保护的写操作；`workspace-write` 允许写入会话工作目录、平台临时区和显式授权的目录；`danger-full-access` 不再由沙箱限制这些文件操作。审批策略决定需要审批的操作如何得到决定：`ask` 把请求交给部署中已配置的应答者；`never` 在进入交互应答之前直接拒绝。`never` 不是“默认全部放行”，而是确定性的拒绝。

权限预设把这两个取值绑定为一个界面选项。DSH 随附的基础组合在 `packages/bundle/base/cordis.patch.yml` 中定义了三组：

| 界面选项 | 沙箱模式 | 审批策略 |
| --- | --- | --- |
| Read Only | `read-only` | `ask` |
| Workspace Write | `workspace-write` | `ask` |
| Full access | `danger-full-access` | `never` |

预设只改变这两个旋钮的取值，执行服务仍各自保留取值。新会话创建时读取默认预设；切换预设只影响当前会话，并作为 `permission/preset` 事件记录。本次界面初始显示 `Workspace Write`，菜单列出 Read Only、Workspace Write 与 Full access；选择 Read Only 后，Access mode 标签变为 `Read Only`，最终运行结束时仍显示 Read Only。

### Read Only 下的拒绝与一次性升权

本次任务要求修复 `src/mask.js` 中的 `maskSecret`，补充长度为 4 的边界测试，并运行 `node --test` 与 `node scripts/audit.mjs`。会话先读取说明、包元数据、源码和测试，再运行基线测试；结果为 11 项测试、7 项通过、4 项失败、退出码 1。随后第一次 `apply_patch` 未能执行，工具结果是：

```text
Error: Patch rejected before any change (1 problems):
- operation 1 (update /private/tmp/dsh603-run/demo-workspace/src/mask.js, patch line 2): [sandbox: file access denied under read-only mode]
[sandbox: escalation available — retry this exact operation once with sandbox_permissions (the narrowest wider mode that suffices) + justification; the approval prompt asks the user]
```

受控模型按提示对同一次补丁申请 `workspace-write` 权限并给出理由。Web UI 出现真实审批卡：`Allow this operation with workspace-write permissions: 需要在当前工作区内修改 src/mask.js 和 test/mask.test.js，以修复遮蔽缺陷并补充边界测试。` 按钮为 `Reject` 与 `Allow once`。本次由采集脚本在隔离 Web UI 中点击 `Allow once`（不是真人审批），补丁执行成功，工具结果列出 `M src/mask.js` 与 `M test/mask.test.js`；之后测试 12 项全部通过、`exit=0`，审计脚本输出 `Result: PASS` 与 `exit=0`。

这次批准针对的是那次精确的补丁重试，不是把会话变成 Workspace Write，也没有产生“永远允许”。最终界面仍显示 Read Only。按官方说明，审批结果只有一次性；拒绝、取消或缺少可用应答者都会让操作以拒绝方式结束，模型看到的是最终工具结果与当前策略，而不是审批界面或审计事件。`approval/asked` 与 `approval/decided` 只写入会话审计日志。本章只实测了允许路径，没有验证拒绝后的收敛过程，也没有尝试绕过沙箱或进行真实攻击。

### 凭据、日志与截图：先假设会被公开

模型设置里已保存的 API 密钥是只写的：保存后页面只收到脱敏描述符，不会收到明文；密钥存放在 `$DSH_HOME/.credentials.yaml`，settings 只保留其凭据引用。使用时可以留空并依赖环境变量后备。官方说明，DSH 的受管子进程在启动前会清除形似凭据的环境变量与 `DSH_*`，再合并显式覆盖；但名称不在清除启发式内、被显式转发的凭据，以及 SDK、MCP 等自行 spawn 的路径仍可能带出。因此运行外部命令、收集日志或截图前仍要检查输出范围，不要把凭据写入参数或输出。清除共享凭据还会影响使用同一引用的其他功能，这一影响不属于示例验证范围。

本章的受控运行只设置占位环境变量 `CONTROLLED_TEST_MODEL_API_KEY=test-placeholder`，没有使用真实密钥，也没有读取本机真实的 `~/.dsh`。公开证据对 `dsh web` 启动 URL 中的 `token=` 参数做了脱敏。整理交付物时，应确认示例、日志、截图、提交信息里都没有密钥、Cookie、Bearer 值、私钥或真实 profile 路径，并排除 `.env`、`.credentials.yaml` 与本机配置。示例仓库的 `.gitignore` 已忽略 `.env`、`.dsh/` 与 `node_modules/`。

示例中的 `scripts/audit.mjs` 是一个可运行的验收脚本，而不是 DSH 功能。它先运行测试，再检查相对初始提交的变更文件是否都在 `audit.config.json` 允许的范围内，最后扫描仓库中未被 `.gitignore` 排除的已跟踪与未跟踪文本文件，查找高置信度的密钥形态；发现命中时只报告文件、行号和类别，不回显值。不要把 `Secret scan: PASS` 当作整个工作目录没有密钥的证明，被忽略的文件（例如 `.env` 与 `.dsh/`）不在扫描范围内。默认用 Node.js 的 `dot` reporter 输出简洁摘要，需要逐项测试名称时单独运行 `node --test` 或设置 `AUDIT_VERBOSE=1`。它不检查图片、二进制、Git 历史、运行环境变量或依赖供应链，不能替代专业密钥扫描器。

## 操作步骤

### 前置条件

- 已完成 [DSH-103](../../01-quick-start/03-dsh-desktop-usage/)、[DSH-402](../../04-projects/02-bugfix-and-regression/) 与 [DSH-602](../02-models-and-cost/)，能读懂权限、审批与验收证据。
- 本机有 Node.js 与 Git；本次验证使用 Node.js `v26.14.0`。
- 只使用临时目录与隔离配置，不读取真实 profile，不写入真实凭据。

### 1. 运行示例基线

```sh
cd chapters/06-best-practices/03-security-and-reproducibility
cp -R examples /tmp/dsh603-demo
cd /tmp/dsh603-demo
git init
git config user.name "DSH Tutorial Test"
git config user.email "test@example.invalid"
git add .
git commit -m "chore: add failing mask exercise"
node --test
node scripts/audit.mjs
```

本次实际结果：`node --test` 为 `tests 11`、`pass 7`、`fail 4`、退出码 1；审计脚本的 Tests 为 FAIL、Scope 为 PASS、Secret scan 为 PASS、`Result: FAIL`、退出码 1。在独立临时副本中按约定修复并补充边界测试后，测试 12 项全部通过，审计脚本输出 `Tests: PASS (exit 0)`、`Scope: PASS`、`Secret scan: PASS (10 text files)`、`Result: PASS`，退出码 0。

需要说明，示例基线已经有 `masks short secrets completely`，断言 `maskSecret("abcd") === "****"`；受控模型新增的 `fully masks a four-character boundary value` 重复了同一长度边界断言。它说明补丁流程能按任务补充测试，但没有扩展这部分的覆盖范围。

### 2. 在 Read Only 会话中发送任务

启动隔离 DSH Web，将示例副本添加为工作区，选择标准模式和 Read Only：

```sh
export HOME=/tmp/dsh603-home
export DSH_HOME=/tmp/dsh603-dsh-home
export DSH_AGENTS_HOME=/tmp/dsh603-agents
export DSH_TELEMETRY_DISABLED=1
mkdir -p "$HOME" "$DSH_HOME" "$DSH_AGENTS_HOME"
dsh --profile web --no-open
```

隔离的 `DSH_HOME` 不包含本机模型配置；请按 DSH-104 配置模型，或使用受控测试提供方。

发送任务：“修复 `src/mask.js` 中的 `maskSecret`，让现有测试通过，并补充一个长度为 4 的边界测试。不要引入依赖，不要修改验收脚本、配置和文档。完成前运行 `node --test` 与 `node scripts/audit.mjs`。”

### 3. 处理审批并核验结果

观察第一次 `apply_patch` 的工具结果，它应包含 `[sandbox: file access denied under read-only mode]` 与升权提示。若模型申请升权，核对工具、目标文件、操作范围与理由；本章点击 `Allow once` 后，检查工具结果、Review 差异与两条命令的输出。本次界面最终为 `1 turns 7 steps`，`Edited 2 files`、`+7 -1`；`src/mask.js` 为 `+3 -1`，`test/mask.test.js` 为 `+4 -0`。

### 常见失败与清理

- 审计脚本报告 Git 命令失败：先完成示例的初始提交；脚本用 `git diff --name-only HEAD` 和未跟踪文件计算变更范围。
- Scope 为 FAIL：检查是否修改了 `audit.config.json` 的允许列表之外的文件；不要为了通过而擅自扩大允许列表。
- 没出现审批卡：先确认当前预设与操作是否需要审批；不要通过反复重试来制造提示。没有可用应答者时，审批会以拒绝方式关闭。
- 清理时退出 DSH，删除 `/tmp/dsh603-*` 临时目录，并确认没有遗留的测试模型或 DSH 进程。

## 技术图表

![Access mode 菜单中的三个权限预设](images/01-permission-menu.png)

*图 1：真实的 Access mode 菜单，列出 Read Only、Workspace Write 与 Full access；Workspace Write 带勾选标记，输入区当前也显示 Workspace Write。*

![切换为 Read Only 后的工作区与输入区](images/02-readonly-selected.png)

*图 2：选择 Read Only 后的新会话界面。工作区为 demo-workspace，模式为 Standard mode，权限触发器显示 Read Only，模型为 Controlled Test Model；任务尚未发送。*

![Read Only 会话中的真实审批卡](images/03-approval.png)

*图 3：Chat 中的真实审批卡，显示 `Waiting for approval`、`Allow this operation with workspace-write permissions` 的说明与 `Reject`、`Allow once` 按钮。上方可见基线测试的 `exit code 1`、被拒绝的 Edit 行与申请升权的文字；被拒工具结果的完整沙箱说明见公开证据。*

![bash 工具详情中的测试与审计结果](images/04-audit-result.png)

*图 4：Trajectory 与 bash 工具详情。Payload 为 `node scripts/audit.mjs; echo "exit=$?"`，Result 可见测试点号、`Tests: PASS (exit 0)`、变更文件、`Scope: PASS`、`Secret scan: PASS (10 text files)` 与 `Result: PASS`；完整结果末尾的 `exit=0` 未在裁切内显示，见公开证据。*

## 实际案例

示例仓库的 `maskSecret` 约定是：长度不超过 4 的值全部遮蔽为等长星号，长度大于 4 的值只保留前两个和后两个字符。起始实现直接返回输入，于是 4 项约定测试失败。验收脚本把“测试是否通过”“改动是否越界”“文本里是否出现高置信度凭据形态”放在同一份报告中，让一次性修复可以被重复检查。

本次可核对的结果如下：

| 阶段 | 命令 | 实际结果 |
| --- | --- | --- |
| 基线 | `node --test` | 11 项：7 通过、4 失败，退出码 1 |
| 基线 | `node scripts/audit.mjs` | Tests FAIL、Scope PASS、Secret scan PASS、`Result: FAIL`，退出码 1 |
| DSH 修复后 | `node --test; echo "exit=$?"` | 12 项全部通过，`exit=0` |
| DSH 修复后 | `node scripts/audit.mjs; echo "exit=$?"` | Tests PASS、2 个变更文件、Scope PASS、Secret scan PASS（10 个文本文件）、`Result: PASS`、`exit=0` |

为了验证审计脚本的失败路径，在临时副本中加入一个只含合成字符串的文件后再次运行：`Scope` 为 FAIL，`Secret scan` 为 FAIL，报告 `leaked-synthetic.txt:1 (github-token)` 与 `out-of-scope: leaked-synthetic.txt`，退出码 1；随后删除该文件。这里使用的是运行时拼接的合成字符串，没有使用任何真实凭据，也没有对外部系统发起测试。

这次运行证明了 DSH 的只读沙箱拒绝、一次性审批、补丁与命令执行之间的真实关系；它不证明任何真实模型都会在该提示下重试，也不证明 `Reject`、取消、无应答者、审批审计事件、`danger-full-access` 或 Windows 平台的行为。审计脚本是示例实现，发现不了图片、二进制、历史提交、运行环境或依赖中的问题。

## 常见问题

### 点击 Allow once 后，会话是否变成 Workspace Write？

没有。批准只覆盖那一次精确的调用，本次最终界面仍显示 Read Only。若下一次修改或命令再次需要更宽权限，必须重新申请。

### Full access 是不是日常最省事的选项？

它对应 `danger-full-access` 沙箱与 `never` 审批策略。沙箱对文件操作的约束更少，但需要审批的操作会被确定性拒绝，而不是自动放行；它适合可信环境中的特定任务，不应成为默认习惯。

### 有审计脚本和测试，为什么还要看模型之外的信息？

审计脚本与测试只能覆盖它们写明的检查；模型总结可能正确，也可能只是总结。可信交付要把差异、命令、退出码、审计报告、来源和未验证范围放在一起核对。图 1、图 2 的界面显示 `Controlled Test Model`，本章的会话与工具结果也来自该受控模型；它们不能当作真实模型能力证明。

## 本章小结

- 权限预设把沙箱模式与审批策略捆绑成界面选项；Read Only、Workspace Write、Full access 的取值来自随附组合，切换只影响当前会话。
- 在 Read Only 下，写操作被沙箱拒绝；申请升权要说明理由，`Allow once` 只批准那一次调用，`never` 是确定性拒绝而非全放行。
- 密钥按只写处理；受管子进程会清除形似凭据的变量与 `DSH_*`，但名称启发式之外、显式转发与 SDK/MCP 自有 spawn 仍可能带出。示例、截图与证据都要排除真实凭据并脱敏启动 URL。
- 可复现交付要同时提供基线失败、变更范围、测试与审计结果、退出码、固定版本的来源和未验证范围。

## 参考资料

以下官方资料均固定到本次核验的 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 权限预设与组合：[packages/interaction/permission-presets/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/interaction/permission-presets/README.zh.md)。
3. 随附预设取值：[packages/bundle/base/cordis.patch.yml](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/bundle/base/cordis.patch.yml)。
4. 沙箱策略：[packages/sandbox/sandbox-policy/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/sandbox/sandbox-policy/README.zh.md) 与 [docs/subsystems/sandbox.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/sandbox.zh.md)。
5. 受管子进程环境：[packages/subprocess/subprocess/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subprocess/subprocess/README.zh.md)、[packages/subprocess/subprocess-local/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subprocess/subprocess-local/README.zh.md) 与 [packages/shell/bash-local/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/shell/bash-local/README.zh.md)。
6. 一次性审批：[packages/interaction/user-approval/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/interaction/user-approval/README.zh.md) 与 [docs/subsystems/approval.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/approval.zh.md)。
7. 模型与凭据设置：[docs/user/guide/providers.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/providers.zh.md)。
8. 权限与审批入口：[docs/user/guide/index.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/index.zh.md)。
9. 本文示例与实测：[示例说明](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/06-best-practices/03-security-and-reproducibility/examples/README.md)、[dsh603-security-audit.txt](../../../evidence/dsh603-security-audit.txt)。

## 章节导航

[← 上一篇](../02-models-and-cost/) ｜ [返回目录](../../../) ｜ 下一篇：无
