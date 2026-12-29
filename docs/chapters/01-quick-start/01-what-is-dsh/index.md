---
layout: tutorial
title: "DSH-101 · 认识 DeepSeek Harness：定位、入口形态与能力边界"
description: "DeepSeek Harness 101 教程：认识 DeepSeek Harness：定位、入口形态与能力边界"
---

# DSH-101 · 认识 DeepSeek Harness：定位、入口形态与能力边界

> **文章状态：READY**  
> 任务编号：`DSH-101`｜所属模块：模块一 DSH 快速入门｜最后更新：2026-12-28  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

把 DeepSeek Harness（DSH）当作“给模型加一个输入框”，很快就会被 Profile、工具流水线、审批和会话日志这些名字带偏。它更接近一个围绕工作区运行的 agent harness：模型从外部接入，工具、权限、执行记录和扩展装配都在运行时里完成。本文用能力图、双轨流程图和一次真实 Web UI 启动，建立继续学习所需的边界。

## 学习目标

读完本章，你应当能够：

- 用官方术语说明 DSH 的定位，分清它、模型和界面之间的层次。
- 说出 0.4.0-rc.1 的主要能力域，解释可用性为什么取决于 Profile、Preset、插件与平台。
- 分别用任务视角和源码视角描述工作方式，知道后续模块如何衔接。

## 环境及版本说明

