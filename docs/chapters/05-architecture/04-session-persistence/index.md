---
layout: tutorial
title: "DSH-504 · 会话日志与持久化：模型可见即已记录"
description: "DeepSeek Harness 101 教程：会话日志与持久化：模型可见即已记录"
---

# DSH-504 · 会话日志与持久化：模型可见即已记录

> **文章状态：READY**  
> 任务编号：`DSH-504`｜所属模块：模块五 DSH 技术架构与源码分析｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

关闭再打开 DSH，刚刚聊过的会话仍然在；但如果只把页面文字放进内存缓存，进程一重启历史就没了。DSH 把会话日志当作模型上下文的来源：一次请求里模型看到什么，必须能从持久事件重建。本文按官方源码和一次隔离实测，解释日志、投影、恢复与压缩之间的边界。

## 学习目标

读完本文后，你将能够：

- 用 `SessionEvent`、`seq` 与 `surfaceOp` 解释 DSH 如何从只追加日志派生模型上下文。
- 区分持久事件、实时流事件与供 UI 使用的投影，不把页面状态当成会话真相。
- 从官方文档和源码解释恢复、Fork 与上下文压缩为何共享同一份日志，并区分其中哪些环节经过实测。
- 在隔离 `DSH_HOME` 中定位当前代际日志，按官方编码解码并核对关键事件。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME`、临时工作区与临时 Documents |
| 验证状态 | **部分验证**：实际验证隔离会话写入 `session.v4.jsonl.zstd`、zstd 解码、66 个持久事件、重启后重新打开、追加 `session/end-seed` 与原始日志视图。未验证 SQLite 提供方、历史格式迁移、上下文压缩的实际触发、损坏尾部恢复、真实模型、Fork 与跨平台 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环上的受控测试模型：它按脚本回复并发出工具调用，**不执行推理**；assistant 文字均由脚本给出，界面中的 `Usage 0 tok` 不是真实 token 消耗。文件读写、命令执行、日志追加与恢复由 DSH 实际处理。为查看原始日志，本次只在隔离 profile 中额外启用官方实验性开发者工具组合包 `dsh-experimental-inspector-profile`（默认关闭），未读取或修改本机真实 profile。

## 核心内容

### 日志是模型上下文的来源

官方架构文档把这条约束写得很直接：会话日志是模型所见的来源，`deriveMessages()` 从中投影出模型历史。每个成功的 `assistant/message` 都嵌入产生其组装内容的精确带时间 stream；失败、重试、取消和 stream error 在结算时写成 `assistant/attempt`，不进入模型历史。实时界面收到的是 `agent/assistant-stream`，属于进程内增量；Fork、恢复、transcript、遥测与持久化则从持久 settlement 派生（[architecture.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/architecture.zh.md)）。

因此，“模型可见即已记录”是设计约束而不是口号：系统提示、用户输入、动态注入的环境/技能/时间上下文、工具定义变化、压缩后的摘要，都要以事件形式留在日志里。插件如果要改变消息内容，必须注册纯消息投影；独立读取器也要显式传入同一组处理器。否则换一个进程或读取器，模型上下文就无法重建。

### 持久事件、实时流与投影

可以把一次会话拆成三层。最底层是持久 `SessionEvent`，如 `turn/start`、`step/start`、`system/message`、`user/message`、`request/header`、`assistant/message`、`tool/call`、`tool/result`；它们按 `seq` 排序并追加。中间层是实时事件，如 `agent/assistant-stream` 与 `agent/status`，用于驱动界面与协调，不是回放依据。注意 `agent/*` 命名空间并不全是实时事件：`agent/inbox/spliced` 是持久化的仅日志事件，会进入日志并参与 Fork 切点，但不直接成为模型消息。最上层是投影：`ctx.sessionProjections` 把已提交事件折叠成客户端视图，会话列表、聊天节点、标题、Goal 与 Team 任务板都是派生结果。

这三层不能混为一层。页面渲染的是投影，投影可能延迟或按窗口缓存；持久日志才是恢复和审计的输入。反过来，日志也不等于全部都能被模型看见：`assistant/attempt`、`session/end-seed`、`workspace/changes` 等会落盘，却不会成为模型消息。

### 恢复、Fork 与上下文压缩

恢复从日志重建会话，不依赖上一个进程的内存。官方会话子系统文档说明：restore 在完整 stored seed 尚未以 `session/end-seed` 结尾时追加普通 `session/end-seed {}`，它只进入日志，不产生消息。Fork 则把父日志的一段前缀复制到新会话；由 Fork 构造的 seed 在切点写入带 `inherited: true` 的同一类标记。普通复原与 Fork 都复用同一套事件与序号规则，因此持久化层不需要另设恢复格式。

上下文压缩也不会删除日志。压缩 seam 增加 `compaction/start`、`compaction/summary`、`compaction/end` 三类只写日志的事件；真正的摘要承载在一条带 `surfaceOp: { op: 'replace', startSeq, endSeq }` 的 `user/message` 上，下一次模型请求会跳过被遮蔽的 surface 节点。旧事件仍在磁盘上，只是不再进入这次模型输入。于是“日志归档”和“上下文缩短”是两件不同的事：前者保存事实，后者改变派生的可见历史。

## 技术原理

### 追加写、代际与崩溃边界

本次运行的 web profile 把 `session-persistence-jsonl` 的 `root` 指到 `$DSH_HOME/sessions`，`compression` 默认是 `zstd`。包 README 说明：每个会话在规范化 cwd 对应的项目目录下拥有一个会话目录；当前写格式是 V4，文件名为 `session.v4.jsonl.zstd`。该包 README 的目录示例仍保留旧的 `session.v3.jsonl.zstd # released v3/current` 标注，本文以格式状态页、源码常量与实际写入产物 V4 为准。每个持久 append 批次写成一个带校验和的 Zstandard 帧，并在返回前 `fsync`；已提交事件绝不重写。捕获到写入或同步失败时，文件回退到之前的字节长度；崩溃后撕裂的最终帧只贡献完整解码出的记录，下次写入会截断撕裂字节。历史 generation 保持只读，写模式打开旧代际时会先解码、迁移并排他发布当前代际后继。

这带来两个容易混淆的边界。第一，压缩存储不是加密或业务层摘要：`compression: 'none'` 才让日志成为可直接按行读取的 UTF-8 JSONL，默认配置下必须用兼容 Zstandard 的工具解码。第二，选择 JSONL 提供方是部署决定：`SessionPersistence` seam 还允许另一个提供方实现（仓库中有 SQLite 版本），而 `stat`、`list` 只转换 header，不加载事件正文。恢复流程依赖的是 seam 语义，不是某一种文件后缀。

### 从事件到模型请求

`docs/agent-lifecycle.zh.md` 的时序图给出了写入顺序：`turn/start` 后进入步骤，先写 `step/start`，再按节点协调写入 `system/message` 和逐条 `user/message`，按需写 `request/header` 与 `request/context`，最后派生出模型请求。工具执行期间才有 `tool/call` 与 `tool/result`，步骤以 `step/end` 收尾，轮次以 `turn/end` 结束。`request/header` 保存当时生效的配置与工具列表，因此工具结构变化也能从日志解释。

这也是“模型可见即已记录”的落点：模型请求不是从某个可变对象临时拼出来的，而是从已提交日志派生。若某段内容只存在于组装函数的临时变量中，恢复后就无法重现；因此新的模型可见输入必须新增事件，或作为消息投影被纯函数地应用。

## 技术图表

![重启后恢复的同一会话](images/01-restored-session.png)

*图 1：用同一隔离 `DSH_HOME` 重启 DSH 后重新打开已有会话，标题、任务、折叠的 `Completed in 1s`、执行文本与 `Usage 0 tok` 都仍在；不是新建会话。裁切未展开步骤列表，7 步执行记录见后续会话日志与验证记录。受控测试模型不执行推理，assistant 文字为脚本。*

![原始会话日志视图](images/02-session-log.png)

*图 2：实验性 Session inspector 的 Raw log 顶部。可见权限、沙箱、审批、收件箱、`turn/start`、`step/start`、`system/message`、4 条 `user/message`、`request/header` 与 `request/context`；顶层事件行的 `Index` 为事件 `seq`，展开的 stream 子行为流内块索引。*

![request/header 的原始数据](images/03-request-header-detail.png)

*图 3：选中 `request/header`（seq 13）后的 Raw data。provider 为 `controlled-test`、model 为 `controlled-test-model`，`tools` 是 32 项，全部来自该条日志记录。*

![重启后日志尾部](images/04-session-tail.png)

*图 4：同一日志的后段。可见 `tool/call`、`job/registered`、`job/settled`、`tool/result`、`workspace/changes`、`turn/end`，以及重启后追加的 `session/end-seed`（seq 66）。这是追加写，旧事件未被改写。*

## 实际案例

在隔离环境中以受控测试模型运行一个最小修复任务：读取示例仓库、运行测试、修改 `slugify` 与测试、再运行测试并核对 diff。会话共 1 turn、7 steps，落盘 66 个事件。写入路径为隔离 `DSH_HOME/sessions/<项目目录>/<会话目录>/session.v4.jsonl.zstd`，首次运行后文件 31,379 字节、1 条 header 加 66 个事件。其中 `request/header` 在 seq 13，记录 32 个工具定义；`user/message` 有 4 条（任务文本加 3 条环境、技能、时间注入）；7 个 `assistant/message` 都带嵌入 stream；9 次工具调用分别使用 `read`、`bash` 与 `apply_patch`。

随后结束该进程，在相同 `DSH_HOME` 下启动新的 DSH 进程，重新点开标题为“实现 slugify 与空输入测试”的会话。界面恢复了之前的执行记录和用量，日志只增加一条 seq 66 的 `session/end-seed {}`，文件变为 31,460 字节。随后再次重启并打开同一会话，日志没有再增加同类标记。Session inspector 顶部显示共 132 行，是因为它把 `assistant/message` 内的 stream 子行也逐条展开；持久事件只有 67 个（含新标记）。

这个案例验证的是日志写入、编码、重启读取与恢复标记，不是模型能力。示例脚本没有执行真实推理；图中的结论文字与测试结果由受控模型脚本给出，测试本身则由 DSH 的 shell 工具实际运行。未验证的边界包括：`compression: 'none'`、SQLite 提供方、V0–V3 迁移、真实上下文压缩、撕裂尾部、Fork、以及其他操作系统。

## 常见问题

### 为什么日志里多了一条 `session/end-seed`，模型历史却没变？

它是恢复与 Fork 使用的生命周期边界，只进入日志，不产生消息。它的作用之一是让拥有成对开闭标记的插件知道：标记之前的未闭合生命周期属于上一次种子或上一个进程，而不是当前正在执行的工作。

### 开启上下文压缩后，被压缩的旧工具输出会从磁盘消失吗？

不会。压缩追加摘要与替换事件，旧事件仍保留在日志中，`deriveMessages()` 通过 `surfaceOp` 遮蔽它们。真正的删除要走会话删除或数据保留策略；也不要把压缩理解为权限或脱敏。

## 本章小结

- DSH 把会话日志作为模型上下文的来源，模型请求由已提交事件派生，而不是由页面缓存拼装。
- 持久 `SessionEvent`、实时 `agent/*` 与客户端投影分工明确；只有持久事件能用于恢复和审计。
- JSONL 提供方默认以带校验和的 Zstandard 帧追加写入，当前 V4 文件为 `session.v4.jsonl.zstd`；恢复会在需要时追加 `session/end-seed`。
- 压缩保留完整日志，只改变后续模型可见的 surface；日志归档与上下文缩短不要混为一谈。

## 参考资料

1. [架构总览：会话日志](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/architecture.zh.md)
2. [Agent 轮次与步骤生命周期](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/agent-lifecycle.zh.md)
3. [会话子系统](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/session.zh.md)
4. [压缩（compaction）子系统](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/compaction.zh.md)
5. [JSONL 会话持久化包](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/session/session-persistence-jsonl/README.zh.md)
6. [Session 核心包](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/core/session/README.zh.md)
7. [V3 到 V4 会话格式迁移](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/session/session-format-v3-to-v4/README.zh.md)
8. [会话投影包](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/session/session-projection/README.zh.md)
9. [公开证据：DSH-504 会话日志与持久化隔离实测](../../../evidence/dsh504-session-persistence.txt)

## 章节导航

[← 上一篇：DSH-503 工具系统](../03-tool-pipeline/) ｜ [返回目录](../../../) ｜ [下一篇：DSH-505 多智能体运行时 →](../05-multi-agent-runtime/)
