---
layout: tutorial
title: "DSH-501 · 整体架构：Cordis 插件树、Profile 与 Bundle"
description: "DeepSeek Harness 101 教程：整体架构：Cordis 插件树、Profile 与 Bundle"
---

# DSH-501 · 整体架构：Cordis 插件树、Profile 与 Bundle

> **文章状态：READY**  
> 任务编号：`DSH-501`｜所属模块：模块五 DSH 技术架构与源码分析｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

读 DSH 源码时，最容易犯的错误是先找一个“核心”，再把它周围的模块当作插件。官方架构文档给出的图景相反：Cordis 是底层的插件框架，模型适配器、工具注册表、会话日志和 agent loop 本身都是插件，都可以从配置替换。要理解一个正在运行的 DSH，需要同时看清两件事：启动时如何把 Profile 与 Bundle 叠加成插件树，以及这棵树最终提供了哪些 `ctx` 服务和事件。

## 学习目标

- 解释“一切皆插件”在 DSH 中的具体含义：服务、事件与可逆副作用。
- 区分 Profile、Bundle、用户 patch 与 `--patch` overlay，并说明每层谁覆盖谁。
- 对照官方核心包表，说出 Session、System Prompt、Tools、Agent、Agent Loop 与 LLM 的职责及 `ctx` 键。
- 会用 `--dump-config` 读最终配置树和来源注释，而不是只读单个 YAML 文件。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 与临时工作区 |
| 验证状态 | **部分验证**：在隔离环境执行 `dsh --profile web --dump-config`（退出码 0、输出 1416 行）；在真实 Web UI 中由受控测试模型发起 4 次 `read`，用工具详情核对固定 commit 的官方文档与源码。未验证 HMR 热更新、插件安装/卸载、桌面应用与运行时动态注册 |
| 模型侧边界 | 模型侧为本机回环上的脚本化受控测试模型，不执行推理；界面内 assistant 文字为脚本；`Usage 0 tok` 不代表真实 token 消耗 |
| 最后验证日期 | 2026-12-29 |

本文界面截图来自隔离 Web 会话。模型侧是本机回环上的脚本化受控测试模型，只按脚本发起 `read` 调用，不执行推理；截图里的 assistant 文字是脚本内容，`Usage 0 tok` 不代表真实 token 消耗。官方文档与源码摘录按固定 commit 复制到临时工作区，再由 DSH 的真实 `read` 工具读取。

## 核心内容

### 一切都是插件

官方 `docs/architecture.zh.md` 把 Cordis 描述为 dsh 底层的框架：插件向共享上下文贡献服务、类型化事件和可逆的副作用；产品的每一部分都是插件，“因此每个都可以从配置替换”。文档还强调，不存在需要打补丁的特权内核：扩展 dsh 的方式是把插件挂载到其他插件旁边，而各项注册都是副作用，会在其插件卸载时撤销。理解这一点后，再看“工具注册表”或“会话日志”，它们就只是某个插件提供的服务，而不是不可替换的内核模块。

### Profile、Bundle 与两者的分工

**Profile** 是存放在 Harness home 中的具名组装：它列出自己叠放的组合包，存放自己安装的树外插件，并保存用户自己的 `cordis.patch.yml`。**Bundle（组合包）** 是 Cordis 配置项及其挂载代码的分发格式。两者都在各自的 `package.json` 里用 `dsh` 字段声明：`dsh.profile` 列出 profile 的组合包，`dsh.bundle` 指向组合包的 patch 文件。官方用户文档把分工说得很直接：组合包是作者编写并分发的东西，profile 是用户用 `dsh --profile <name>` 启动的东西，“没有东西同时是两者”。

多数随附 profile 在 `@deepseek-ai/dsh-base` 之上叠放应用模式组合包。`dsh-base` 提供模型适配器、工具、持久化、沙箱与审批策略、设置、凭据、遥测以及插件管理器。`@deepseek-ai/dsh-official-bundles` 维护随附 profile 与组合包元组的权威列表；其 `src/bundles.ts` 中的 `PROFILE_TEMPLATES` 显示，`web` 的 bundles 是 `@deepseek-ai/dsh-base` 与 `@deepseek-ai/dsh-web-app`，而 `sdk-minimal` 只列 `@deepseek-ai/dsh-sdk-minimal`。这解释了为什么同一个“Web 应用”既能复用基础能力，又能叠加自己的 patch。

### 层的顺序与覆盖语义

生效配置在空根之上按以下顺序逐层组合（官方 `docs/user/develop/basic/publish.zh.md`）：

1. profile 的 `dsh.profile.bundles` 列表所列的各个组合包 patch，按列表顺序——先是 `@deepseek-ai/dsh-base`，然后是每个已安装组合包，按其加入顺序。
2. profile 自己的 `cordis.patch.yml`。
3. home 级的 `$DSH_HOME/cordis.patch.yml`——各 profile 共享的机器本地偏好。
4. 每个 `--patch <path>` overlay，按 argv 顺序。