| 项目 | 本次记录 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；本机 `dsh --version` 实际输出。官方标签 `dsh-v0.4.0-rc.1` 对应 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`（Playwright `1.55.0` 无头截屏） |
| 验证状态 | **部分验证**：官方仓库文档、本机安装包文档与关键包说明已核对；Web UI 截图来自隔离环境实际启动；未配置模型凭据，未发起模型任务，也未逐项执行功能概览图中的全部能力 |
| 最后验证日期 | 2026-12-28 |

本文区分三层事实：`dsh --version` 与 Web UI 首屏是本次实测；功能与机制来自 0.4.0-rc.1 的官方文档和随包说明；模型调用、Office、自动电脑操作和 Schedule 未实际执行，只按文档描述。

## 核心内容

### 它是什么

DeepSeek Harness（`dsh`）是 DeepSeek AI 开发的开源 agent harness（智能体框架），基于“一切皆插件”的 Cordis 架构。官方仓库 [README](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/README.zh.md) 将它标注为开发者预览，提醒未来会出现破坏兼容性的变更，并要求运行前先读安全说明。

DSH 不是模型。模型经提供方接入，包括 DeepSeek 账号登录、DeepSeek API、内置第三方提供商，或按 OpenAI Chat Completions、OpenAI Responses、Anthropic Messages、Gemini API 等协议配置的自定义端点。Web UI、桌面端、CLI 以及 Python 和 TypeScript SDK 是主要入口，CLI 的随附 profile 还包括 `headless` 与 `acp`（Agent Client Protocol）。运行中的 `dsh` 是按序叠放 Profile 与 Bundle patch 层后的插件树；模型适配器、工具注册表、会话日志和驱动轮次的 AgentLoop 本身都是这棵树里的可替换插件。

### 它解决什么问题

DSH 要处理的不是“能否发出一次模型请求”，而是模型进入真实工作区后的持续执行与可控性：

- **推进任务。** 用 Turn 与 Step 组织“模型请求—工具执行—结果回填”的循环，直到没有待办。
- **约束并记录工具。** 调用先记 `tool/call`，再经过前置策略、守卫、执行与后置处理，最终形成 `tool/result`；审批、沙箱与工具检查各有位置。
- **支持回放与按需装配。** 追加式会话日志保存持久事实，模型请求从日志重建；Profile、Bundle、Preset 与插件决定某次启动的实际能力。

这些机制在[架构文档](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/architecture.zh.md)和[工具流水线](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-execution-pipeline.zh.md)中有直接说明。

### 当前版本的主要能力

图 1 按 0.4.0-rc.1 的官方说明整理能力域：中心是会话运行时，外围是入口、模型、工具、文档与桌面操作、扩展、协作和自动化。

![DeepSeek Harness 功能概览：以会话运行时为中心的能力域](imges/feature-overview.svg)

*图 1：DeepSeek Harness 0.4.0-rc.1 功能概览。连线表示能力关系，不表示调用顺序，也不表示每个 Profile 都会启用全部节点。图表源：[JSON](imges/archify/feature-overview.json)｜[Archify HTML 源（本地打开可交互）](imges/archify/feature-overview.html)。*

当前版本的主要功能包括：多入口的工作区与会话、可切换的模型提供方、文件/搜索/命令/网页/图像工具、计划与待办、Subagent 与 Agent Teams、Skills（技能）/插件/MCP、Office 文档工具、自动电脑操作，以及 Web Profile 的 Schedule 提醒。

这些是能力集合，不是默认配置清单。模型凭据要单独配置；发布的 Web Profile 自带 Schedule 宿主服务与自动化任务页面，但提醒工具只在 `standard`、`cordis`、`ptc` 等预设（Preset）中声明，`minimal` 与 `chat` 不声明；Office 要 `office` 技能、文档工具和运行库同时到位；自动电脑操作支持 macOS 14 及以上与 Windows 11 x64，不支持 WSL；macOS 需要辅助功能与屏幕录制权限，Windows 无需额外系统权限但需保持桌面解锁，两平台都必须按会话逐应用授权。

### 典型场景

- **代码仓库工作。** 用文件工具理解代码、做局部修改，用 Shell 运行测试或构建，再根据结果继续。
- **长任务与协作。** 用计划模式、Goal、待办管理长任务；Subagent 委派工作，Agent Teams 共享任务板。
- **文档与桌面应用。** 加载 `office` 技能处理 Word、PowerPoint、Excel；在支持的平台上授权后，也可以用自动电脑操作处理桌面应用。
- **定时提醒。** 通过 Web Profile 的“自动化任务”页面管理 Schedule，并让模型在支持相关工具的预设中创建或修改提醒。
- **对接外部能力。** 通过 MCP、插件扩展工具与服务，或用 CLI、Python 或 TypeScript SDK 把会话接入脚本和流水线。

### 主要技术特点

**插件树与可替换接缝（seam）。** Cordis 插件贡献服务、类型化事件和可逆副作用，注册随插件卸载而撤销；上文列出的模型、工具、日志与循环都由插件提供。能力按 Service Definition、Provider、Consumer 三角色形成 seam；把文件系统和进程提供方指向远程沙箱，Bash、PTY 和 LSP 也会随之迁移。

**Profile 与 Bundle 分层装配。** Profile 是 DSH home 中的具名组装，保存组合包列表和用户 patch；Bundle 是携带 patch 的 Cordis 配置分发单元。启动后有哪些工具、适配器和策略，取决于这些层如何叠加。

**会话日志与工具流水线是运行时的一部分。** 工具调用经过共享流水线，会话日志支撑重放、投影和恢复。

### 后续学习路线

本教程共六模块 30 篇，后续按以下路线展开：

| 模块 | 篇数 | 学习重点 |
| --- | --- | --- |
| 模块一：DSH 快速入门 | 5 | 从启动 Web UI、配置模型与凭据、建立工作区，到完成第一个可验证的代码任务 |
| 模块二：DSH 核心功能 | 6 | 文件与代码上下文、命令与后台任务、计划与 Goal、Subagent 与 Agent Teams、网页/图像/Office、Schedule |
| 模块三：DSH 扩展与定制 | 5 | Profile、Bundle 与插件管理，编写工具插件，Skills 与预设，MCP，自动电脑操作 |
| 模块四：DSH 项目实战 | 6 | 缺陷修复、团队重构、Office 报告、定时巡检、插件包和 Python SDK 流水线 |
| 模块五：DSH 技术架构与源码分析 | 5 | 插件树与装配、AgentLoop、工具系统、会话持久化、多智能体运行时 |
| 模块六：DSH 最佳实践 | 3 | 项目上下文设计、模型与成本策略、安全与可复现交付 |

建议先沿“模块一 → 模块二 → 模块三 → 模块四”走主线；模块五适合想读源码时学，模块六适合需要建立团队规范时学。完整篇目与前置关系见[路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)。

## 操作步骤

本节只做两件已在本机执行过的检查：确认 DSH 版本，以及在隔离目录中打开 Web UI。尚未安装 DSH 的读者可以先看[安装与首次启动](../02-install-and-launch/)，再回来复现本节。

### 1. 确认版本

在已安装 DSH 的终端中运行：

```sh
dsh --version
```

本次输出为：

```text
0.4.0-rc.1
```

### 2. 在隔离目录中启动 Web UI

以下命令在教程仓库根目录执行。它把本次运行的 DSH home（`DSH_HOME`，数据与 profile 根目录）、共享 agent 配置根目录（`DSH_AGENTS_HOME`）和工作目录都放在一次性的 `.tmp/` 下，并关闭遥测；常规使用只需运行 `dsh web`。

```sh
ROOT="$(pwd)"
mkdir -p .tmp/dsh-web-home .tmp/dsh-web-work .tmp/dsh-web-agents
cd .tmp/dsh-web-work

