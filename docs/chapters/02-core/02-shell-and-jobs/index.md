---
layout: tutorial
title: "DSH-202 · 命令执行与后台任务：Bash、job_* 与终端工具"
description: "DeepSeek Harness 101 教程：命令执行与后台任务：Bash、job_* 与终端工具"
---

# DSH-202 · 命令执行与后台任务：Bash、job_* 与终端工具

> **文章状态：READY**  
> 任务编号：`DSH-202`｜所属模块：模块二 DSH 核心功能｜最后更新：2026-12-28  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

`bash` 让 DSH 真正运行测试、构建或脚本；`job_*` 则让耗时命令在后台继续，并能被观察和停止。本章用一个每秒打印进度的心跳脚本，验证从启动、读取进度到终止的完整路径，同时厘清可选终端工具与普通 Job 的区别。

## 学习目标

读完本章，你应当能够：

- 区分一次性 `bash` 调用、后台 Job 与实验性 `terminal_*` 三种能力。
- 会用 `run_in_background` 启动长任务，用 `job_list`、`job_output`、`job_kill` 观察并终止它。
- 知道 `job_kill` 返回取消请求不等于任务已停止，需用后续状态和剩余输出确认。
- 用退出状态、任务状态与资源清理结果验收命令任务，不依赖“看起来在运行”或模型自述。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：示例 2 个测试通过，心跳脚本可被 SIGTERM 停止；受控运行实际完成前台测试、后台启动、`job_list`、`job_output`（等待 2500 ms 后仍在运行）、`job_kill`，并通过后续 `job_output` 与 `job_list` 确认 `killed`。未验证 `terminal_*`、Windows PowerShell、超时晋升、完成通知、非零退出显示、输出截断与权限升级；其余边界见公开证据。模型侧为脚本化受控测试模型 |
| 最后验证日期 | 2026-12-28 |

受控测试模型只按脚本发出 `bash`、`job_list`、`job_output`、`job_kill` 等调用，不执行推理；助手文字是脚本内容，但命令、Job 状态和输出由 DSH 实际处理。界面里的 `Usage 0 tok` 是因为端点未返回 usage。

## 核心内容

### 一次命令：前台 bash

`bash` 以 `bash -c <command>` 运行命令，返回合并后的输出。**每次调用都是全新 shell**，工作目录、变量和函数不会保留；需要换目录时传 `workdir`，不要依赖在命令里 `cd` 后继续影响下一次调用。官方说明，非零退出码以 `[exit code: N]` 报给模型解读，而不是把整个工具调用当成基础设施故障。

前台命令适合短测试和需要立即拿到结果的步骤。本次先运行 `node --test`，看到 2 个测试通过、`pass 2`、`fail 0`，退出码 0；这个结果与后面持续运行的心跳脚本是两种不同形态的任务。

### 后台 Job：先拿标识，再看状态

传入 `run_in_background: true` 时，工具会立即返回 job id，而命令继续执行。本次启动 `node heartbeat.js demo` 后返回：

```text
started background job bash-7929dab0262442d3
```

`job_list()` 每行返回 `<id> [<kind>] <status> — <label>`。本次第一次列出一个 `[bash] running — node heartbeat.js demo`。`job_output(job_id, wait?, timeout_ms?)` 读取输出：非阻塞读取只取尚未消费的部分；`wait: true` 会在任务结算、超时或用户中途引导时返回，每个响应以 `[status: ...]` 结尾。等待超时不会杀死任务，脚本仍继续运行，之后还可以读取。

本次 `job_output` 等待 2500 ms，返回：

```text
demo started pid=58963
demo tick=1
demo tick=2
[status: running]
```

这证明任务真实在运行，但**不能证明命令最终会成功**。要判断结束方式，必须继续观察结算后的状态或完整输出。

### 停止 Job：请求取消与确认结果

`job_kill(job_id, reason?)` 立即请求取消；任务在真正停止后才以 `killed` 结算。本次调用返回：

```text
requested cancellation of job bash-7929dab0262442d3
```

