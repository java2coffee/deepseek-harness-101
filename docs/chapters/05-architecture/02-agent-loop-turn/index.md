---
layout: tutorial
title: "DSH-502 · Agent Loop：一个轮次如何组装请求、调用工具并推进"
description: "DeepSeek Harness 101 教程：Agent Loop：一个轮次如何组装请求、调用工具并推进"
---

# DSH-502 · Agent Loop：一个轮次如何组装请求、调用工具并推进

> **文章状态：READY**  
> 任务编号：`DSH-502`｜所属模块：模块五 DSH 技术架构与源码分析｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

Agent Loop 常被简化成“模型回话、执行工具、再问模型”。在 DSH 里，这个循环的每一步都要先成为持久会话日志中的事实：请求从日志派生，工具调用在真正执行前记录，结果在继续下一步前写回。理解 Turn、Step 与这两类事件的关系，才能判断一次会话到底发生了什么，以及日志能证明什么、不能证明什么。

## 学习目标

- 准确区分 Step（一次模型请求及其工具调用）与 Turn（从领取输入到不再欠下工作）。
- 按官方时序说出 Turn 的开启、上下文组装、请求准备、流式响应、工具执行与继续/关闭。
- 区分持久会话事件与只在运行时存在的扩展点、流式事件。
- 能在冻结源码中定位 `agent-loop` 的驱动循环，并用真实会话日志核对事件顺序。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：受控测试模型在隔离 Web 会话中完成 1 个 Turn、4 个 Step（3 次 `read` 加 1 次文本回复）；解压该会话的 `session.v4.jsonl.zstd`，逐条核对 36 个持久事件的 `seq` 与类型顺序。未验证真实模型、重试与 `assistant/attempt`、取消、步骤失败恢复、恢复与 fork |
| 模型侧边界 | 模型侧为本机回环上的脚本化受控测试模型，不执行推理；界面内 assistant 文字为脚本；`Usage 0 tok` 不代表真实 token 消耗 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环上的脚本化受控测试模型，只按脚本发起 `read`，不执行推理；界面中的 assistant 文字与最终文本都是脚本内容，`Usage 0 tok` 不代表真实 token 消耗。会话、工具结果、事件日志与耗时由 DSH 实际处理。源码与文档摘录按固定 commit 复制到隔离工作区。

## 核心内容

### Step 与 Turn 是两种粒度

官方 `docs/architecture.zh.md` 的定义是：一个**步骤**是一次模型请求加上它调用的工具；一个**轮次**包含零个或多个步骤，它在领取首条输入之前打开，并在不再欠下任何工作时关闭。因此，一次请求（Step）结束不等于整个轮次（Turn）结束：轮次可以继续下一步，也可能在最后一步返回文本后关闭，或因首次输入被拒绝、为空而不包含任何步骤。

`packages/core/agent-loop/src/agent.ts` 的模块注释写得更直接：每个请求都从会话日志派生。驱动器在内存里持有收件箱与轮次状态，但模型能看到的内容必须先成为可回放的会话事件；这是“模型可见即已记录”原则的具体体现。

### Turn 的开启与输入领取

按 `docs/agent-lifecycle.zh.md` 与 `agent-loop` 包的实现说明，输入先以 `followup(content)` 进入 inbox：每次 inbox 变更都会追加一条 `agent/inbox/spliced` 事件，driver 被唤醒后发布 `agent/status`。在一个轮次的边界，驱动器会先打开持久轮次（`turn/start`），再原子地领取待处理的 next-step 输入与一条排队提示词；在步骤之间则只领取 next-step 输入。若 `agent/pre-step` 拒绝，或首批输入被改写为空，轮次可以不含任何步骤而直接关闭。

本次隔离会话的实际顺序正是如此：seq 3 把用户消息排入 inbox（`agent/inbox/spliced`，尚未记录消息正文），seq 4 记录 `turn/start`，seq 5 以一次纯删除的 inbox splice 表示领取；随后才有环境变更与 `step/start`。

### 组装、准入与请求准备

每个步骤开始前，驱动器把该 Agent 所选根注册表的条目捕获为该步骤的 `ToolStep`，用这些条目组装系统提示词；随后按顺序发生 `system-prompt/assemble`、`agent/pre-step`，以及（在接纳后）`step/start`。官方时序特别注明：`agent/request` 与 `prepareCall` 这两个异步阶段都看不到待提交的系统提示词与已接纳用户消息进入历史；在任一阶段取消，两者都不会提交。

接纳首次尝试后，循环追加该次组装的 `systemUpdates()`，提交已接纳的 `user/message` 批次，按需记录 `request/header` 与 `request/context`，再派生并冻结请求。请求由 `header.config`、`deriveMessages()` 与 `header.tools` 构成，不携带单独的 `system` 字段。源码中 `agent/request` 是一个 waterfall：监听器可以调整采样等控制参数，但不能改已经固定的提供方、模型或推理强度；`prepareCall()` 则绑定适配器并解析默认值。重试复用这份已提交历史与 `ToolStep`，不会再次捕获工具、重新组装或重复执行 `agent/pre-step` 与用户消息准入。