DSH_HOME="$ROOT/.tmp/dsh-web-home" \
DSH_AGENTS_HOME="$ROOT/.tmp/dsh-web-agents" \
DSH_TELEMETRY_DISABLED=1 \
dsh web --no-open --port 0
```

启动成功后会打印本机访问地址，格式如下（端口和访问令牌在这里脱敏）：

```text
dsh web: http://127.0.0.1:<端口>/?token=<已脱敏>
```

`--port 0` 让系统分配可用端口，`--no-open` 阻止自动打开浏览器；本次用 Playwright 驱动 Chrome 打开了这个地址。地址中的 token 是启动凭据，不应复制到文章、截图或问题报告。观察完成后按 `Ctrl+C` 停止服务；`.tmp/dsh-web-*` 是一次性目录，可整体删除。

## 技术原理

官方文档在描述 AgentLoop 时，先给出两个执行单位：一个 **Step** 是一次模型请求加上它调用的工具；一个 **Turn** 从 `turn/start` 开始，到 `turn/end` 结束，可以包含零个或多个 Step。AgentLoop 是推进轮次的默认驱动器。下面先展开关键路径；图 2 与读图说明见[下节“技术图表”](#技术图表)。

1. **开启并领取。** 默认驱动器（Driver）先记录 `turn/start`，再领取待处理的下一步输入和一条排队消息。
2. **组装并进入 Step。** 捕获模型选择与 ToolStep，组装系统提示和工具 schema，经 `agent/pre-step` 瀑布式事件（waterfall）决定是否接纳输入，再记录 `step/start`。
3. **请求模型。** `agent/request` 与 `prepareCall` 之后，系统写入必要消息与请求上下文，从日志派生并冻结本次请求，再经 `llm/stream` 调用模型。响应落为 `assistant/message` 或 `assistant/attempt`。
4. **执行工具并回填。** 响应带工具调用时，先记录 `tool/call`，再进入 `tools/pre-execute`（钩子、权限与沙箱；需要审批时进行一次性询问），通过单调守卫后，由 `tools/execute` 包裹工具主体，再经 `tools/post-execute`，最后写入 `tool/result`；无工具调用时跳过这一支。
5. **结算并继续。** 写入 `step/end`。工具还需要下一次请求，或新的下一步输入到达时，进入新的 Step；没有待办并自然停止时，先运行 `agent/turn-stopping` 串行终局检查，再记录 `turn/end`。

审批只决定这次询问是否放行，并不取消守卫与沙箱约束；未获允许的调用会跳过工具主体，拒绝结果仍沿工具结果链路回到会话。

这些事件名并不属于同一种东西。例如，`turn/*`、`step/*`、`request/header`、`request/context`、`system/message`、`user/message`、`assistant/message`、`assistant/attempt` 和 `tool/*` 等是持久会话事件；`agent/pre-step`、`agent/request`、`agent/request-finish`、`llm/stream` 及工具流水线的 waterfall 属于运行时扩展点，`agent/status`、`agent/assistant-stream` 等属于实时状态或流事件。图 2 把它们放在同一条源码轨上，只为标明关键节点，不表示它们都会写入会话日志。

需要可回放的文本记录时，应读取 `session/event`；`agent/*` 更适合观察和拦截正在发生的工作。这也是“模型可见即已记录”的工程含义：新的模型可见输入需要对应会话事件，不能只存在于实时回调里。

图 2 只保留关键路径。`agent/pre-step` 对首批输入的拒绝导致零 Step 的 Turn 关闭、请求失败与重试、上下文压缩、取消和错误恢复等分支没有展开。

## 技术图表

![DeepSeek Harness 整体工作流程图：上下两条轨道分别概括概念流程与 AgentLoop 源码级关键路径，每条轨道按列自上而下排列](imges/overall-workflow.svg)

*图 2：DeepSeek Harness 整体工作流程。上轨从用户与任务视角概括行为，下轨从 AgentLoop 的事件与 Step 视角描述关键路径。图表源：[JSON](imges/archify/overall-workflow.json)｜[Archify HTML 源（本地打开可交互）](imges/archify/overall-workflow.html)。*

读图时先确认轨道，再顺着箭头读条件。每条轨道的六个阶段按列自上而下排布：从左上角开始，读完当前列再进入右侧下一列，节点内的 01–06 标出阶段顺序。上轨是任务概念流程，可以跳过行动直接回答，也可以在检查后回到“决定下一步”，一个任务还可能跨多个 Turn；下轨是一个 Turn 内可重复的 Step 关键路径。两轨之间没有跨轨箭头，因为它们不是互相调用的组件，而是同一类工作的两种抽象。一个概念步骤可能对应多次模型请求、工具执行和审批，不能与源码节点一一等同。实线标出主干，虚线标出条件分支与回环。

## 实际案例

本案例只验证隔离环境中 Web UI 的真实启动与首屏，不是模型任务或功能遍历。

**输入与前置。** 验证机为 macOS 27.3.1 arm64，DSH CLI 为 `0.4.0-rc.1`。`DSH_HOME`、`DSH_AGENTS_HOME` 指向仓库 `.tmp/` 下的新目录，`DSH_TELEMETRY_DISABLED=1`，随后关闭自动打开浏览器；页面由 Playwright 的 Chrome 无头实例访问。

**操作。** 页面先显示 “Preview Notice”；点击 “Continue” 后出现要求登录或添加 API Key 的 “Get started” 对话框。本次点击关闭按钮，不提供账号和密钥。浏览器标签页标题为 “DeepSeek Harness”；关闭引导后的主区居中显示 “Into the Unknown”，旁边是 “Preview” 徽标；地址栏不保留 token。

![DSH Web UI 首屏：左侧为会话与工作区导航，中间为未配置模型的输入区域](imges/dsh-web-ui-first-run.png)

*图 3：DSH 0.4.0-rc.1 的 Web UI 首屏。隔离环境真实截图，1440×900；只关闭预览与登录引导，未配置模型凭据。采集记录：[dsh-web-capture.txt](../../../evidence/dsh-web-capture.txt)。*

**结果与边界。** 截图里可见左侧的 New Session、Plugins、Automation tasks、Workspaces，工作区列表中的 Default workspace，以及输入区的 Standard mode、Workspace Write 和 Select model；页面语言为英文。没有选择模型或配置凭据，因此“能看到这些控件”不等于“模型调用可用”。

还有一处观察与随包指南不同：[本机随包的 Web UI 指南](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/index.zh.md)称全新 Web UI 需先添加工作区，而本次隔离实例尚未执行添加操作，首屏已出现 Default workspace。本文没有继续隔离触发变量，只记录本次观察，不推广为所有首次启动的行为。

脱敏启动记录见 [dsh-web-startup-redacted.txt](../../../evidence/dsh-web-startup-redacted.txt)；启动服务已在截图后停止。

## 常见问题

### DSH 是 DeepSeek 模型的一部分吗？

不是。DSH 是承载模型调用与工作区操作的运行时，模型由提供方单独接入。DeepSeek 账号登录、DeepSeek API、第三方提供商和自定义端点都可以配置。

### 为什么装好 DSH 后，某些功能仍然用不了？

“代码库里有这项能力”和“当前会话具备它”是两回事。入口、Preset、已启用插件、模型凭据、运行库、操作系统和授权都会影响可用工具。例如没有模型凭据就无法发起请求，自动电脑操作需要支持的平台与授权。

## 本章小结

- DSH 是 DeepSeek AI 开发的开源 agent harness，基于 Cordis 的插件架构，当前处于开发者预览阶段；它不是模型，也不等同于某一个界面。
- 它把“模型调用—工具执行—权限与沙箱—会话记录—扩展装配”组织成可配置的运行时，解决模型进入真实工作区后的持续执行与可控性问题。
- 0.4.0-rc.1 的能力受 Profile、Preset、插件、模型与平台约束；工作方式应从任务概念和源码执行两层理解，不能逐项等同。本文实测只覆盖版本命令和 Web UI 首屏。

## 参考资料

以下官方资料均固定到本次核验的 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-28。

1. 版本基线：[`deepseek-ai/deepseek-harness` 的 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)。本机 `dsh --version` 为 `0.4.0-rc.1`，官方标签 `dsh-v0.4.0-rc.1` 指向该 commit。
2. 官方仓库：[README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/README.zh.md)，项目定位、开发者预览声明与运行方式。
3. 官方架构：[docs/architecture.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/architecture.zh.md)，Cordis、Profile 与 Bundle、核心包、轮次流程、事件与会话日志。
4. 生命周期：[docs/agent-lifecycle.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/agent-lifecycle.zh.md)，Turn 与 Step 的时序、持久事件与实时事件的区分。
5. 工具流水线：[docs/tool-execution-pipeline.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-execution-pipeline.zh.md)，`tool/call`、审批、守卫、沙箱与 `tool/result`。
6. 使用入口：[docs/user/guide/index.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/index.zh.md)；[docs/user/guide/providers.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/providers.zh.md)。
7. 工具与扩展：[docs/tool-catalog.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md)；[docs/subsystems/skills.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/skills.zh.md)。
8. 自动化与桌面：[docs/user/guide/schedule.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/schedule.zh.md)；[docs/user/guide/computer-use.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/computer-use.zh.md)。
9. 专业能力与接入：[`office` 技能说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/skill/skill-office/README.zh.md)；[MCP 外部服务指南](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/mcp-memory.zh.md)。
10. 协作与脚本接口：[Agent Teams 说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/agent-team.zh.md)；[Python SDK 指南](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/python-sdk.zh.md)。
11. 入口与账号：[随附 Profile 与组合包说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/official-bundles/README.zh.md)；[DeepSeek 账号模型提供方说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/llm/llm-deepseek-account/README.zh.md)。
12. 运行环境：[DSH home 与 agents home 解析](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/home-paths/README.zh.md)；[网络代理与遥测开关说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/network-proxy.zh.md)。
13. 本文实测记录：[Web UI 截图采集记录](../../../evidence/dsh-web-capture.txt)；[脱敏启动日志](../../../evidence/dsh-web-startup-redacted.txt)。

## 章节导航

上一篇：无 ｜ [返回目录](../../../) ｜ [下一篇 →](../02-install-and-launch/)