这只是请求已被接受。随后再执行 `job_output`，才看到心跳脚本收到 SIGTERM 并输出停止行：

```text
demo stopping on SIGTERM
[status: killed, killed before exit; 教学演示已观察完毕]
```

最后 `job_list()` 返回 `[bash] killed — node heartbeat.js demo`。如果脚本忽略信号或正在清理，停止确认可能不会立刻出现；此时应继续读取或核查残留进程，不能仅凭 `job_kill` 就宣布清理完成。

### Job 是运行时能力，terminal_* 是另一条可选路径

后台支持需要当前组合挂载 Job 运行时与 `dsh-tool-jobs`。本次模型工具列表里有 `bash` 和 `job_*`，没有 `terminal_*`。官方把 `terminal_open`、`terminal_send`、`terminal_read`、`terminal_signal`、`terminal_close` 等放在实验性的 `tool-terminal` 与终端面板组合中，用于需要持续会话或交互式输入的场景，不等同于一次 `bash`，也不应当用本章的 Job 结果代替终端能力验证。

## 操作步骤

### 前置条件

- 已完成 [DSH-106](../../01-quick-start/06-first-code-task/)，知道如何查看工具结果与 Trajectory。
- 使用本章 [examples 目录](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/02-core/02-shell-and-jobs/examples/README.md) 中的示例，复制到独立工作区；验证环境为 Node.js `v26.14.0`。
- 启动长任务前确认命令会定期输出、能响应停止信号，并知道如何在测试后清理。

### 1. 准备并本地运行

```sh
cd chapters/02-core/02-shell-and-jobs
mkdir -p "$HOME/DSH/dsh-202-demo"
cp -R examples/. "$HOME/DSH/dsh-202-demo/"
cd "$HOME/DSH/dsh-202-demo"
node --test
node heartbeat.js demo
```

`node --test` 应显示 2 个测试通过。`node heartbeat.js demo` 会持续打印 `demo tick=...`；按 `Ctrl+C` 会输出 `demo stopping on SIGINT` 并退出。本次独立验证向它发送 SIGTERM，得到 `demo stopping on SIGTERM`，退出码 0。

### 2. 让 DSH 先跑前台，再启动后台

在 Standard mode 会话中发送：

```text
请先运行一次短测试，再启动 heartbeat 脚本作为后台任务，
查看任务列表和运行中的进度输出，然后停止该任务并确认停止后的状态。
不要修改文件。
```

观察 Trajectory。受控模型实际执行的顺序是：`bash node --test` → `bash` 带 `run_in_background: true` 启动心跳 → `job_list` → `job_output` 等待 2500 ms → `job_kill` → 再次 `job_output` → 再次 `job_list`。

### 3. 阅读 Session 面板

本次 Session panel 出现 `Background jobs 1`，并显示任务标签 `Start the heartbeat progress script`。面板帮助确认任务确实被注册，但最终是否停止仍要看工具结果中的 `[status: killed]` 与 `job_list` 的 `killed`。

### 4. 验证清理

停止后检查进程，确认 heartbeat 不再运行。本次 Job 已结算为 `killed`，但没有单独记录心跳进程检查；结束时应自行用 `pgrep -fl heartbeat` 等命令核对。隔离实例关闭后也没有遗留的受控模型或 DSH 进程。不要用 `job_kill` 已返回、终端里看不到输出等单一现象代替进程与状态的核对。

## 技术原理

以下机制按官方文档与本次观察说明；未逐项实测的项见验证状态与公开证据。`bash` 读取 Session 当前工作目录，新增 `workdir` 只覆盖本次调用，不改变会话目录。组合中有 Job 注册表时，本地命令从启动起就被登记：前台命令在超时前保持附着，超时后可按配置晋升为后台 Job；`run_in_background: true` 则立即返回 id。Job 输出通过消费游标读取，所以 `job_output` 每次只给出尚未读取的部分，读取行为本身会推进游标。

