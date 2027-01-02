---
layout: tutorial
title: "DSH-503 · 工具系统：注册表、执行流水线、策略钩子与结果记录"
description: "DeepSeek Harness 101 教程：工具系统：注册表、执行流水线、策略钩子与结果记录"
---

# DSH-503 · 工具系统：注册表、执行流水线、策略钩子与结果记录

> **文章状态：READY**  
> 任务编号：`DSH-503`｜所属模块：模块五 DSH 技术架构与源码分析｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

工具在 DSH 中不是“模型点名就直接调用”的函数。它先由某个作用域注册，在步骤开始时被固定为 `ToolStep`；执行时依次经过前置策略（返回 `ask` 时先进入审批）、单调守卫与环绕分发，最终把一份模型可见结果写入会话日志。审批、沙箱与钩子各管一段，任何一段的结论都会体现在同一条 `tool/result` 里；理解这条流水线，才能解释一个工具为什么可用、为什么被拒绝，以及模型实际看到了什么。

## 学习目标

- 理解工具注册表如何按作用域组装条目，并在每一步固定为 `ToolStep`。
- 掌握 `tools/pre-execute`、`tools/execute`、`tools/post-execute` 三段 waterfall 的委托与短路语义。
- 区分审批、沙箱与单调守卫：谁决定、何时询问、拒绝如何变成工具结果。
- 能用 `tool/call`、`tool/result` 与会话审计事件解释一次被拒或成功的调用。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：受控测试模型在隔离会话中读取固定 commit 的流水线文档与事件契约；在 Read Only 模式发起 `apply_patch`，得到沙箱拒绝的 `tool/result`，随后带 `sandbox_permissions` 与理由重试，触发审批并获 `allowed-once`，最终写入成功。未验证自定义后置钩子、守卫拒绝、工具抛错、超时、PTC 子调用与取消 |
| 模型侧边界 | 模型侧为本机回环上的脚本化受控测试模型，不执行推理；界面内 assistant 文字为脚本；`Usage 0 tok` 不代表真实 token 消耗 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环上的脚本化受控测试模型，只按脚本发起 `read` 与 `apply_patch`，不执行推理；界面中的 assistant 文字是脚本内容，`Usage 0 tok` 不代表真实 token 消耗。审批弹窗由采集脚本在隔离 Web UI 中点击 `Allow once`，不是真人判断，仅用于验证链路。会话与审批记录由 DSH 实际写入隔离环境。

## 核心内容

### 工具定义与注册表

按官方 `docs/subsystems/tools.zh.md`，一个 `ToolDefinition` 包含面向模型的 `ToolSchema`、必需的规范输出声明（`output`）与 `execute` 函数，另有仅供宿主使用的字段（例如 `timeoutMs`、`guidance`、`isConcurrencySafe`、`presentCall`/`presentResult`）。`projectToolSchema()` 通过显式允许列表构造模型可见 schema，`output`、`execute`、`projectContent` 等不会泄漏到模型请求中。`defineTool()` 构建类型化定义，`ctx.tools.register()` 返回精确的 disposer；某个作用域以同一名称提供两个不同定义，或引入关系成环时，会以 `ToolCompositionError`（`INVALID_TOOL_COMPOSITION`）失败。

注册表不直接执行批次。`ctx.tools.register()` 与 `include()` 为调用方作用域添加贡献，贡献送达该作用域选中的根注册表；最近的作用域决定同名工具。原生根注册表把该作用域看到的每个工具作为条目；PTC 根注册表只把一个 `run_code` 作为条目，其余工具在程序中绑定。在隔离导出的 Web profile 最终配置中，可以看到 `tools` → `@deepseek-ai/dsh-tools`、`tool-registry-native` 存在，而 `tool-registry-ptc` 为 `disabled: true`；这说明“装了 PTC 包”与“当前根注册表是 PTC”不是同一件事。

更关键的是 `ToolStep`：每个模型步骤之前，AgentLoop 把 `ctx.tools.getAll(agent)` 捕获为一个 `ToolStep`，该步骤的提示词声明这些条目，其批次与嵌套程序调用只执行这些条目。因此模型响应期间新加或替换的工具要到下一步才生效；调用已声明但其提供方为该 Agent 撤下的工具，会以 `UNKNOWN_TOOL` 失败。限制（`ctx.tools.restrict`）按 agent 取允许/拒绝掩码并与其他限制求交集，限制在 dispose 时解除。

### 三段 waterfall 与单调守卫

官方流水线文档概括：`tools/pre-execute` 瀑布先执行，然后是单调守卫，再是 `tools/execute` 与 `tools/post-execute` 瀑布；三个瀑布都可以转换调用。定义拥有的 `projectContent` 在后置策略之前安装准备好的内容，`finalizeContent` 与 `tools/result` 在之后执行。

