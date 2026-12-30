---
layout: tutorial
title: "DSH-105 · 工作区、会话与模式：把 DSH 带入真实项目"
description: "DeepSeek Harness 101 教程：工作区、会话与模式：把 DSH 带入真实项目"
---

# DSH-105 · 工作区、会话与模式：把 DSH 带入真实项目

> **文章状态：READY**  
> 任务编号：`DSH-105`｜所属模块：模块一 DSH 快速入门｜最后更新：2026-12-28  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

DSH-102 让 Web UI 跑起来，DSH-104 让模型路由可用；接下来要让 DSH 面对真实目录。工作区决定会话归在哪里、从哪个目录开始，模式决定这个会话能调用哪些工具。本文用只有一个 README 和一个 `package.json` 的小目录，把工作区、主目录、多文件夹和聊天/标准两种模式走一遍，重点说明这些设置的生效范围，以及“模型能说项目是什么类型”和“模型实际读到了文件”之间的距离。

## 学习目标

读完本章，你应当能够：

- 理解工作区与会话的关系：工作区把会话按项目分组，新会话从主目录开始，会话保留自己的起始目录。
- 会添加工作区、修改文件夹并把某个文件夹设为主目录，知道这些修改从哪一轮开始影响哪些会话。
- 区分聊天模式与标准模式的工具边界，知道模式在第一条消息之后固定，切换模式需要新会话。
- 在不含敏感数据的小项目上完成一次只读探索，能区分工具读到的事实、模型判断与下一步建议。

## 环境及版本说明

| 项目 | 本次记录 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；用 SSH 式启动条件进入应用内目录选择器 |
| 验证状态 | **部分验证**：在全新隔离环境实测添加工作区、添加第二文件夹、主目录标记、Environment 展示、模式菜单、chat 与 standard 工具列表差异、模式固定和标准模式读取两个文件。模型侧使用脚本化受控测试模型，不是真实推理；未验证真实模型、`web_search`、Native 目录选择器、`@` 文件引用、Git 面板、导入会话选择器与其他预设 |
| 最后验证日期 | 2026-12-28 |

测试使用全新 `DSH_HOME`、`DSH_AGENTS_HOME`、独立 `HOME` 和临时 Documents；没有读取本机现有 profile 或真实密钥。受控测试模型是回环上的 OpenAI Chat Completions 兼容测试端点，只按脚本返回文本和工具调用，不使用真实推理。界面显示 `Controlled Test Model`，截图中的 assistant 文案因此不是真实模型输出质量的证据。

## 核心内容

### 工作区是会话的分组，主目录是会话的起点

工作区是一组有名字的会话，拥有一个保存在 Host 上的有序目录列表，即它的“环境”。列表第一个目录是**主目录**，工作区的新会话从这里开始；其余目录也属于这个工作区，在 `workspace-write` 下可被 Agent 修改，并进入模型可见上下文。会话属于哪个工作区由记录决定，不由会话当前目录决定；会话即使更换工作目录，仍留在原来的工作区。

添加工作区时选择已经存在的目录；同一个目录已经是某个工作区的主目录时会直接打开那个工作区。删除工作区只移除登记，不会删除文件夹、文件或会话历史，相关会话变为未分组。这些行为来自官方 Workspace 与 UI 包说明，在本次实测中，添加 `demo-workspace` 后侧栏新增工作区，新会话从该目录开始，`Environment` 显示的就是 `demo-workspace`。

### 修改文件夹在下一轮生效，更换主目录只影响之后的新会话

在侧栏工作区行的菜单里选择 **Edit workspace…**，或在会话打开后点击 `Environment` 第一行的编辑按钮，都能打开工作区对话框。对话框可以改名、添加或移除文件夹，并用 **Set as main folder** 把某个目录移到首位。工作区至少保留一个文件夹；只剩一个目录时移除按钮禁用。

保存不会立刻改写正在进行的会话。对话框下方明确写着：文件夹变更对该工作区的全部会话生效，已有会话从下一轮开始使用新目录；更换主目录只影响之后的新会话从哪里开始。空白会话始终留在创建它的目录；如果当前显示的新会话页正好是该工作区的空白会话，保存新主目录后页面会打开新主目录下的空白会话。目录不存在或不是文件夹时显示 **Unavailable**，不能设为主目录；Host 拒绝保存时对话框保持打开并说明原因。实测的编辑对话框和这条下一轮生效提示见图 3。