后应用的层按行胜出，而且 patch **替换目标行的整个 `config` 值**，不是深度合并各键。因此要覆盖一行，必须重述该行需要的每一个键，而不只是写改动的那一个；用户可以在自己 profile 的 `cordis.patch.yml` 中覆盖组合包的行，无需改动组合包本身。最终 YAML 组合也决定 `dsh-hmr` 是否监视配置；未启用时，更改要在重启后生效。

### 核心包地图

官方核心包表给出了包、职责与 `ctx` 键的对应关系，这是从源码定位能力的入口：

| 包 | 职责 | `ctx` 键 |
| --- | --- | --- |
| `core/session`、`core/session-store`、`core/session-data` | `SessionEvent` 定义；仅追加的日志和内存存储；Session data seam | `ctx.sessions`、`ctx.sessionData` |
| `core/system-prompt` | 提示词片段与工具 schema 的组装 | `ctx.systemPrompt` |
| `core/tools` | 作用域化的工具注册表和带把关的执行流水线 | `ctx.tools` |
| `core/agent` | `Agent` 接口、活跃 agent 注册表和 `agent/*` 事件 | `ctx.agents` |
| `core/agent-loop` | 默认驱动器及其向 `ctx.agents` 注册的工厂 | `ctx.agentLoop` |
| `core/scope` | 按 agent 划分作用域的注册原语 | 库，无 `ctx` 键 |
| `llm/llm` | 消息与流式词汇表，以及适配器 seam | `ctx.llm` |

事件按三个域划分：会追加到日志、经 `session/event` 广播的**会话事件**；携带活跃 Agent、用于观察或拦截进行中工作的 **`agent/*` 事件**；以及无需导入循环即可向某个 seam 附加策略和适配器的**能力事件**（如 `fs/*`、`tools/*`）。文档把这些可替换能力称为 **seam**：一个 Service Definition、一个 Service Provider 和一个 Consumer（通常是面向模型的工具）共同组成一项能力，新增能力时三者要一并设计。

## 技术原理

插件树不是运行时临时拼出来的“默认值加覆盖”，而是启动时对一组 Cordis 配置条目按层应用 patch 的结果。每一行有 `id`、`name`，可选 `config` 与 `disabled`；后面的层按 `id` 命中前面的行，整行 config 被替换，所以同一行在不同 profile 下的 `config` 可能完全不同。这也解释了为什么判断某项能力是否启用，不能只看某个 bundle 里写了什么，而要看最终输出里那一行的 `disabled` 与 `config`。

官方给出的检查命令是：

```sh
dsh --profile web --dump-config
```

它会打印该 profile 的配置树，而打印出的任何条目都可以由用户自己的 patch 替换。输出中带 `# ==` 的注释标出其下各行的来源层；例如 `# == @deepseek-ai/dsh-base, patched by @deepseek-ai/dsh-web-app` 表示这一行来自基础组合包，又被 Web 应用组合包改写过。阅读导出结果还要注意：最终配置树既包含顶层插件行，也包含 agent preset 内部的嵌套插件行（如 `preset-standard`），所以一个会话实际加载的插件不能只统计顶层 `- id:` 的数量。

桌面端与 CLI 共享核心，但入口与 profile 载体不同。官方说明 Electron 桌面应用在签名资源中携带精确匹配的 dsh 生产运行时，并拥有保留的 `$DSH_HOME/profiles/desktop`；桌面与 npm CLI 共享产品数据，但包、启用选择与锁文件保持独立。桌面默认监听系统分配的端口，profile 配置可覆盖。阅读源码时，先确认版本、入口和实际组合，再进入包内部，否则很容易把桌面与 CLI 的差异误当成两套实现。

## 技术图表

![Cordis 段落与无特权内核](images/01-cordis-all-plugins.png)

*图 1：隔离会话中 `read` 工具详情。右侧 Payload 为 `architecture.zh.md` 的 `offset=7`、`limit=5`；Result 显示第 7–11 行，即 “`## Cordis`” 段落与“不存在需要打补丁的特权内核……”一句。裁切只显示工具结果窗口内的内容，完整读取记录见 [公开证据](../../../evidence/dsh501-cordis-profile-bundle.txt)。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

![核心包表的后四行](images/02-core-packages.png)

*图 2：同一会话读取 `architecture.zh.md` 第 56–59 行的工具详情：核心包表中的 `core/agent`、`core/agent-loop`、`core/scope` 与 `llm/llm` 四行及其 `ctx` 键（`ctx.agents`、`ctx.agentLoop`、无 `ctx` 键、`ctx.llm`）。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

![配置加载顺序](images/03-config-layer-order.png)

*图 3：读取 `publish.zh.md` 的工具详情，Payload 为 `offset=118`、`limit=20`；工具结果窗口可见第 118–124 行，显示“加载顺序”一节的开头：第 118 行是移除插件的说明，第 120 行是标题，第 122 行开始说明“生效配置在空根之上按以下顺序逐层组合”，第 124 行是组合包层。其余层次与覆盖语义见正文与公开证据。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