- **`tools/pre-execute`**：在分发前允许、拒绝、取消或询问。`next()` 委托为允许；`ask` 在没有审批支持时变成拒绝。异步监听器必须观察 `exec.signal`，注册表在它们结束后复查取消，但不会抛弃其 Promise。
- **单调守卫**：`ctx.tools.guard()` 在每次 `tools/pre-execute` 监听器之后、工具体之前运行。它只返回拒绝理由或 `undefined`（不改变决定），没有 allow 结果，因此后续监听器无法把拒绝再变成允许。
- **`tools/execute`**：环绕分发的 waterfall，用于超时、重试与指标。包装层可以替换 `exec.signal` 但不得移除；调用身份不可变，注册表在工具体前会重新融合调用方信号。
- **`tools/post-execute`**：接受、替换、补充或阻止规范化后的分发结果；工具抛出的错误也会到达这里。被拒绝或审批未通过的调用虽然跳过工具体，仍会形成结果并进入后续阶段。

此外，工具自定义的 `guidance` 只在查看方作用域能解析到该定义时渲染；文件系统写入守卫位于 `tool-fs` 之下，通过 `fs/*` 事件实现；审批询问由 `ctx.approval` 在单调守卫之前处理。

### 审批与沙箱各自负责什么

审批是**一次性决定**的 seam。按 `@deepseek-ai/dsh-user-approval` 的说明，`ask` 策略把每个请求发给已组合的应答者，`never` 直接拒绝而不发提示；应答者缺失或失败会返回 `unavailable`，使操作按拒绝关闭，且每项批准只适用于对应请求。每次请求与结果都会写入发起会话的审计日志；模型只能看到最终工具结果与当前策略，看不到人类权限 UI 与审计事件。`packages/core/tools` 的说明补充：审批未授予的 `ask` 会变成 `ApprovalError` 拒绝，代码为 `APPROVAL_REJECTED`、`APPROVAL_CANCELLED` 或 `APPROVAL_UNAVAILABLE`。

沙箱则限制文件与进程边界。本次在 Read Only 模式下，`apply_patch` 的工具结果是 `isError: true`，文本为“Patch rejected before any change (1 problems)”，下一行写明 `[sandbox: file access denied under read-only mode]`，并提示可以用 `sandbox_permissions` 申请一次升权。随后同一次操作带 `workspace-write` 与理由重试，出现审批提示；`allowed-once` 之后工具体才执行并写入成功。这里能看到两层是分开的：沙箱先给出拒绝与升权路径，审批服务再决定是否允许这一次更宽的执行。

### 结果如何被记录

`tool/call` 是执行前的持久事件，`tool/result` 是最终唯一的模型可见结果；`tools/pre-execute`、`tools/execute`、`tools/post-execute` 与 `tools/result` 都是运行时扩展点，不会各自生成会话事件。官方说明，注册表会对候选结果做无损快照；快照失败会先被规范化为失败结果，再由随快照固定的 `finalizeContent` 强制执行同步、仅限内容的不变式，随后 `tools/result` 观察冻结的最终结果。结果只持久化 `content`、`error` 与 `meta`，规范 `value` 只存在于执行期间，回放可以重现展示而无法重建中间值。批次的 `additionalContexts` 会在已记录的 `tool/result` 之后按 FIFO 注入，以保持调用与结果相邻。

## 技术原理

注册表与流水线是两套协作对象。`ToolRegistry`（`register`、`include`、`get`、`getAll`）负责“某个作用域此刻看得见哪些定义”；`ctx.tools.execute()` 才负责“把这个模型批次跑完”。执行记录的操作对象是 `ToolExecution`：它携带只读的调用身份、由调用方提供的 `signal`、执行开始前的 `ToolStep`，以及每条调用解析出的 `definition`。策略读取 `definition` 即可判断工具，而无需按名称再查；分发“恰好运行准备调用时捕获的定义”，所以同名替换不会让已接纳的调用悄悄换实现。

流水线的顺序由 `docs/tool-execution-pipeline.zh.md` 的流程图固定：`tool/call` 先记录，随后是前置策略与守卫，再是环绕分发与工具体，之后是后置策略、规范化、最终内容回调、`tools/result` 通知与 `tool/result` 事件。hook 失败、工具抛错与快照失败都被归一化为 `isError`；被拒绝或审批未通过的调用不执行工具体，但仍会形成结果。`packages/core/tools/src/events.ts` 用 `@mode waterfall` 标注三个事件、用 `@mode emit` 标注 `tools/result` 与 `tools/change`；源码注释写明 `tools/pre-execute` 的 `next()` 委托为允许，`tools/execute` 的包装层只能替换 `exec.signal`，`tools/post-execute` 的 `next()` 原样接受结果。这与上面的语义逐条对应。

## 技术图表

![工具执行流水线文档](images/01-tool-pipeline-doc.png)

*图 1：读取 `tool-execution-pipeline.zh.md` 第 8–10 行的工具详情。可见它把 `ctx.tools.execute()` 描述为负责原始批次解析、调度、取消与 Session 调用/结果日志，并说明 `tools/pre-execute` 瀑布、单调守卫、`tools/execute` 与 `tools/post-execute` 瀑布、`projectContent`、`finalizeContent` 与 `tools/result` 的先后关系；流程图主体在工具结果窗口之外。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

![pre-execute 契约](images/02-pre-execute-contract.png)

