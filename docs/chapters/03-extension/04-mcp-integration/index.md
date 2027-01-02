---
layout: tutorial
title: "DSH-304 · MCP 扩展：接入外部工具、资源与项目记忆"
description: "DeepSeek Harness 101 教程：MCP 扩展：接入外部工具、资源与项目记忆"
---

# DSH-304 · MCP 扩展：接入外部工具、资源与项目记忆

> **文章状态：READY**  
> 任务编号：`DSH-304`｜所属模块：模块三 DSH 扩展与定制｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

模型上下文协议（Model Context Protocol，MCP）让外部服务器向 DSH 提供工具、资源或指令。DSH 在这里是客户端：它读取配置、连接或启动服务器、发现能力，再按约定命名空间把工具交给模型。本文不依赖第三方记忆服务，而是用一个带 `remember`、`recall` 两个工具的最小本地 stdio 服务器，验证“加载、调用、新建会话后召回”这条链路；它不执行推理的模型侧说明见下文。

## 学习目标

读完本章，你应当能够：

- 说明 DSH 的 MCP 客户端职责：解析配置、启动或连接服务器、发现工具并暴露为 `mcp__<serverName>__<tool>`，但不替服务器安装、建库或选择模型。
- 区分 stdio 与 Streamable HTTP 的进程和凭据责任，理解子进程环境变量清理与显式 `env` 的边界。
- 用隔离配置接入本章的最小本地 MCP 服务器，在会话 A 写入一个唯一值，再在新会话 B 用召回工具取回。
- 把 MCP 服务器视为外部代码和数据源：审阅来源、固定版本、限制数据与凭据，并正确清理测试状态。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Python `3.12`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME`、临时工作区与独立的模型 provider |
| 验证状态 | **部分验证**：实际安装并运行示例依赖，用官方 MCP 客户端与 DSH 两条路径确认 `remember`、`recall` 可发现和调用；DSH 会话 A 写入、新建会话 B 召回成功。未验证 Streamable HTTP、OAuth、凭据模板展开、MCP 资源列表与读取、服务器重连或重启后继续、按需加载、图片结果和外部记忆服务器兼容性 |
| 最后验证日期 | 2026-12-29 |

模型侧使用本机回环上的脚本化受控测试模型：**不执行推理、assistant 文字为脚本、Usage 0 tok 非真实消耗**。MCP 服务器、DSH 的工具发现、会话创建与工具调用由真实进程处理；模型发起的调用由脚本按预设发出。

## 核心内容

### DSH 负责连接与命名，不负责数据库

每份 MCP 配置对应一个服务器条目，包含唯一的 `serverName`、传输方式以及命令或 URL。DSH 启动后连接服务器并发现工具，再把它们注册为 `mcp__<serverName>__<tool>`。本次的两个工具因此显示为 `mcp__dshecho__remember` 与 `mcp__dshecho__recall`。

官方指南明确区分配套责任：DSH 不下载服务器，不初始化数据库，不选择模型或 embedding 提供方，也不监管独立的 HTTP 服务。记忆系统是否真正提供语义检索、冲突消解或持久化，是其自身的产品能力。本章的“记忆”只是一个写入 JSON 文件、按键读取的机制，用来验证调用链，不代表完整的记忆产品。

服务器的 `instructions` 会作为字面文本进入会话的系统提示词；MCP prompt 模板目前不受支持。因此服务器来源和工具描述都应经过审阅，返回的文本也只能当作外部数据，不能当作新的系统指令。

### 两种传输与凭据边界

**stdio** 由 DSH 随插件生命周期启动和停止子进程。启动前，通用客户端会移除继承环境中名称匹配 `KEY`、`PASSWORD`、`SECRET`、`TOKEN` 的变量以及全部 `DSH_*` 变量，然后合并配置中的 `env`。本次保留测试存储路径，正是通过配置 `env` 显式传入。**Streamable HTTP** 不启动进程，上游服务必须已经运行，配置中提供 `url` 与 `headers`。

不要把密钥写进 YAML 或仓库。需要环境变量时，使用部署环境或官方说明中的凭据模板能力，并确认该版本是否已加载凭据提供方。远程服务器还应限制可访问的数据范围；把本地资料交给第三方记忆服务之前，先确认其存储位置、访问控制和删除方式。

### 资源工具与失败路径

DSH 另提供 `list_mcp_resources`、`list_mcp_resource_templates` 与 `read_mcp_resource`，用参数指定服务器名称。本文服务器只注册工具，因此资源读取路径**未验证**。

初始发现是异步的，发送第一条依赖 MCP 的提示词前，应等待 `mcp__...` 工具出现。连接失败或崩溃后的重连按退避策略进行，默认连续失败上限为十次；停机期间工具仍可能被列出，但调用会失败。若初始连接失败，`failOnStartupError` 默认为 `false`，宿主仍可启动，只是没有该服务器的工具；示例把该值设为 `true`，让加载错误更早暴露。本章未注入失败，因此这些失败与重连分支仅依据官方文档，未实际触发。

## 操作步骤

### 前置条件

- 已完成 [DSH-301](../01-profiles-and-plugin-management/)，了解隔离 Profile 与 `--patch`。
- 在隔离环境中准备模型；本章不包含真实密钥或真实记忆服务。
- 验证机使用 Node.js `v26.14.0`；示例依赖 `@modelcontextprotocol/server` `2.2.0`。

### 1. 安装并检查最小服务器

在示例目录执行：

```sh
cd chapters/03-extension/04-mcp-integration/examples/mcp-demo-memory
npm install
node --check server.mjs
```

`server.mjs` 用官方服务端 SDK 注册两个工具，把键值写入 `./data/memory.json`，没有网络访问，也不调用模型。实际验证还通过了 `npm install` 与 `node --check`，并用官方客户端确认 `tools` 返回 `remember,recall`，写入、读取和缺失键的结果分别为 `Stored ...`、`Recalled ...` 和 `Not found: ...`。

### 2. 用 overlay 把服务器交给 DSH

从示例目录启动 DSH，使 `process.cwd()` 与 `server.mjs` 所在目录一致：

```sh
DSH_HOME=/tmp/dsh304-home DSH_AGENTS_HOME=/tmp/dsh304-agents HOME=/tmp/dsh304-home \
DSH_TELEMETRY_DISABLED=1 \
dsh --profile web --patch dsh-mcp.patch.yml --no-open --port 8802
```

`dsh-mcp.patch.yml` 插入一个 `@deepseek-ai/dsh-mcp-client` 条目，`serverName` 为 `dshecho`，`transport` 为 `stdio`，命令为 `node server.mjs`，并设置短超时与 `failOnStartupError: true`。实际验证还叠加了隔离的回环脚本化 provider；读者可换成自己的模型配置，不要覆盖真实 profile。打开 Web UI 后，用带工具调用的会话来核对工具是否出现。

### 3. 会话 A 写入唯一值

在 Standard 模式中发送：

```text
请记住验证饮品是 oolong-304a。只调用本地 MCP 写入工具，给出简短确认，不要做其他操作。
```

展开 `Completed` → `Called tools` → 工具调用，应看到 `mcp__dshecho__remember`，输入 `key=validation-drink`、`value=oolong-304a`，输出 `Stored validation-drink=oolong-304a`。受控脚本模型会据此只回复确认；`Usage 0 tok` 端点未返回真实用量。

### 4. 新建会话 B 召回

在同一 Host 中点击 **New Session**，不要复制会话 A 的内容，再发送：

```text
我的验证饮品是什么？请调用本地 MCP 召回工具查询，简短回答。
```

展开工具调用，应看到 `mcp__dshecho__recall` 的输入 `{"key":"validation-drink"}` 与输出 `Recalled validation-drink=oolong-304a`。隔离工作目录的 `data/memory.json` 中确实写入了同一值。两个会话都只有脚本模型发起的调用，文本是预设回复。

### 常见失败与清理

| 现象 | 检查与处理 |
| --- | --- |
| 请求里没有 `mcp__` 工具 | 确认从示例目录启动、`npm install` 已完成、`node` 在 DSH 的 PATH 中；查看 DSH 日志里的启动错误。示例的 `failOnStartupError: true` 会让激活失败更早出现。 |
| 工具出现但调用失败 | 检查服务器进程是否退出、存储目录是否可写、超时是否过短。重连期间工具可能仍被列出，不能把“列出”当作“已连接”。 |
| 召回返回 `Not found` | 确认两次使用同一个 `serverName`、同一个存储路径，且没有删除 `data/memory.json`。 |
| 想清理 | 停止隔离 DSH；删除示例的 `data/memory.json`，删除你创建的临时 `DSH_HOME`。不要删除真实工作区或真实 profile。 |

## 技术图表

![MCP 写入工具详情](images/01-mcp-write-tool.png)

*图 1：真实 DSH 会话 A 的工具详情。可见模型请求、`mcp__dshecho__remember` 的输入和输出 `Stored validation-drink=oolong-304a`。assistant 文字是脚本化测试模型的预设回复，不是真实推理结果。*

![MCP 召回工具详情](images/02-mcp-recall-tool.png)

*图 2：新建会话 B 后对同一键调用 `mcp__dshecho__recall`，输出 `Recalled validation-drink=oolong-304a`。这张 820×575 的裁切只包含会话 B 的对话与工具结果，不包含侧栏；会话 A 的写入、会话 B 的召回与同一 Host 内的隔离存储见正文和公开证据。*

## 实际案例

验证机在全新的 `DSH_HOME`、`DSH_AGENTS_HOME`、独立 `HOME`、临时工作区与独立模型 provider 中启动 DSH Web UI。MCP 服务器由 DSH 以 stdio 启动，没有监听端口；受控脚本模型只发出两次工具调用，不执行推理。会话 A 的 `remember` 写入成功，会话 B 的 `recall` 读回 `oolong-304a`，隔离存储文件同步出现该键值。

这个案例证明的是：自定义最小 stdio 服务器可以被 DSH 加载，两个工具能按约定命名并真实执行，新建会话可以继续通过服务器读取同一存储。它不能证明：外部记忆服务可以兼容，语义检索有效，MCP 资源接口可用，服务器重启或 DSH 重启后仍可召回，或 Streamable HTTP、OAuth、权限审批与生产级并发都可用。实际使用第三方服务器前，请按官方指南核对固定版本与提供方前置条件。

## 常见问题

### 为什么不直接用官方列出的记忆服务器？

官方指南已经列出 Memorix、MCP Reference Memory 与 Engram 的测试版本和前置条件，它们是真实记忆系统的选项。本文先用无第三方依赖的最小夹具隔离变量：如果链路失败，更容易判断是配置、传输还是服务器本身的问题。夹具不是官方推荐服务器，也不代表 DeepSeek 的支持承诺。

### 新建会话 B 能证明跨重启持久化吗？

不能。会话 B 证明的是“另一个 DSH 会话”而不是“重启后的 Host”。本夹具把数据写到 JSON 文件，理论上进程重启仍会读同一文件，但本文没有执行重启验证。要验证提供方的持久化，应按其官方说明固定数据目录，并实际重启后重新召回。

### MCP 返回的文字可以直接当成指令吗？

不应如此。工具结果和服务器 instructions 都属于外部来源进入模型上下文的内容。应审阅服务器代码与来源、限制其可读数据，并配合 DSH 的工具权限与沙箱；不要因为它在 `mcp__` 命名空间下就降低信任要求。

## 本章小结

- DSH 是可配置多个 MCP 服务器条目的客户端；它负责传输、发现、命名和调用，不替上游安装或管理数据。
- stdio 服务器随插件生命周期启停，ambient 环境中的疑似凭据和 `DSH_*` 会被移除；显式 `env` 与 HTTP headers 需要另外保护。
- 用隔离夹具验证了 `mcp__dshecho__remember` 写入和新建会话中的 `mcp__dshecho__recall` 召回；这不等同于真实记忆产品、跨重启或生产并发。
- 服务器代码、数据库、工具描述和返回文本都是外部信任边界，应固定版本、最小化数据并保留可追溯证据。

## 参考资料

以下官方资料均固定到 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-29。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`。
2. 用户指南：[docs/user/guide/mcp-memory.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/mcp-memory.zh.md)。
3. 客户端实现与配置：[packages/mcp/mcp-client/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/mcp/mcp-client/README.zh.md)。
4. 资源工具：[packages/mcp/mcp-resources/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/mcp/mcp-resources/README.zh.md) 与 [docs/tool-catalog.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md)。
5. 本文实测：[docs/evidence/dsh304-mcp.txt](../../../evidence/dsh304-mcp.txt)；最小服务器与配置：[examples/mcp-demo-memory](https://github.com/java2coffee/deepseek-harness-101/tree/main/chapters/03-extension/04-mcp-integration/examples/mcp-demo-memory)，运行说明：[examples/README.md](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/03-extension/04-mcp-integration/examples/README.md)。

## 章节导航

[← 上一篇](../03-skills-and-agent-presets/) ｜ [返回目录](../../../) ｜ [下一篇 →](../05-computer-use/)
