# DeepSeek Harness 零基础入门：完整中文学习路线

> 项目：DeepSeek Harness 101（非官方社区教程）  
> 仓库：https://github.com/java2coffee/deepseek-harness-101  
> 状态：草稿，未发布  
> 说明：项目章节记录了各自的验证环境，多章基于 DSH 0.4.0-rc.1 核验；版本更新后，请以官方文档和你的实际环境为准。

很多人第一次接触 DeepSeek Harness（以下简称 DSH），会遇到两个问题：入口不止一个，相关功能又横跨安装、工具、插件、MCP、自动化、项目实战和源码架构。只看单篇文章，容易知道某个功能怎么点，却不知道下一步该学什么。

DeepSeek Harness 101 把这个学习过程整理成了 6 个模块、31 篇中文图文教程。下面按项目实际目录，说明适合谁、从哪里开始、每一阶段能解决什么问题。

## 一、先确认：这套教程讲什么

DeepSeek Harness 是一个开源智能体运行框架，项目通过 Cordis 插件框架组织模型适配器、工具、会话日志和 Agent Loop 等能力。它的入口包括 Web UI、Desktop、CLI、ACP 和 SDK 等，具体可用方式随版本和 Profile 变化。

DeepSeek Harness 101 只讨论 DSH 本身：入口、功能、扩展方式、项目实践、架构和工程边界。它不单独介绍 LLM、Agent、Skill 等通用概念，也不替代官方文档。项目是非官方社区教程，与 DeepSeek 官方没有隶属、合作或背书关系。

如果你希望先了解 DSH 的定位和入口，可以从 [DSH-101](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/01-what-is-dsh/) 开始。

## 二、六个模块及其学习目标