### 流式响应与 assistant 结算

请求经 `llm/stream` 成功发出后，模型输出通过进程本地的 `agent/assistant-stream` 呈现：一个 `start`、若干瞬态 `chunk` 与恰好一个终态 `end`。持久层只记录 settlement：成功时追加一个带完整流内容锚点的 `assistant/message`；有已交付内容的取消也会留下带 `interrupted: true` 的 `assistant/message` 与已交付前缀，使下一次请求仍包含用户已经看到的内容；其他到达结算的失败、重试或无可交付内容的取消记入 `assistant/attempt`，它不进入模型历史。`agent/request-finish` 是最终尝试的 waterfall，监听器可返回 `retry`。

### 工具调用、继续与关闭

assistant 消息中的每个 `tool-call` 块会进入工具批次。按官方流水线图，`tool/call` 在执行前记录；随后经过 `tools/pre-execute`、单调守卫、`tools/execute`、工具主体与 `tools/post-execute` 等阶段（前置策略返回 `ask` 时先进入审批），最终形成一条模型可见的 `tool/result`。驱动器按调用的执行模式安排独占屏障与并行安全调用的滚动池，但批次的最终结果与上下文仍保持模型顺序。步骤结束时追加 `step/end`；如果工具结果让循环还欠一次模型请求，或 next-step 输入已到达，就领取输入并开始下一步；否则在 `agent/turn-stopping` 检查点之后追加 `turn/end`。

失败路径同样有记录约定：失败步骤会补记缺失的工具结果；取消后尚未分发的模型工具调用会得到一对合成的 `tool/call` 与 `ABORTED_BEFORE_DISPATCH` 结果。`turn/end` 记录轮次结束原因；取消时保存一份新的取消原因，而不把调用方的 `AbortSignal.reason` 对象原样写入日志。

### 持久事件与实时事件

官方把 `turn/*`、`step/*`、`system/message`、`user/message`、`assistant/message`、`assistant/attempt` 与 `tool/*` 列为持久会话事件；`agent/assistant-stream`、`agent/pre-step`、`agent/request`、`agent/request-finish`、`llm/stream` 与三个 `tools/*` waterfall 事件属于运行时扩展点。其中 `agent/pre-step`、`agent/request`、`agent/request-finish`、`llm/stream` 与 `tools/*` 是 waterfall，监听器必须调用 `next()` 才会委托；`agent/turn-stopping` 是 serial 事件。把这两类混在一起，会得出“日志里应该出现 pre-step”之类的错误期待。本次日志里能看到 `request/header` 与 `request/context`，但看不到 `agent/request` 或 `agent/pre-step`；它们是实时钩子，不是持久事件。

## 技术原理

在 `packages/core/agent-loop/src/agent.ts` 中，Turn 与 Step 的推进由驱动器方法实现。冻结 commit 的代码中，`turn()` 在打开轮次时追加 `turn/start`（约第 329 行），在步骤循环中追加 `step/start`（约第 353 行），并在 `finally` 中追加 `step/end`（约第 380 行）；整个轮次的 `finally` 追加 `turn/end`（约第 415 行）。步骤抛错时，它先遍历 `ToolCallRecovery` 累积的结果补记 `tool/result`，再重新抛出；若补记失败，则抛出聚合错误。`agent/request` waterfall 与 `prepareCall` 在约第 633–648 行；`buildRequest()` 在约第 666 行起用 `canonicalHeader` 生成请求头，并按初始、变化或新序列的理由记录 `request/header`。

这个结构说明，所谓“循环”不是一层独立的调度器，而是驱动器在收件箱投影、会话日志、系统提示词组装与工具执行之间反复做同一件事：领取输入、组装并准入、请求模型、结算 assistant、执行工具、记录结果、决定是否继续。日志既是每一步的输出，也是下一次请求的输入来源，所以重试、恢复与 fork 才能共享同一套机制。反过来，`--dump-config` 中的 `agent-loop` 行只说明该配置启用了默认驱动器插件；具体会话的 Step 数、工具调用与结束原因要从会话日志读取。

## 技术图表

![Agent 生命周期的输入与轮次开启](images/01-turn-lifecycle-sequence.png)

*图 1：读取 `agent-lifecycle.zh.md` 第 20–27 行的工具详情。可见时序源中的 `followup(content)`、两次 `agent/inbox` 通知、`agent/status` running、`turn/start`，以及“领取待处理的 next-step 输入与一条排队提示词”的注释；后续时序在工具结果窗口之外。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

![一个 Turn 的四个 Step](images/02-trajectory-four-steps.png)