### 文件树、`@` 引用和 Git 面板只显示会话工作目录

`Environment` 分栏在会话创建时所在目录行下方显示工作区的其余目录数量（如 `+1`），展开后可以查看列表，但不会展示其中的文件。官方 UI 文档说明：文件树、`@` 文件引用、轮次变更和 Git 面板只显示**会话的工作目录**。在本次实测中，把 `shared-notes` 加为第二个文件夹后，会话上下文确实把它列为“其余目录”和额外可写目录，而主目录仍是 `demo-workspace`；本章没有逐个打开文件树、`@` 引用与 Git 面板截图验证。

### 聊天模式：只对话与联网类工具

`chat` 是随 Web bundle 交付的一个 Agent preset。官方说明把模型可调用的工具限制为 `web_search` 和 `web_fetch`，且每个工具仍取决于 Web 提供方是否可用；聊天模式不读写工作区文件，也不运行命令，并省略工作目录上下文，只保留日期、星期、平台和语言等提醒。它适合继续 DeepSeek 对话、日常提问和查资料。

本次实例没有配置联网搜索提供商，所以 chat 会话的实际请求只获得 `web_fetch` 一个工具，没有 `web_search`，也没有 `read`、`write`、`edit`、`apply_patch`、`bash`、`glob`、`grep` 等文件或命令工具。因此“聊天模式可以搜索或抓取”也依赖提供方；至少在本次环境中，它无法读取 `README.md` 或 `package.json` 来确认项目类型。

### 标准模式：文件、命令、委派与计划

标准模式（`standard`）默认提供文件读取与修改、文件搜索、命令执行、后台任务、委派、计划模式与 `todo_write` 待办等工具；具体可见范围仍受会话权限和工具作用域限制。本次 standard 请求实际列出 32 个工具，包括 `read`、`write`、`edit`、`apply_patch`、`bash`、`glob`、`grep`、`subagent`、`todo_write` 等。标准模式可以完成任务，但不代表每次写入或命令都无条件执行：需要更宽文件权限时，工具会先被沙箱拒绝，再由模型申请升权并等待用户审批。

模式菜单还列出 `PTC mode`、`Minimal mode` 和 `Creator mode`。PTC 与 Minimal 是否出现取决于通用设置中的代码工作工具开关；Creator 在开关开启和关闭时都提供（前提是存在可用的会话流程）。本章只验证聊天与标准两种模式，其余模式的功能范围留待对应章节。

### 模式在第一条消息发出后固定

模式是会话级的。新会话在输入区上方的模式菜单里选择预设；导入的 DeepSeek 会话在发送第一条新消息前也显示同一个选择器。官方文档和本次实测共同表明：**首条消息发出后，会话的模式不能再更改**。实测中，chat 会话完成第一轮后再点击 `Chat mode` 标签，菜单没有打开，`Standard mode` 选项也不再出现。需要另一种模式时，新建一个会话重新选择；不要期待在同一会话里来回切换。

## 操作步骤

### 前置条件

- 已完成 DSH-102 与 DSH-104，能启动 Web UI 并选择一个可用模型。
- 准备一个不含密钥或隐私的小目录，本文使用 `demo-workspace`，其中只有 `README.md` 与 `package.json`，没有源代码和依赖。
- 建议使用全新隔离环境。截图中的受控测试模型与采集脚本未随仓库发布；公开证据记录了环境设定，可在自己的环境中用任一模型重做操作，但输出不会相同。

### 1. 添加并选中工作区

点击侧栏的 **Add workspace**（或空页面的 **Choose workspace**），选择 `demo-workspace`。本地 macOS 正常情况下调起系统目录选择器；当 Host 处于远程、SSH 或无本地显示等条件时，DSH 使用应用内目录选择器。本次为便于隔离采集，在 SSH 式启动条件下使用后者：点击路径旁的 **Edit path** 输入目录，再点 **Open**。

添加成功后侧栏出现 `demo-workspace`，它被选中，并打开该工作区的空白会话；输入区上方的 Workspace 选择器也显示当前工作区。输入框在选中工作区前不可用。