![Profile 组合包模板](images/04-profile-bundle-templates.png)

*图 4：读取 `bundles.ts` 的工具详情，Payload 为 `offset=9`、`limit=14`，工具结果窗口可见第 9–15 行。`PROFILE_TEMPLATES` 的 `acp` 为 `dsh-base` + `dsh-acp-app`，`web` 为 `dsh-base` + `dsh-web-app`；后续模板在工具结果窗口之外。截图来自脚本化受控测试模型会话，不执行推理；assistant 文字为脚本，`Usage 0 tok` 不代表真实 token 消耗。*

## 实际案例

在隔离环境中用全新的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME` 和临时工作目录执行配置导出，没有读取本机真实 profile，也没有使用真实模型凭据：

```bash
BASE=/tmp/dsh501-dump
mkdir -p "$BASE" "$BASE/home" "$BASE/dsh-home" "$BASE/agents"
env -u DEEPSEEK_API_KEY -u OPENAI_API_KEY -u ANTHROPIC_API_KEY \
  HOME="$BASE/home" DSH_HOME="$BASE/dsh-home" DSH_AGENTS_HOME="$BASE/agents" \
  DSH_TELEMETRY_DISABLED=1 \
  dsh --profile web --dump-config > "$BASE/dump-config.out" 2> "$BASE/dump-config.err"
```

实际结果：退出码 0，`dump-config.out` 共 1416 行，`dump-config.err` 为空。输出首行是 `# == @deepseek-ai/dsh-base`；其中同时出现由 Web 应用组合包改写过的行，例如：

```text
# == @deepseek-ai/dsh-base, patched by @deepseek-ai/dsh-web-app
- id: tool-web
  name: '@deepseek-ai/dsh-tool-web'
  config:
    fetch: true
    searchTimeoutMs: 60000
  disabled: true
# == @deepseek-ai/dsh-base
- id: tools
  name: '@deepseek-ai/dsh-tools'
- id: tool-registry-native
  name: '@deepseek-ai/dsh-tool-registry-native'
- id: tool-registry-ptc
  name: '@deepseek-ai/dsh-tool-registry-ptc'
  disabled: true
```

这份输出给出两条可核对的事实。第一，`tools`、`tool-registry-native` 等行确实存在，且都标着来源 `@deepseek-ai/dsh-base`；`tool-registry-ptc` 在该配置中 `disabled: true`。第二，`tool-web` 行同时带着 Web 应用组合包的改写注释与 `disabled: true`，说明“组合包里出现过”不等于“最终环境启用”。把配置行映射回核心包，可得到 `tools` → `@deepseek-ai/dsh-tools` → `ctx.tools`、`system-prompt` → `ctx.systemPrompt`、`agent-loop` → `ctx.agentLoop`、`session` → `@deepseek-ai/dsh-session-store` → `ctx.sessions`、`llm` → `ctx.llm` 这样的定位链。

界面侧，受控测试模型在隔离会话中发出了 4 次 `read`，读取的是固定 commit 的三个官方文件（`architecture.zh.md`、`publish.zh.md`、`bundles.ts`）；图 1 至图 4 即这四次的工具详情。这能证明官方摘录与工具详情展示、最终配置树导出可以相互印证。未验证的是：`--dump-config` 是否包含运行时动态注册、HMR 行为、`dsh plugin add/remove` 后的层变化，以及桌面端 profile。不要把这份导出的行数当作插件数量或性能指标。

## 本章小结

- DSH 没有需要打补丁的特权内核；服务、事件与注册都是插件副作用，卸载时撤销。
- Profile 声明组合包，Bundle 提供一层 patch；层顺序是 profile bundles、profile patch、home patch、`--patch`，后者按行胜出并替换整个 `config`。
- 核心包通过 `ctx` 键协作；事件分为持久会话事件、Agent 事件与能力事件。
- 判断实际生效的插件用 `dsh --profile <name> --dump-config`，并阅读 `# ==` 来源注释；不要只看单个 YAML 或 bundle 清单。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 架构总览：[docs/architecture.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/architecture.zh.md) 的 Cordis、Profile 与组合包、应用启动、核心包、事件与能力 seam。
3. 打包与加载顺序：[docs/user/develop/basic/publish.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/publish.zh.md) 的“两个概念，两种 manifest”“加载顺序”。
4. 随附 profile 模板：[packages/util/official-bundles/src/bundles.ts](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/official-bundles/src/bundles.ts)。
5. 权威组合包列表：[packages/util/official-bundles/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/official-bundles/README.zh.md)。
6. 本文实测：[dsh501-cordis-profile-bundle.txt](../../../evidence/dsh501-cordis-profile-bundle.txt)。

## 章节导航

[← 上一篇](../../04-projects/07-python-sdk-pipeline/) ｜ [返回目录](../../../) ｜ [下一篇 →](../02-agent-loop-turn/)