*图 2：隔离会话的 Trajectory 视图（裁切）。可见 1 个 Turn 下依次为 3 次 `read` 工具调用（`agent-lifecycle.zh.md`、`agent.ts` offset=340 与 offset=630）与最后一行脚本文本；步骤边界与事件序号由会话日志核对。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

![agent/request 与 request 准备](images/03-request-prep.png)

*图 3：读取 `agent.ts` 第 630–635 行的工具详情。可见 `agent/request` waterfall 从 `seedConfig` 取候选控制参数并发起调用；后续的提供方/模型/推理强度校验、`prepareCall()` 与 `request/header` 记录在图外。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

## 实际案例

隔离会话使用固定 commit 的三个官方文件作为工作区内容，由受控测试模型发起 3 次 `read`。会话结束后，解压隔离 `DSH_HOME` 下的 `sessions/.../session.v4.jsonl.zstd`，得到 1 条 `session` 头事件与 36 条带 `seq` 的事件（seq 0–35）。关键顺序如下：

| seq | 事件 | 关键内容 |
| --- | --- | --- |
| 0–2 | `permission/preset`、`sandbox/mode`、`approval/policy` | 工作区权限、沙箱与审批策略的初始记录 |
| 3–7 | `agent/inbox/spliced` ×2、`turn/start`、`environment/change`、`step/start` | 用户消息入队；开启 turn 1；以删除 splice 领取 1 条消息；第 1 步开始 |
| 8–14 | `system/message`、4 条 `user/message`、`request/header`、`request/context` | 系统消息；用户输入与 3 条 `system-reminder`；初始请求头（`reason=initial`、`tools=32`）、模型与上下文窗口 |
| 15–19 | 标题事件、`assistant/message`、`tool/call`、`session/title` | 标题 fallback 与标题 LLM 请求；第 1 步 assistant 发起 `read`（`r1`）；标题更新完成 |
| 20–21 | `tool/result`、`step/end` | `read` 调用 `r1` 的结果；第 1 步结束 |
| 22–26 | 第 2 步：`step/start`、`assistant/message`、`tool/call`、`tool/result`、`step/end` | `read` 调用 `r2` |
| 27–31 | 第 3 步：同一组事件 | `read` 调用 `r3` |
| 32–34 | 第 4 步：`step/start`、`assistant/message`、`step/end` | 只产生脚本文本 |
| 35 | `turn/end` | `reason.kind = completed` |

可以核对的事实有三个。第一，这个 Turn 有 4 个 Step：前 3 个各产生一个 `read` 的 `tool/call` 与 `tool/result`，第 4 个只有 `assistant/message`；这与 Trajectory 视图（图 2）一致。第二，`tool/call` 出现在对应的 `assistant/message` 之后、`tool/result` 之前，`step/end` 在结果之后；`request/header` 先于第一个 `assistant/message`。第三，本次只出现 `completed` 一种 `turn/end` 原因，也没有 `assistant/attempt`；因此这张表不能用来证明重试或取消路径。

## 常见问题

### 为什么日志里没有 `agent/pre-step` 或 `agent/request`？

它们是运行时的 waterfall 扩展点，不是持久会话事件。官方把持久事实与实时控制分开：持久事件用于回放，`agent/*` 与 `tools/*` 等实时事件用于观察或拦截进行中的工作。本次日志中能看到的是 `request/header`、`request/context` 与消息事件，而不是钩子事件。

## 本章小结

- Step 是一次模型请求加上它调用的工具；Turn 在领取输入前开启，在不再欠下工作时关闭，可包含零个或多个 Step。
- 每步先捕获 `ToolStep`、组装并准入输入，再记录 `step/start`、运行 `agent/request` 与 `prepareCall`，提交系统与用户消息后派生请求。
- 工具调用以 `tool/call` 先记录、`tool/result` 后结算；assistant 成功结算为 `assistant/message`，失败尝试留在 `assistant/attempt`。
- 持久事件与实时钩子要分开理解；本次受控会话验证了 1 个 Turn、4 个 Step 与 36 个事件的顺序，没有验证重试、取消与恢复。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 轮次流程与事件：[docs/architecture.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/architecture.zh.md) 的 Turn Flow、Events、Session Logs。
3. 生命周期时序：[docs/agent-lifecycle.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/agent-lifecycle.zh.md)。
4. 默认驱动器实现：[packages/core/agent-loop/src/agent.ts](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/core/agent-loop/src/agent.ts)。
5. 包说明：[packages/core/agent-loop/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/core/agent-loop/README.zh.md) 的“一个步骤做什么”“轮次与步骤流程”“失败与取消”。
6. 工具流水线：[docs/tool-execution-pipeline.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-execution-pipeline.zh.md)。
7. 本文实测：[dsh502-agent-loop-turn.txt](../../../evidence/dsh502-agent-loop-turn.txt)。

## 章节导航

[← 上一篇](../01-cordis-profile-bundle/) ｜ [返回目录](../../../) ｜ [下一篇 →](../03-tool-pipeline/)