### 2. 打开 Environment 并编辑文件夹

在会话中发送第一条消息后，`Environment` 面板会列出工作区名称、主目录和其余目录数量。也可以从侧栏工作区行的菜单进入 **Edit workspace…**。

1. 点击 **Add folder**，选择第二个目录 `shared-notes`。
2. 观察列表：`demo-workspace` 带 **Main folder** 标记，`shared-notes` 行显示 **Set as main folder**；对话框底部是下一轮生效提示。
3. 点击 **Save**。回到会话后，`Environment` 显示主目录 `demo-workspace` 和 `+1`；点击 `+1` 展开，可见 `shared-notes`。

此时新会话仍从 `demo-workspace` 开始，其他目录被列为额外可写目录。若把 `shared-notes` 设为新的主目录并保存，已有会话到下一轮才使用新目录，新建会话从 `shared-notes` 开始；正在显示的新会话页若仍是空白会话，会打开新主目录下的空白会话。

### 3. 在模式菜单中选择聊天或标准模式

在空白会话中点击模式标签（默认显示 **Standard mode**），菜单列出各模式的名称和说明。选择 **Chat mode** 后，标签变为 `Chat mode`；选择 **Standard mode** 后回到标准模式。发送第一条消息之后标签变成静态状态，再次点击不会打开菜单。需要切换时，点击侧栏的 **New session** 新建会话，再选择模式。

### 常见失败与清理

| 现象 | 处理 |
| --- | --- |
| 第一条消息后无法切换模式 | 新建会话重新选择；不要继续等待旧会话的菜单。 |
| 文件树或 `@` 中看不到第二文件夹 | 它们只显示会话工作目录；第二文件夹只在 `Environment` 列表中，或需要时设为新的主目录并新建会话。 |
| 编辑工作区时显示 `Unavailable` | 文件夹不存在或不是文件夹。恢复目录后再保存，或移除该项；不可用目录不能设为主目录。 |
| 保存被拒绝 | 对话框会保持打开并说明原因；按提示修复后重试。 |
| 聊天模式无法读取项目文件 | 改用标准模式的新会话；聊天模式没有文件与命令工具。 |
| 想清理实验 | 关闭 DSH 后可删除临时工作区和隔离目录；工作区本身的删除只移除登记，不删除文件与会话。 |

## 技术图表

![工作区侧栏](imges/01-workspace-sidebar.png)

*图 1（局部截图）：隔离环境中的侧栏。`Workspaces` 下有 `demo-workspace` 工作区、一个会话和 `Default workspace`；该会话标题由受控测试模型脚本命名。*

![Environment 中的主目录与第二文件夹](imges/02-environment-folders.png)

*图 2（局部截图）：`Environment` 分栏显示主目录 `demo-workspace` 与 `+1`，展开后列出第二文件夹 `shared-notes`。目录路径在界面中被截断，不含个人主目录。*

![编辑工作区对话框](imges/03-edit-workspace-folders.png)

*图 3（局部截图）：编辑工作区对话框。`demo-workspace` 是主目录，`shared-notes` 可设为新的主目录；底部提示说明文件夹修改对全部会话生效、已有会话从下一轮开始使用。*

![模式菜单](imges/04-mode-menu.png)

*图 4（局部截图）：空白会话的模式菜单，列出 Standard、Chat、PTC、Minimal、Creator 及说明。输入区右侧显示当前模型为 `Controlled Test Model`，表明本次采集使用受控测试模型。*

![标准模式的只读探索轨迹](imges/05-standard-read-evidence.png)

*图 5（局部截图）：Standard mode 的 Trajectory。画面显示用户请求、两次 `read` 调用及回答开头；界面右侧会截断较长的工具结果，完整的事实、判断与下一步建议见“实际案例”和公开证据记录。模型回答由受控测试模型脚本产生，读取调用是真实 DSH 工具执行。*

## 实际案例

**输入与准备。** 在隔离环境中创建只有两个文件的 `demo-workspace`，添加为工作区，再通过编辑工作区对话框加入 `shared-notes` 作为第二文件夹。主目录保持 `demo-workspace`。

