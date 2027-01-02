---
layout: tutorial
title: "DSH-302 · 插件开发入门：编写并挂载一个自定义工具插件"
description: "DeepSeek Harness 101 教程：插件开发入门：编写并挂载一个自定义工具插件"
---

# DSH-302 · 插件开发入门：编写并挂载一个自定义工具插件

> **文章状态：READY**  
> 任务编号：`DSH-302`｜所属模块：模块三 DSH 扩展与定制｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

## 学习目标

读完本文后，你将能够：

- 说清 DSH 插件导出的 `apply(ctx)`、`inject` 与自动清理在 Cordis 生命周期中的位置。
- 用 `defineTool` 注册一个有描述、必填参数、输出 schema 与渲染函数的模型可调用工具。
- 用 Schemastery 声明 `Config`，通过 overlay 注入配置，并观察配置改变工具结果。
- 用 `--patch` 在隔离会话中挂载本地 TypeScript 插件，并在移除 overlay 后确认工具从模型目录消失。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`（已安装的 npm 包，非源码 checkout） |
| 验证环境 | macOS 27.3.1 arm64；Node.js v26.14.0；pnpm 10.27.0；Google Chrome 159.0.8154.113；DSH Web UI 英文界面 |
| 验证状态 | 部分验证：本地插件挂载、`greet` 进入模型工具列表、实际调用、显式配置生效、移除 overlay 后工具消失；源码 checkout、HMR、默认配置、权限审批未验证 |
| 最后验证日期 | 2026-12-29 |

隔离方式是全新的 `DSH_HOME`、`DSH_AGENTS_HOME` 与临时 `HOME`，插件源码和 overlay 位于本章示例目录。模型侧使用本机回环上的脚本化受控测试模型：它不执行推理，assistant 文字是脚本，工具调用由脚本按工具列表发出；界面显示 Usage 0 tok 是因为端点没有返回用量数据，并非真实模型消耗。工具注册表、参数校验、工具结果、轨迹详情和模型请求中的工具目录由 DSH 实际产生。

## 核心内容

### 从 `apply` 开始的插件

DSH 的插件是一个导出 `apply` 函数的模块。Cordis 在加载时调用 `apply(ctx)`，插件通过 `ctx` 注册工具、服务或事件监听。官方教程还给出对象形式和类形式；当插件要向外提供服务时，类形式更合适，而注册一个工具通常用函数形式就够了。

本章示例声明 `export const inject = ['tools']`，让 Cordis 等工具注册表就绪后再调用 `apply`。插件的注册项属于 Cordis 的 effect：插件卸载时，监听、工具和定时器会被自动清理；需要手工释放的连接等资源则放进 `ctx.effect()` 返回的清理函数。本文的 `greet` 插件只注册工具，清理行为依据官方文档，没有单独做热卸载实验。

### 用 `defineTool` 定义工具

示例从 `@deepseek-ai/dsh-tools` 导入 `defineTool`，传给它五个关键部分：`name`、`description`、`parameters`、`output` 和 `execute`。`parameters` 里的 `name` 标为 `required: true`，`defineTool` 据此推导并校验调用参数；`output.schema` 声明规范返回值为字符串；`output.render` 把规范值转换成模型可见的文本内容。`execute` 返回 `${config.greeting}, ${args.name}!` 这样的字符串，不在其中直接拼接模型展示格式。

工具注册成功后，模型请求的工具列表会出现 `greet`。调用时 DSH 会校验参数、执行插件代码、按 output schema 校验结果，再把渲染后的内容作为工具结果送回模型。工具的 Schema、描述与参数也会出现在 Web UI 的 TOOL 详情里，便于核对“模型实际看到什么”。

### 用 `Config` 把可调值交给 overlay

示例导出接口 `Config` 和同名 Schemastery schema，`greeting` 的默认值为 `Hello`。overlay 中写 `greeting: 'Hi there'` 后，`apply(ctx, config)` 收到的是校验后的配置，实际调用结果为 `Hi there, Ada!`。如果配置不合法，Cordis 会在插件加载时用明确错误拒绝，而不是带着错误值运行；这条行为来自官方配置教程，本次没有构造非法配置实验。默认值由 schema 声明，本次也只验证了显式覆盖，没有单独跑“不写 greeting”的调用。

### 本地 overlay 与可安装 Bundle

官方开发教程以源码 checkout 中的 `pnpm dsh web --patch <overlay>` 为路径，overlay 通过 `insert` 把绝对路径的插件文件加入插件树。把插件做成可安装包时，则按 DSH-301 的方式声明 `dsh.bundle.patch`，让插件行按包名引用代码。两者的共同点是 patch 只贡献配置；不同点是本地开发挂载不需要打包和发布，而 Bundle 安装涉及依赖、版本范围与 Profile。

本章在已安装的 `0.4.0-rc.1` 上验证了本地 overlay 路径：示例目录有 `package.json`，通过 `pnpm install` 获得 `@deepseek-ai/dsh-tools` 与 `@deepseek-ai/schemastery`，Node.js 26 直接加载 `.ts` 源码。官方源码 checkout 路径与更低 Node 版本没有运行，属于明确的未验证范围。

## 操作步骤

### 前置条件

- DSH `0.4.0-rc.1`、pnpm 10、Node.js 与 DSH 会话工作区；本文使用 Node.js v26.14.0。
- 本章 `examples/greet-plugin`，且不把真实凭据写入示例。
- 本地 overlay 的插件路径必须是绝对路径；示例脚本会根据当前目录生成。

### 步骤

1. 安装示例依赖并运行结构测试。

```bash
cd chapters/03-extension/02-first-plugin-and-tool/examples/greet-plugin
pnpm install
node --test tests/*.test.mjs
```

实际安装增加了 dsh-tools、schemastery 等依赖，2 项测试通过，检查了 `inject`、`Config`、`defineTool`、必填参数和渲染函数。

2. 生成本地 overlay。

```bash
node scripts/write-overlay.mjs cordis.local.yml "Hi there"
```

生成文件的关键内容如下，`name` 已被替换为当前机器的绝对路径：

```yaml
- insert:
    - id: greet-tool
      name: '/absolute/path/to/greet-plugin/src/greet-tool.ts'
      config:
        greeting: 'Hi there'
```

3. 启动隔离的 Web 会话并让模型调用工具。

```bash
dsh web --patch "$PWD/cordis.local.yml"
```

发送 `Use the greet tool to greet Ada.`。本次实际请求的工具目录包含 `greet`，轨迹显示调用 `greet {"name":"Ada"}`，结果为 `Hi there, Ada!`；打开 TOOL 详情后可见 Payload、Result、`greet` 的描述、参数 schema 与耗时。测试由受控测试模型发起，模型文字不是真实推理输出。

4. 移除 overlay 后重启并复核。实际再次启动时，请求的工具列表不再包含 `greet`；受控模型按脚本回复“当前请求的工具列表里没有 greet”，说明移除挂载后工具注册随之消失。

### 常见失败与清理

- 插件绝对路径写错或仍使用示例中的 `/absolute/path/...`：插件无法被加载，工具不会出现；应重新运行生成脚本。
- 忘记 `inject = ['tools']`：`ctx.tools` 可能尚未就绪；官方文档要求用 `inject` 声明显式依赖。
- 把 `Config` 写成普通对象：Cordis 需要 Standard Schema 接口，应使用 `Schema.object(...)`；插件加载会因配置不合法而失败。
- 清理时停止 DSH，移除 overlay 参数并重启；生成的 `cordis.local.yml` 含本机绝对路径，不应提交或分享。示例的依赖目录也不应提交。

## 技术原理

Cordis 以插件为单位组织能力。每个插件在加载时得到隔离的上下文，`apply` 中的注册都挂在该插件的 effect 上；这使卸载和热替换时可以按插件撤销贡献。`inject` 把“工具注册表必须存在”表达成依赖，Cordis 在依赖就绪前不会调用 `apply`。本章示例因此不需要手动检查 `ctx.tools` 是否为空。

`defineTool` 把工具声明收敛成一份可校验的契约。模型看到的是名称、描述和由 `parameters` 推导的 JSON Schema；DSH 执行时校验参数，`execute` 返回规范值，`output.schema` 再校验该值，`output.render` 决定返回给模型的文本块。工具在 DSH 宿主进程中运行，拥有插件运行时的权限上下文；注册工具不会绕过审批、沙箱或用户授权，也不应在错误和日志中泄漏敏感信息。

## 技术图表

![Trajectory 中的 greet 工具调用与结果](images/01-greet-tool-call.png)

*图 1：Trajectory 显示用户请求、脚本化 assistant 文字、TOOL 行 `greet {"name":"Ada"}` 以及结果 `Hi there, Ada!`。assistant 文字由受控测试模型脚本产生，工具调用与结果由 DSH 工具流水线产生。*

![TOOL 详情中的 greet 参数、结果与 schema](images/02-greet-tool-detail.png)

*图 2：TOOL 详情显示 Payload 为 `name: "Ada"`、Result 为 `Hi there, Ada!`，Schema 名称为 `greet`，描述为按配置的问候语问候某人，参数声明 `name` 为必填字符串。状态为 Completed，并列出 Started 与 Duration。*

## 实际案例

案例的输入是 `examples/greet-plugin/src/greet-tool.ts`、overlay 中的 `greeting: 'Hi there'` 与一条调用指令。结果分为三层：插件加载后 `inject` 等待工具注册表；工具注册后模型请求的工具目录出现 `greet`；调用后 DSH 实际返回配置化结果，并在界面 TOOL 详情展示参数、结果与 schema。移除 overlay 再启动，工具目录消失，验证了挂载与工具注册的对应关系。

限制：本次没有真实模型推理，工具调用由脚本模型发出；没有运行官方源码 checkout 的 `pnpm dsh web` 路径；没有验证 HMR 配置热替换、卸载时的手工资源清理、非法配置、权限审批、PTC 模式、工具结果 UI 卡片或发布到 npm。Node.js 26 能直接加载可擦除类型的 TypeScript，但这不等于已经完成 TypeScript 类型检查或构建。

## 本章小结

- 插件最小形态是导出 `apply(ctx)`；依赖用 `inject` 声明，注册项随插件生命周期自动清理，手工资源用 `ctx.effect()` 释放。
- 工具用 `defineTool` 声明名称、描述、参数、输出 schema 和渲染函数；模型目录来自注册结果，调用结果由 DSH 校验后回传。
- 可调参数放进 `Config` 并由 Schemastery 校验，通过 overlay 或 Bundle 的配置传入，不要硬编码。
- 本地 overlay 适合开发验证，可安装 Bundle 适合分发；两者都需要实际会话验证，不能只看启动日志。

## 参考资料

1. [docs/user/develop/basic/index.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/index.zh.md)：插件、`apply`、`inject`、自动清理与三种形态。
2. [docs/user/develop/basic/tool.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/tool.zh.md)：`defineTool` 工具开发教程。
3. [docs/user/develop/basic/config.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/config.zh.md) 与 [publish.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/publish.zh.md)：配置校验、overlay 与 Bundle 打包的区别。
4. [docs/tool-catalog.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md) 与 `@deepseek-ai/dsh-tools` 包文档：工具目录与定义约定。
5. 本文公开证据：[dsh302-first-plugin-tool.txt](../../../evidence/dsh302-first-plugin-tool.txt)。
6. 本文示例：[greet-plugin](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/03-extension/02-first-plugin-and-tool/examples/greet-plugin/README.md)。

## 章节导航

[← 上一篇](../01-profiles-and-plugin-management/) ｜ [返回目录](../../../) ｜ [下一篇 →](../03-skills-and-agent-presets/)