*图 2：读取 `packages/core/tools/src/events.ts` 第 8–13 行的工具详情。可见 `tools/pre-execute` 的注释：允许、拒绝、取消或在分发前询问；`next()` 委托为允许；`cancel` 选择规范的前分发取消结果；缺少审批支持会把 `ask` 变成拒绝；异步门必须观察 `exec.signal`。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

![只读拒绝与升权审批](images/03-approval-readonly-escalation.png)

*图 3：Read Only 模式下的真实会话。可见 `Read · approval-note.md`，随后是 `Edit · Error: Patch rejected before any change (1 problems):` 的工具结果；下一行 assistant 文字说明按工具返回的升权提示申请工作区内修改权限；底部审批卡显示 “Waiting for approval” 与 “Allow this operation with workspace-write permissions: 将受控补丁写入隔离工作区的说明文件，用于观察单次审批与工具结果记录。”，并提供 Reject 与 Allow once。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

![审批通过后的编辑结果](images/04-approved-edit-result.png)

*图 4：点选 Allow once 后的同一会话。可见 “Completed in 1s”、两段脚本文本与 `Edited approval-note.md` 的 `+1 −1` 变更卡片；访问模式指示不在裁切内，模式保持 Read Only 由会话日志与验证记录说明。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

## 实际案例

案例在隔离工作区放入一个三行的 `approval-note.md`（`# Tool pipeline note`、空行、`Approval is a one-shot decision.`），从 UI 把访问模式切到 Read Only（会话日志记录 `permission/preset` → `read-only`、`sandbox/mode` → `read-only`），然后发送：

> 请在只读访问模式下尝试更新 approval-note.md，观察沙箱拒绝、升权审批与最终工具结果。

受控测试模型先 `read` 该文件，再不带升权参数调用 `apply_patch`。该次 `tool/result` 的 `isError` 为 `true`，内容为：

```text
Error: Patch rejected before any change (1 problems):
- operation 1 (update /private/tmp/dsh503-approval/workspace/approval-note.md, patch line 2): [sandbox: file access denied under read-only mode]
[sandbox: escalation available — retry this exact operation once with sandbox_permissions (the narrowest wider mode that suffices) + justification; the approval prompt asks the user]
```

随后模型按脚本输出一段说明，并用同一补丁加上 `sandbox_permissions: workspace-write` 与理由重试。审批请求被记录为一次 `approval/asked`（工具 `apply_patch`、调用 `arch_patch_escalate`、理由说明升权），`approval/decided` 的结果为 `allowed-once`；工具体执行后，`tool/result` 的 `isError` 为 `false`，内容为 `Success. Updated the following files: ... M .../approval-note.md`。会话事件顺序上，拒绝的结果在 seq 29，审批请求与决定在 seq 34、35，成功结果在 seq 36，`step/end` 在 seq 37。对应的 Web 界面见图 3 与图 4。

这个案例能证明的是：Read Only 沙箱会以结构化工具错误拒绝写入；升权重试会进入一次性审批；`allowed-once` 后写入成功；审批与拒绝都留在会话日志中。不能证明的是：Reject、取消、`unavailable`、`never` 策略、guard 拒绝、后置钩子替换结果、工具抛错与超时、PTC 子调用，以及同一会话后续调用的完整行为。图 3 中 `Edit · Error: Patch rejected...` 是工具结果卡片；其后的 assistant 文字与最终文本都是受控脚本，不代表模型推理。

## 本章小结

- 工具定义由注册表按作用域组装；每个步骤以 `ToolStep` 固定可见工具，步骤中新增或替换的工具从下一步生效。
- 执行顺序是 `tool/call`、`tools/pre-execute`（`ask` 时先经过审批）、单调守卫、`tools/execute`、工具体、`projectContent`、`tools/post-execute`、`finalizeContent`、`tools/result` 与 `tool/result`。
- 审批是一次性决定，沙箱是文件/进程边界，守卫是不能再放行的单调策略；三者都在同一条结果链上留下可见后果。
- 工具调用的持久记录是 `tool/call`、`tool/result` 等会话事件（审批还会写 `approval/*`）；三段 waterfall 是运行时扩展点。本次验证了只读拒绝、升权审批与成功写入，其余路径未验证。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 工具执行流水线：[docs/tool-execution-pipeline.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-execution-pipeline.zh.md)。
3. 工具子系统：[docs/subsystems/tools.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/tools.zh.md) 的 `ToolDefinition`、工具注册表、执行 waterfall 与 `tools/*` 事件。
4. 事件契约：[packages/core/tools/src/events.ts](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/core/tools/src/events.ts)。
5. 包说明：[packages/core/tools/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/core/tools/README.zh.md) 的注册工具、组合注册表、按 Agent 提供与限制工具、对调用实施策略。
6. 审批：[packages/interaction/user-approval/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/interaction/user-approval/README.zh.md)。
7. 本文实测：[dsh503-tool-pipeline.txt](../../../evidence/dsh503-tool-pipeline.txt)。

## 章节导航

[← 上一篇](../02-agent-loop-turn/) ｜ [返回目录](../../../) ｜ [下一篇 →](../04-session-persistence/)