**第一次探索：聊天模式。** 新建会话，选择 Chat mode，发送“这个项目是什么类型？”。该请求的工具列表只有 `web_fetch`；受控测试模型回答自己只有联网类工具，不能读取工作区文件，无法确认项目类型。这个回答是测试脚本写好的，但它呈现的边界与工具列表一致：chat 请求没有文件工具。它也说明本次实例没有配置搜索提供方，`web_search` 并未出现。

**第二次探索：标准模式。** 点击 New session，确认模式为 Standard mode，发送“请只读探索这个工作区：说明目录内容与入口文件候选，并区分你读到的事实、你的判断和下一步建议。不要修改文件，也不要运行命令。”受控测试模型调用 `read` 读取 `README.md` 和 `package.json`。它报告的事实是：README 说明目录只有说明与 `package.json`；`package.json` 的 `name` 为 `demo-workspace`、`private` 为 `true`，没有 `main`、`bin` 或 `dependencies`。它的判断是：这是项目元数据，不是可直接运行的应用，没有可确认的入口文件；建议先编写入口再运行。这个结论由读取结果支持，而不是由“项目看起来像 Node.js”猜出来。

**核对与限制。** 本次验证了工作区、主目录、第二文件夹、模式菜单、工具列表与只读读取；模型回答是脚本化的，不能据此评价真实模型的判断质量。`@` 文件引用、Git 面板、文件树的具体画面、Native 目录选择器、`web_search`、导入会话选择器以及 PTC/Minimal/Creator 模式没有在本次运行中逐项验证；它们的范围说明来自官方文档。完整脱敏记录见 [dsh105-workspace-and-modes.txt](../../../evidence/dsh105-workspace-and-modes.txt)。

## 本章小结

- 工作区把会话按项目分组；主目录是新会话的起点，其余目录在 `workspace-write` 下可写并进入模型上下文，但不会出现在工作目录的文件树、`@` 引用和 Git 面板中。
- 修改工作区文件夹对所有会话生效，已有会话从下一轮开始使用；更换主目录只影响之后的新会话。空白会话始终留在创建目录。
- 聊天模式只提供联网类工具（实际取决于 Web 提供方），不能读写文件或运行命令；标准模式提供文件、命令、委派与计划工具，并按权限与审批执行。
- 模式在第一条消息发出后固定；要换模式就新建会话，不要在同一会话里反复找切换入口。

## 参考资料

以下官方资料均固定到本次核验的 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；访问与核验日期为 2026-12-28。

1. 版本基线：[官方 commit `a27af8b`](https://github.com/deepseek-ai/deepseek-harness/commit/a27af8b2726eccfcbdbffc1c79b5100248bb81bc)，标签 `dsh-v0.4.0-rc.1`；本机 `dsh --version` 为 `0.4.0-rc.1`。
2. Web UI 使用指南：[docs/user/guide/index.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/index.zh.md)，包括选择工作区、编辑工作区的文件夹与运行任务。
3. 聊天模式与导入会话：[docs/user/guide/deepseek-chat-import.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/deepseek-chat-import.zh.md)，说明聊天模式不读写文件、不运行命令，以及导入会话在首条新消息前选择模式。
4. Web bundle 与预设范围：[packages/bundle/web-app/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/bundle/web-app/README.zh.md)，说明 `chat` 预设的工具限制与各 preset。
5. Agent 预设选择器：[packages/client/ui-agent-preset/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-agent-preset/README.zh.md)，说明首轮后 preset 固定、未记录 preset 的会话如何选择。
6. 工作区模型：[packages/workspace/workspace/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/workspace/workspace/README.zh.md) 与 [packages/api/workspace-controller/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/api/workspace-controller/README.zh.md)。
7. 工作区 UI 与文件范围：[packages/client/ui-workspace/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-workspace/README.zh.md) 的编辑工作区、主目录和“只能浏览工作目录”限制；[packages/api/workspace-files/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/api/workspace-files/README.zh.md)；[packages/client/ui-session-panel/README.zh.md](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-session-panel/README.zh.md) 的 Environment 分栏。
8. 本文实测记录：[dsh105-workspace-and-modes.txt](../../../evidence/dsh105-workspace-and-modes.txt)。

## 章节导航

[← 上一篇](../04-configure-models/) ｜ [返回目录](../../../) ｜ [下一篇 →](../06-first-code-task/)