| 模块 | 篇数 | 学习目标 | 入口 |
| --- | ---: | --- | --- |
| 模块一：DSH 快速入门 | 5 | 运行 Web UI、配置模型、建立工作区、完成第一个代码任务 | [DSH-101](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/01-what-is-dsh/) |
| 模块二：DSH 核心功能 | 6 | 文件工具、Bash 与后台任务、计划/Goal、Subagent/Agent Teams、网页/图像/Office、Schedule | [DSH-201](https://java2coffee.github.io/deepseek-harness-101/chapters/02-core/01-files-and-code-context/) |
| 模块三：DSH 扩展与定制 | 5 | Profile/Bundle/插件、工具插件开发、Skills/预设、MCP、自动电脑操作 | [DSH-301](https://java2coffee.github.io/deepseek-harness-101/chapters/03-extension/01-profiles-and-plugin-management/) |
| 模块四：DSH 项目实战 | 6 | 缺陷修复、团队重构、Office 周报、定时巡检、可安装插件包、Python SDK 流水线 | [DSH-401](https://java2coffee.github.io/deepseek-harness-101/chapters/04-projects/01-bugfix-and-regression/) |
| 模块五：技术架构与源码分析 | 5 | Cordis 插件树、Agent Loop、工具流水线、会话日志、多智能体运行时 | [DSH-501](https://java2coffee.github.io/deepseek-harness-101/chapters/05-architecture/01-cordis-profile-bundle/) |
| 模块六：DSH 最佳实践 | 3 | 项目上下文、模型与成本、安全与可复现交付 | [DSH-601](https://java2coffee.github.io/deepseek-harness-101/chapters/06-best-practices/01-project-context/) |

## 三、主线：按模块一至四学习

对大多数读者，建议先按 **模块一 → 模块二 → 模块三 → 模块四** 的顺序学习。这条主线解决了三个逐步递进的问题。

### 1. 先能跑起来

模块一从一条启动命令开始，依次处理：

- 安装与首次启动；
- 桌面版界面、首次配置与实战任务；
- 模型路由、凭据和模型选择；
- 工作区、会话与模式；
- 第一个改代码、运行测试并核对差异的任务。

对应章节：[DSH-102 安装与首次启动](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/02-install-and-launch/)、[DSH-103 桌面版使用](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/03-dsh-desktop-usage/)、[DSH-104 配置模型与凭据](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/04-configure-models/)、[DSH-105 工作区、会话与模式](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/05-workspace-and-modes/)、[DSH-106 第一个代码任务](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/06-first-code-task/)。

### 2. 再掌握核心工作方式

模块二围绕 DSH 的日常协作能力展开：文件上下文、命令执行、长任务管理、委派与协作、联网与 Office、定时投递。学完这部分，至少应该能解释：

- 每一步模型能看到什么文件上下文；
- Bash 命令如何进入后台任务，以及怎样读取或停止；
- 计划模式、Goal 和待办清单分别解决什么问题；
- Subagent 与 Agent Teams 的上下文和共享任务板边界。

对应章节：[DSH-201](https://java2coffee.github.io/deepseek-harness-101/chapters/02-core/01-files-and-code-context/) 至 [DSH-206](https://java2coffee.github.io/deepseek-harness-101/chapters/02-core/06-schedule-automation/)。

### 3. 然后学习扩展与项目交付

模块三解决问题：除了使用内置功能，怎样通过 Profile、Bundle、工具插件、Skills、MCP 和桌面操作扩展 DSH。模块四把这些能力放进完整项目：缺陷修复、跨模块重构、Office 周报、每日巡检、插件包和 Python SDK 流水线。

对应章节：[DSH-301](https://java2coffee.github.io/deepseek-harness-101/chapters/03-extension/01-profiles-and-plugin-management/) 至 [DSH-305](https://java2coffee.github.io/deepseek-harness-101/chapters/03-extension/05-computer-use/)、[DSH-401](https://java2coffee.github.io/deepseek-harness-101/chapters/04-projects/01-bugfix-and-regression/) 至 [DSH-406](https://java2coffee.github.io/deepseek-harness-101/chapters/04-projects/06-python-sdk-pipeline/)。

## 四、进阶：模块五与模块六

模块五和模块六不是入门前置条件，更适合作为按需阅读的进阶内容。

- **想看源码**：先学习模块五，从 Cordis 插件树、Profile/Bundle，到 Agent Loop、工具执行流水线、会话日志与多智能体运行时。
- **想建立团队规范**：先学习模块六，涉及 AGENTS.md、工作区、Skills、模型与成本、权限/审批/沙箱和可复现交付。

模块五入口：[DSH-501 整体架构](https://java2coffee.github.io/deepseek-harness-101/chapters/05-architecture/01-cordis-profile-bundle/)。  
模块六入口：[DSH-601 项目上下文设计](https://java2coffee.github.io/deepseek-harness-101/chapters/06-best-practices/01-project-context/)。

如果目标是插件和架构方向，可以按这条路径阅读：

`DSH-101` → `DSH-102` → `DSH-201` → `DSH-301` → `DSH-302` → `DSH-501` → `DSH-502` → `DSH-503` → `DSH-504` → `DSH-505`，配合 `DSH-405` 完成一个可安装插件包。

如果目标是自动化与项目交付，可以按这条路径阅读：

`DSH-101` 至 `DSH-106` → `DSH-201`、`DSH-202`、`DSH-206` → `DSH-304`、`DSH-305` → `DSH-402`、`DSH-403`、`DSH-404`、`DSH-406` → `DSH-602`、`DSH-603`。

## 五、怎么判断自己学明白了

每学完一个阶段，可以用下面的问题自检，而不是只看“有没有读完”：

1. 能否在不复制 token、密钥和本机路径的前提下复现 DSH-102 的启动与停止？
2. 能否解释 DSH-104 中“凭据已保存”“模型列表已加载”和“请求成功”之间的区别？
3. 能否说明文件工具、Bash、后台任务各自的输入、输出和边界？
4. 能否在不同会话之间核对 MCP 工具的结果，而不是只相信工具名称出现在列表里？
5. 能否说清 Skill 与 Agent 预设的差别，并用一个最小例子验证？
6. 能否解释 DSH 的“一切皆插件”，并指出哪些对象是 Cordis 插件、哪些是运行时服务？

## 六、阅读时的三个提醒

- **先读前置条件**：每章开头都列出环境、版本、验证状态和未验证范围。不要跳过这些边界。
- **使用隔离环境**：涉及凭据、Profile、工作区、插件安装和桌面操作时，先在隔离的 `DSH_HOME` 或测试 profile 中进行。
- **不要把受控测试模型当作真实模型能力**：项目有些章节使用脚本化受控测试模型来验证工具、界面和流程，assistant 文字与用量不代表真实模型推理结果。

项目共 6 个模块、31 篇教程。完整目录、学习重点和章节链接见：

- [项目首页](https://github.com/java2coffee/deepseek-harness-101)
- [完整章节目录](https://java2coffee.github.io/deepseek-harness-101/chapters/)
- [DSH-102 安装与首次启动](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/02-install-and-launch/)

下一篇建议读：《DeepSeek Harness 安装与配置教程》。
