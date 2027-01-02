---
layout: tutorial
title: "DSH-602 · 模型与成本策略：主模型、辅助模型、推理等级与数据边界"
description: "DeepSeek Harness 101 教程：模型与成本策略：主模型、辅助模型、推理等级与数据边界"
---

# DSH-602 · 模型与成本策略：主模型、辅助模型、推理等级与数据边界

> **文章状态：READY**  
> 任务编号：`DSH-602`｜所属模块：模块六 DSH 最佳实践｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

主模型决定当前对话用解释任务和工具调用，辅助模型承担标题、时间线报告、翻译或自动审查等“后台请求”。它们可以来自不同提供商，因而直接改变数据去向和费用。本文用两个回环脚本化测试模型验证请求路由：会话标题发给 `aux-demo` 并携带 `reasoning_effort: low`，对话正文发给 `primary-demo`；同时关闭 Session Log 上传，并读取上下文占用面板。所有结果都只说明 DSH 的路由和计数机制，不代表真实模型质量或账单。

## 学习目标

读完本章，你应当能够：

- 区分主模型与辅助模型，知道会话标题、时间线报告、翻译和自动审查的默认路由。
- 在 Models 设置和 Profile patch 中配置共享辅助模型、按任务覆盖与推理等级，并理解回退和失败条件。
- 读懂 `tokenUsage`、`contextPressure`、`contextBreakdown` 的用途，不把估算值当作供应商账单。
- 找到 Session Log 上传开关，区分“停止日志上传”和“停止业务请求发送给所选提供商”。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Python `3.12`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME`、临时工作区；本机回环 8808 上的脚本化网关 |
| 验证状态 | **部分验证**：实际启动脚本化 OpenAI 兼容网关，验证 `/v1/models`、主请求与标题请求的路由、非流式自检的零 usage；DSH 流式路径未收到 usage（界面显示 0）；在 DSH 中实际配置共享辅助模型和 `session-title` 任务覆盖，Models 页显示 `Controlled Auxiliary · Controlled Test Gateway` 与 `Low`；请求日志记录标题为 `aux-demo`、`reasoning_effort=low`，正文为 `primary-demo`；关闭上传开关后 profile 出现 `session-log-deepseek.enabled: false`；打开上下文面板读取分类估算。**未验证**真实 DeepSeek 或第三方推理、真实计费、automatic 候选解析、时间线/翻译/自动审查路由、推理等级不支持时的失败、真实 Session Log 上传载荷和遥测环境变量 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环上的脚本化受控测试模型：**不执行推理、assistant 文字为脚本、Usage 0 tok 非真实消耗**。主模型和辅助模型各对应同一个脚本网关中的一个模型 ID。所有凭据都是明确的测试占位值，未读取本机真实 profile 或真实 API Key。

## 核心内容

### 主模型是会话默认值，辅助模型是任务路由

新会话选择的主模型会成为后续新会话的默认值。已经发送过请求的会话在日志中记录了自己的模型，切换模型不会偷偷改写旧会话的归属。模型选择器中的推理等级与模型一起保存为新会话默认值；会话的模型归属以自身日志记录为准。

辅助模型处理会话标题、时间线报告以及使用所选模型的翻译，自动审查默认使用主模型。官方文档说明，`automatic` 按顺序查询候选的提供商与模型组合，默认优先账号或 API 密钥提供的 DeepSeek Flash；只有提供商不存在或列表中没有对应模型时才继续下一项，若都不匹配则使用主模型。适配器报错或推理失败会停止该任务，而不是悄悄换一个模型。

任务可以继承共享辅助模型、跟随主模型或固定到某个提供商和模型。标题的两种策略共用 `auxiliary-model-session-title` 这一偏好行。本次把共享模型固定为 `controlled-test/aux-demo`，并在 `session-title` 行显式选择 `auxiliary` 与 `low`；请求日志证实标题走了辅助模型。自动审查、时间线报告和翻译没有在本次实际触发。

### 推理等级由模型声明，任务覆盖优先

pi-ai 提供商可以在模型的 `reasoningEfforts` 中声明可选等级，并把菜单中的档位映射为发给协议的值。会话主模型在 UI 中选择；辅助模型有共享 `reasoningEffort`，任务还可单独覆盖。任务自己的等级优先；没有覆盖时，标题和翻译使用模型支持的最低等级，只有时间线报告和自动审查在跟随辅助模型时继承共享等级。若显式覆盖的等级不被模型支持，请求会在发送前失败；继承等级不受支持时，服务发出警告并保留适配器默认值。

本次两个测试模型都声明了 `off`、`low`、`high`。标题任务显式设为 `low`，脚本网关记录到 `reasoning_effort: low`；正文会话使用 `Off`，因此主请求未携带该字段。这个过程验证了路由与参数传递，不验证真实模型能否按该等级思考。

### 辅助请求会把内容发往别的提供方

辅助模型不是“免费的本地功能”。标题请求会发送用户消息内容；时间线报告会发送对话历史；使用所选模型的翻译会发送待翻译内容。即使主模型在本机或第三方，标题请求仍可能发给 DeepSeek。对数据去向敏感时，应同时检查主模型、辅助模型和各个任务覆盖，而不是只看主模型卡片。

**设置 → 通用设置 → 数据管理**中的 **Upload session log when using the official model API** 默认开启。开启时，符合条件的 DeepSeek 请求可能携带活跃会话 ID、会话事件和环境信息；标题、时间线报告和自动审查都可能触发。关闭后额外日志上传停止，但各项任务仍会向所选提供商发送自身输入。两者是独立边界。

本次在隔离实例中把该开关关闭，profile 写入：

```yaml
- id: session-log-deepseek
  name: "@deepseek-ai/dsh-session-log-deepseek"
  config:
    enabled: false