后台任务结束后，运行时会在拥有它的 Agent 仍在线时发送完成通知；这次通知可能携带未读输出或最终结果。若需要先确认状态，可以继续使用 `job_list` 与 `job_output`，但不要用轮询代替对完成通知和最终结算结果的处理。输出过大时会被截断并指向 spill 文件；本次心跳输出很小，没有触发截断。

命令在会话的文件策略与沙箱下运行。本次没有出现审批；这不表示 `bash` 不受限制，也不能把升级权限当作默认路径。若出现沙箱拒绝，应按拒绝标记核对目标与模式，再决定是否申请最窄的升权。

## 技术图表

![Trajectory 中的后台任务启动与运行中输出](imges/01-background-job-start.png)

*图 1：真实 Trajectory 局部。前台测试结束后，后台启动返回 job id，`job_list` 显示 `running`；底部 `job_output` 返回 `demo started`、`demo tick=1`、`demo tick=2` 与 `[status: running]`。*

![停止请求、剩余输出与最终 killed 状态](imges/02-job-output-and-stop.png)

*图 2：同一会话的后续轨迹。顶部再次显示运行中的 `job_output`，随后 `job_kill` 返回取消请求，第二次 `job_output` 才显示 SIGTERM 停止行与 `[status: killed]`，最后 `job_list` 显示 killed。完整输出见 [公开证据](../../../evidence/dsh202-shell-and-jobs.txt)。*

## 实际案例

案例使用一个会持续打印、响应 SIGTERM/SIGINT 的心跳脚本。起始验证为 2 个测试通过；DSH 运行后，前台测试通过、后台 Job 被识别为 `running`，读取到 tick 1 与 tick 2，随后被请求停止并实际输出 `demo stopping on SIGTERM`，最终状态为 `killed`。

它能证明的是：在本次 Standard 组合中，`run_in_background`、Job 列表、增量输出、取消和停止确认能够协同工作；它不能证明所有后台任务都会响应信号，也没有验证 Windows、超时晋升、长输出、任务完成通知或真实模型调度策略。对无法中断的任务，应该保留停止请求前后的输出并进一步检查进程，而不是只报告“已取消”。

## 常见问题

### `job_kill` 返回成功，为什么还要再读一次？

因为 `job_kill` 的返回值是 cancellation requested，表示请求被接受；任务可能在清理或等待信号处理。只有后续 `job_output`/`job_list` 显示 `killed`，才能说明本次运行中的任务已经结算。即使如此，也应确认没有遗留子进程或外部资源。

### 为什么不直接在命令里写 `cd`？

`bash` 每次调用使用全新 shell，目录与环境不会保留。需要指定目录时用工具的 `workdir`；需要在命令内部切换，就把它和后续命令写在同一调用中，不要以为下一次调用仍在原目录。

## 本章小结

- `bash` 适合前台命令；`run_in_background` 适合会持续运行的任务。
- 后台任务用 job id 管理，`job_list` 看状态、`job_output` 读增量、`job_kill` 请求取消。
- 取消请求不等于已停止；以结算状态和剩余输出为准。
- `terminal_*` 是可选组合，不等同于 Job；本次没有验证。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-28。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 工具清单：[docs/tool-catalog.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md) 中的 `bash`、`job_list`、`job_output`、`job_kill` 与 `terminal_*`。
3. Bash 工具：[packages/shell/tool-bash/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/shell/tool-bash/README.zh.md)。
4. Job 工具与运行时：[packages/jobs/tool-jobs/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/jobs/tool-jobs/README.zh.md)、[packages/jobs/jobs/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/jobs/jobs/README.zh.md)。
5. 可选终端：[packages/experimental/tool-terminal/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/experimental/tool-terminal/README.zh.md)、[packages/terminal/terminal/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/terminal/terminal/README.zh.md)。
6. 本文示例与实测：[示例说明](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/02-core/02-shell-and-jobs/examples/README.md)、[dsh202-shell-and-jobs.txt](../../../evidence/dsh202-shell-and-jobs.txt)。

## 章节导航

[← 上一篇](../01-files-and-code-context/) ｜ [返回目录](../../../) ｜ [下一篇 →](../03-plan-goal-todo/)