```

因为本轮只调用了本地脚本网关，没有产生 DeepSeek 请求，所以这里只验证了配置写入与界面状态，没有验证实际上传内容或拦截效果。`DSH_TELEMETRY_DISABLED=1`、`DSH_TELEMETRY_MODE` 与 Session Log 上传是相关但不同的控制面；本次仅设置启动环境的 `DSH_TELEMETRY_DISABLED=1`，未单独验证遥测模式。

### 上下文与用量的三个投影

`dsh-token-meter` 通过回放持久会话日志计算，不调用模型，也不增加模型可见内容。`tokenUsage` 汇总持久日志中的输入、输出、缓存读写用量；`contextPressure` 给出最新供应商报告的提示大小、下一次请求的预估与上下文窗口；`contextBreakdown` 将当前可见内容按系统提示、工具定义、消息分类估算。只有最新一次成功调用的请求包与当前测量信封完全匹配时，供应商用量才会被复用。

界面中的百分比、分类和 `Usage 0 tok` 都应分别解读。分类值使用固定启发式估算，不能当成账单；用量与上下文压力也可能来自不同的锚点。官方特别指出压缩决策读取内部的 `measure()`，不由界面百分比驱动。研究夹具的非流式路径与非流式自检返回 `prompt_tokens=0`、`completion_tokens=0`、`total_tokens=0`；最终示例网关的流式分支没有携带 usage，因此 DSH 界面显示 `Usage 0 tok`（未收到 usage）。上下文面板仍显示分类估算，这不是真实计费记录。

## 操作步骤

### 前置条件

- 已完成 [DSH-104](../../01-quick-start/04-configure-models/) 与 [DSH-301](../../03-extension/01-profiles-and-plugin-management/)。
- 使用隔离的 `DSH_HOME` 与测试占位凭据；不要覆盖真实 profile 的 `llm-pi-ai` 或辅助模型配置。
- 本章示例需要 Python 3。

### 1. 运行脚本化网关自检

在示例目录执行：

```sh
cd chapters/06-best-practices/02-models-and-cost/examples
python3 verify-gateway.py
```

本次实际输出：

```text
models: primary-demo,aux-demo
title route: aux-demo -> 辅助模型路由验证
main route: primary-demo -> 本地脚本化测试网关的固定回复（不执行推理）：请求 model=primary-demo。
usage: 0 tok (scripted fixture, not real consumption)
OK: scripted gateway routes and zero usage verified.
```

这个脚本只在回环地址启动临时端口，不调用真实提供商。

### 2. 启动网关并叠加两份隔离配置

先在一个终端启动网关，`--log` 指向临时目录；再在另一个终端启动 DSH：

```sh
python3 local-test-gateway.py --port 8808 --log /tmp/dsh602-gateway.jsonl
```

```sh
DSH_HOME=/tmp/dsh602-home DSH_AGENTS_HOME=/tmp/dsh602-agents HOME=/tmp/dsh602-home \
DSH_TELEMETRY_DISABLED=1 CONTROLLED_TEST_MODEL_API_KEY=test-placeholder \
dsh --profile web --patch provider.patch.yml --patch auxiliary.patch.yml --no-open --port 8802
```

`provider.patch.yml` 声明 `Controlled Test Gateway` 与两个模型；`auxiliary.patch.yml` 设置共享辅助模型与标题任务覆盖。两个 patch 都按目标条目替换整段配置，不要直接拼到已有真实 profile 上。

### 3. 在 Models 页核对辅助模型

打开 **Settings → Models**，应看到 `Controlled Test Gateway` 的 Custom 条目，以及 Auxiliary models 下的 `Controlled Auxiliary · Controlled Test Gateway`、`Low`。点击右侧推理等级可查看可选值；本次未从该菜单改值，而是由隔离 patch 设定。DeepSeek API 仍显示 API key missing，说明没有使用真实官方凭据；测试提供商旁的状态点仅来自本地配置。

### 4. 关闭 Session Log 上传

进入 **Settings → General → Data management**，关闭 **Upload session log when using the official model API**。页面出现 `Preference saved`，profile 写入 `session-log-deepseek.enabled: false`。这个开关只影响符合条件的官方模型 API 额外日志上传，不会停止标题或正文请求本身。

### 5. 发送消息并核对路由

选择 `Controlled Primary`，在隔离工作区发送一条普通消息。会话标题由辅助模型生成，正文由主模型返回；网关日志应包含以下两条记录（并发下顺序可能交换）：

```text
title: requested_model=aux-demo, is_title_request=true, reasoning_effort=low
main:  requested_model=primary-demo, is_title_request=false, reasoning_effort=null
```

研究运行与最终示例运行都记录到这两个路由；最终运行的并发顺序是先正文、后标题。最终示例的 `Usage 0 tok` 表示流式响应未携带 usage；研究夹具与非流式自检才显式返回零用量，均不能用于估算真实成本。

### 6. 读取上下文面板

点击输入区左下角的上下文百分比，打开面板。本次显示 `0% of context used`、`~20 / 64K`，分类为 System prompt `~1.6K`、Tool definitions `~8.2K`、Messages `~1.1K`。这些是启发式估算，不是供应商账单；分类值与总压力使用不同算法，不要求相加等于总数。

## 技术图表

![Models 页面中的辅助模型设置](images/01-auxiliary-model-settings.png)

*图 1：隔离实例的 Models 页面。DeepSeek API 显示 API key missing；Controlled Test Gateway 为 Custom 测试路由；Default auxiliary model 显示 Controlled Auxiliary · Cont… 与 Low。测试提供商旁的绿色状态点来自本地占位配置，不是真实凭据校验或模型可用性证明。*

![关闭 Session Log 上传开关](images/02-session-log-upload-off.png)

*图 2：General 的 Data management 区域。`Upload session log when using the official model API` 已关闭，随后隔离 profile 的 `session-log-deepseek.enabled` 为 `false`。关闭上传不会停止任务自身的模型请求。*

![研究运行：主模型固定回复与 Usage 0 tok](images/03-auxiliary-title-and-usage.png)

*图 3：一次隔离会话的 Chat 局部（研究运行）。用户要求简短回答；脚本化回复显示“主模型请求命中了 primary-demo”，底部为 `Usage 0 tok`。这张裁切不含侧栏与标题；标题路由和两条请求由网关日志与公开证据确认。最终示例的固定回复措辞略有不同。*

![上下文占用面板](images/04-context-breakdown.png)

*图 4：上下文面板显示 `0% of context used`、`~20 / 64K`，以及 System prompt、Tool definitions、Messages 的分类估算。它们是估算值，不是账单；本次 DSH 流式路径未收到 usage，界面显示 0。*

## 实际案例

案例先运行示例网关的自检，再用 `provider.patch.yml` 与 `auxiliary.patch.yml` 启动全新的隔离 DSH。Models 页确认共享辅助模型为 `Controlled Auxiliary`、等级 `Low`；随后关闭 Session Log 上传。选择 `Controlled Primary` 并发送一条不敏感消息后，网关日志记录两个请求：标题请求发往 `aux-demo`，`is_title_request=true`、`reasoning_effort=low`；正文请求发往 `primary-demo`，`is_title_request=false`、没有推理参数。界面正文来自脚本网关，标题也由脚本化标题请求生成；`Usage 0 tok` 表示最终示例流式路径未收到 usage，研究夹具/非流式自检才显式返回零。

这个案例证明了：主请求与标题请求可以按隔离配置走不同模型，任务覆盖的推理等级会到达请求，上传开关会写入隔离 profile，上下文面板会显示分类估算。它不能证明：真实模型能处理这些参数、`automatic` 的候选选择、时间线与自动审查的路由、真实官方 API 上传、真实账单或成本节省比例。生产使用前应以自己的提供商目录和账单为准，并分别核对主模型、辅助模型与 Session Log 的数据边界。

## 常见问题

### 为什么标题请求走了辅助模型，正文却走了主模型？

这是设计行为。辅助模型专门承担标题等后台任务；正文由当前会话选择的主模型处理。若希望标题使用主模型，可在插件设置中为该任务选择 `Use primary model`，或在对应 `auxiliary-model-<task>` 行设置 `model: primary`。本次没有改这一默认，而是显式固定到辅助模型。

### 关闭 Session Log 上传后，内容还会离开本机吗？

会，取决于你的模型路由。业务请求仍会发给所选主模型和辅助模型；关闭的只是符合条件时附加的官方模型 API Session Log 上传。如果辅助模型是另一家提供商，标题请求仍可能把用户内容发过去。要减少数据外发，需要同时调整各任务模型、提供商选择和发送内容本身。

### 为什么用量显示 0，上下文却显示几千 token？

本案例的最终示例网关流式响应没有携带 usage，所以供应商用量投影显示 0（研究夹具/非流式自检显式返回零）；上下文面板使用固定的字符启发式估算当前可见内容，因此仍会显示系统提示、工具定义和消息的估算分类。两者来源不同。真实提供商也会出现缓存、重试或多尝试用量，不能把界面上的一个数字直接当作账单。

## 本章小结

- 主模型决定会话正文；辅助模型承担标题、时间线、翻译等任务，自动审查默认走主模型；任务覆盖可以改变路由和推理等级。
- 本次实际验证：标题 `aux-demo` 携带 `low`，正文 `primary-demo`、`Off`；路由由脚本网关日志确认，不是真实推理。
- 关闭 Session Log 上传只停止额外日志，不会停止业务请求；共享辅助模型、按任务模型和主模型应一起检查。
- 上下文分类与使用量是不同来源的估算或报告，`Usage 0 tok` 不是账单；压缩与验收应看对应内部计量和真实请求证据。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 用户指南：[docs/user/guide/providers.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/providers.zh.md) 与 [docs/user/guide/network-proxy.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/network-proxy.zh.md)。
3. 辅助模型：[packages/llm/auxiliary-model/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/llm/auxiliary-model/README.zh.md)。
4. 计量投影：[packages/llm/token-meter/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/llm/token-meter/README.zh.md)；提供商与推理等级：[packages/llm/llm-pi-ai/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/llm/llm-pi-ai/README.zh.md)。
5. 本文实测：[docs/evidence/dsh602-models-and-cost.txt](../../../evidence/dsh602-models-and-cost.txt)；脚本网关与配置：[examples](https://github.com/java2coffee/deepseek-harness-101/tree/main/chapters/06-best-practices/02-models-and-cost/examples)，运行说明：[examples/README.md](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/06-best-practices/02-models-and-cost/examples/README.md)。

## 章节导航

[← 上一篇](../01-project-context/) ｜ [返回目录](../../../) ｜ [下一篇 →](../03-security-and-reproducibility/)
