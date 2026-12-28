# DeepSeek Harness 101

> 面向中文开发者的 DeepSeek Harness（DSH）从入门到实战的开源图文教程

**当前进度：30 / 30 篇达到 READY。** 六个模块 30 篇文章均已完成正文、真实配图、配套示例或验证证据，并通过独立质量验收。

项目地址：<https://github.com/java2coffee/deepseek-harness-101>

> 本项目是非官方社区教程，与 DeepSeek 官方没有隶属、合作或背书关系。DeepSeek Harness 的名称、界面与相关权利归其权利人所有。

## 项目介绍

DeepSeek Harness 101 是一套只讲 DeepSeek Harness 的中文图文教程。它从运行 DSH、配置模型和完成第一个代码任务开始，逐步进入核心功能、插件与 MCP 扩展、项目实战、架构源码和工程最佳实践。

教程面向已经会使用终端和 Git、希望用 DSH 完成真实工作的中文开发者。这里不介绍 LLM、Agent、Skill 等通用基础知识：需要解释某个概念时，只解释它在 DSH 中的具体实现、入口、约束和用法。当前正文以 DSH `0.4.0-rc.1`（官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`）为技术基线，后续章节按版本逐章核对。

## 项目特色

- **只聚焦 DSH**：六模块 30 篇都围绕 DSH 的真实入口、功能、扩展与架构展开，不写通用 AI 或通用编程入门。
- **先取证，再写作**：技术结论来自官方文档、官方源码或实际运行结果；正文给出可追溯引用，关键命令记录适用版本与验证环境。
- **真实配图**：每张正式图片都来自实际运行或可复现的图表源；图表保留 Archify 原生 JSON、交互 HTML 与最终 SVG，不用占位图装饰。
- **完整学习路线**：从安装、模型与工作区，到核心功能、插件、MCP、项目实战和源码分析，按依赖顺序组织。
- **自动质量检查**：仓库内置章节结构、图片、链接和敏感信息检查，以及 18 项自动测试；GitHub Actions 在推送和 Pull Request 时执行。
- **公开透明**：30 篇目录、前置条件、配图计划和完成状态统一维护在 [ROADMAP.md](ROADMAP.md)。

## 适用读者

- 已能使用终端、Git 和基本命令行工具，希望用 DSH 处理真实项目的中文开发者。
- 希望系统了解 DSH 的模型接入、工具执行、会话、插件、MCP、自动化、Agent Teams 与源码架构的读者。
- 正在评估 DSH、需要可复现步骤和明确能力边界的团队。

本教程不承担通用 LLM/Agent 概念科普，也不替代 DeepSeek Harness 的官方文档。阅读前请准备 Node.js/npm 等基础环境；各章会在正文中列出具体前置条件和 DSH 版本。

## 已完成章节与当前进度

当前 30 篇全部完成并通过独立质量验收，没有规划中或待复核章节。

| 编号 | 章节 | 状态 | 配图 | 说明 |
| --- | --- | --- | --- | --- |
| DSH-101 | [认识 DeepSeek Harness：定位、入口形态与能力边界](chapters/01-quick-start/01-what-is-dsh/README.md) | READY | 3 张 | 正文、图表源与真实 Web UI 截图已完成 |
| DSH-102 | [安装与首次启动：运行 DSH Web UI](chapters/01-quick-start/02-install-and-launch/README.md) | READY | 3 张 | 正文、启动边界图与两张真实首次界面截图已完成 |
| DSH-103 | [配置模型与凭据：DeepSeek、第三方提供商和自定义端点](chapters/01-quick-start/03-configure-models/README.md) | READY | 4 张 | 正文、凭据路径图、三张真实界面截图与本地测试示例已完成 |
| DSH-104 | [工作区、会话与模式：把 DSH 带入真实项目](chapters/01-quick-start/04-workspace-and-modes/README.md) | READY | 5 张 | 正文、工作区与模式截图、多文件夹说明与只读探索证据已完成 |
| DSH-105 | [第一个代码任务：让 DSH 修改、运行并验证](chapters/01-quick-start/05-first-code-task/README.md) | READY | 3 张 | 正文、最小 Node.js 示例、真实审批与差异/测试证据已完成 |
| DSH-201 | [代码上下文与文件工具：read、grep、glob、edit 与 apply_patch](chapters/02-core/01-files-and-code-context/README.md) | READY | 3 张 | 正文、真实搜索/测试/差异截图与最小 Node.js 示例已完成 |
| DSH-202 | [命令执行与后台任务：Bash、job_* 与终端工具](chapters/02-core/02-shell-and-jobs/README.md) | READY | 2 张 | 正文、真实 Job 轨迹截图与心跳示例已完成 |
| DSH-203 | [长任务管理：计划模式、Goal 与待办清单](chapters/02-core/03-plan-goal-todo/README.md) | READY | 4 张 | 正文与真实计划评审、Goal、待办界面截图已完成 |
| DSH-204 | [委派与协作：Subagent、Agent Teams 与共享任务板](chapters/02-core/04-subagents-and-agent-teams/README.md) | READY | 3 张 | 正文与真实子代理、Team 开关、共享任务板截图已完成 |
| DSH-205 | [联网、视觉与 Office：网页检索、图像输入和文档处理](chapters/02-core/05-web-image-office/README.md) | READY | 3 张 | 正文与真实抓取、图像读取、Office 渲染工具详情已完成 |
| DSH-206 | [Schedule 自动化：把提醒和重复任务交给 DSH](chapters/02-core/06-schedule-automation/README.md) | READY | 3 张 | 正文与真实任务规则、投递记录截图已完成 |

| DSH-301 | [Profile、Bundle 与插件管理：安装、启用和回退扩展](chapters/03-extension/01-profiles-and-plugin-management/README.md) | READY | 2 张 | 正文、真实 Plugins 页面截图与本地 hello-bundle 安装/移除示例已完成 |
| DSH-302 | [插件开发入门：编写并挂载一个自定义工具插件](chapters/03-extension/02-first-plugin-and-tool/README.md) | READY | 2 张 | 正文、真实 greet 工具调用截图与可挂载的本地插件示例已完成 |
| DSH-303 | [Skills 与 Agent 预设：定制可复用流程和会话能力](chapters/03-extension/03-skills-and-agent-presets/README.md) | READY | 3 张 | 正文、真实 Skill 与预设设置截图及项目 Skill/overlay 示例已完成 |
| DSH-304 | [MCP 扩展：接入外部工具、资源与项目记忆](chapters/03-extension/04-mcp-integration/README.md) | READY | 2 张 | 正文、真实 MCP 写入与召回截图及最小 stdio 服务器示例已完成 |
| DSH-305 | [自动电脑操作：让 DSH 在授权桌面应用中执行任务](chapters/03-extension/05-computer-use/README.md) | READY | 4 张 | 正文、真实 CUA 权限与能力截图及只读能力查询示例已完成 |
| DSH-401 | [项目一：接手陌生仓库，完成可复现的缺陷修复](chapters/04-projects/01-bugfix-and-regression/README.md) | READY | 5 张 | 正文、计划/失败/回归/通过/差异截图与 ledger-demo 示例已完成 |
| DSH-402 | [项目二：用 Agent Teams 完成跨模块重构](chapters/04-projects/02-team-refactor/README.md) | READY | 4 张 | 正文、Team 任务/差异/测试截图与 ledger-refactor-demo 示例已完成 |
| DSH-403 | [项目三：用 Office 技能生成并校验项目周报](chapters/04-projects/03-office-weekly-report/README.md) | READY | 5 张 | 正文、Word/Excel 渲染、重算与 PDF 截图及周报示例已完成 |
| DSH-404 | [项目四：用 Schedule 搭建每日项目巡检](chapters/04-projects/04-scheduled-project-audit/README.md) | READY | 5 张 | 正文、定时规则/投递/巡检会话截图与项目巡检示例已完成 |
| DSH-405 | [项目五：开发并验证一个可安装的插件包](chapters/04-projects/05-plugin-package/README.md) | READY | 3 张 | 正文、插件安装与工具调用截图及 dsh-greeting-bundle 示例已完成 |
| DSH-406 | [项目六：用 Python SDK 将 DSH 接入自动化流水线](chapters/04-projects/06-python-sdk-pipeline/README.md) | READY | 3 张 | 正文、SDK 会话与工具截图及 Python 流水线示例已完成 |
| DSH-501 | [整体架构：Cordis 插件树、Profile 与 Bundle](chapters/05-architecture/01-cordis-profile-bundle/README.md) | READY | 4 张 | 正文与真实配置、核心包、层顺序、Profile/Bundle 模板截图已完成；无 examples |
| DSH-502 | [Agent Loop：一个轮次如何组装请求、调用工具并推进](chapters/05-architecture/02-agent-loop-turn/README.md) | READY | 3 张 | 正文与真实轮次、轨迹、请求准备截图已完成；无 examples |
| DSH-503 | [工具系统：注册表、执行流水线、策略钩子与结果记录](chapters/05-architecture/03-tool-pipeline/README.md) | READY | 4 张 | 正文与真实流水线、契约、审批、结果截图已完成；无 examples |
| DSH-504 | [会话日志与持久化：模型可见即已记录](chapters/05-architecture/04-session-persistence/README.md) | READY | 4 张 | 正文与真实恢复会话、原始日志、请求详情截图已完成；无 examples |
| DSH-505 | [多智能体运行时：Subagent、Agent Teams 与协作边界](chapters/05-architecture/05-multi-agent-runtime/README.md) | READY | 4 张 | 正文与真实成员、运行轨迹、Team 任务板截图已完成；无 examples |
| DSH-601 | [项目上下文设计：用 AGENTS.md、工作区与 Skills 建立稳定协作边界](chapters/06-best-practices/01-project-context/README.md) | READY | 4 张 | 正文、指令基线与 Skill 截图及项目上下文夹具完成 |
| DSH-602 | [模型与成本策略：主模型、辅助模型、推理等级与数据边界](chapters/06-best-practices/02-models-and-cost/README.md) | READY | 4 张 | 正文、辅助模型设置/上传开关/上下文截图与本地测试网关示例已完成 |
| DSH-603 | [安全与可复现交付：权限、沙箱、凭据和验收证据](chapters/06-best-practices/03-security-and-reproducibility/README.md) | READY | 4 张 | 正文、权限/审批/审计截图与可运行安全审计示例已完成 |

本教程用 **READY** 表示文章已通过独立质量验收、达到文章级发布条件。当前 30 篇均为 READY，但都只做了各章声明范围内的“部分验证”：入门与核心功能章节的边界见各章正文与公开证据；模块三至模块六同样按章标注了已实测与未验证范围。例如 DSH-302 使用已安装 npm 包与 Node 类型擦除加载插件，未走官方源码 checkout；DSH-305 只做 CUA 权限与能力查询，没有执行桌面输入；DSH-406 实际安装 PyPI SDK 0.3.0rc2，与 0.4.0-rc.1 文档基线存在版本差；DSH-501 至 DSH-505 以固定 commit 的官方资料和局部运行验证为主。多数章节的模型侧使用本机回环的脚本化受控测试模型，不代表真实模型能力；请勿把某章示例或局部实测当作 DSH 全部能力都已人工验证。

## 完整章节目录

本教程共六个模块、30 篇文章。章节状态以 [ROADMAP.md](ROADMAP.md) 为准；点击文章名可查看各章的学习目标、主要内容、前置条件、实战案例、技术依据、配图计划和目录状态。

### 模块一：DSH 快速入门（5 篇）

| 编号 | 文章 | 学习重点 | 状态 |
| --- | --- | --- | --- |
| DSH-101 | [认识 DeepSeek Harness：定位、入口形态与能力边界](chapters/01-quick-start/01-what-is-dsh/README.md) | 产品定位、入口形态、能力地图和学习路径 | READY |
| DSH-102 | [安装与首次启动：运行 DSH Web UI](chapters/01-quick-start/02-install-and-launch/README.md) | npm 启动、token 与会话、默认工作区和安全停止 | READY |
| DSH-103 | [配置模型与凭据：DeepSeek、第三方提供商和自定义端点](chapters/01-quick-start/03-configure-models/README.md) | 模型与凭据分层、环境后备、四种协议、自定义端点与模型选择 | READY |
| DSH-104 | [工作区、会话与模式：把 DSH 带入真实项目](chapters/01-quick-start/04-workspace-and-modes/README.md) | 工作区目录、会话上下文、标准模式与聊天模式 | READY |
| DSH-105 | [第一个代码任务：让 DSH 修改、运行并验证](chapters/01-quick-start/05-first-code-task/README.md) | 指令、工具调用、审批、差异检查和测试验收 | READY |

### 模块二：DSH 核心功能（6 篇）

| 编号 | 文章 | 学习重点 | 状态 |
| --- | --- | --- | --- |
| DSH-201 | [代码上下文与文件工具：read、grep、glob、edit 与 apply_patch](chapters/02-core/01-files-and-code-context/README.md) | 定位文件、读取上下文、最小修改和可核对输出 | READY |
| DSH-202 | [命令执行与后台任务：Bash、job_* 与终端工具](chapters/02-core/02-shell-and-jobs/README.md) | 前后台命令、输出收集、终止任务和终端扩展 | READY |
| DSH-203 | [长任务管理：计划模式、Goal 与待办清单](chapters/02-core/03-plan-goal-todo/README.md) | `/plan` 评审、跨轮次 Goal、待办状态与停止条件 | READY |
| DSH-204 | [委派与协作：Subagent、Agent Teams 与共享任务板](chapters/02-core/04-subagents-and-agent-teams/README.md) | 上下文隔离与继承、成员通信、任务认领和写入边界 | READY |
| DSH-205 | [联网、视觉与 Office：网页检索、图像输入和文档处理](chapters/02-core/05-web-image-office/README.md) | 网页取证、图像输入、office 技能与渲染校验 | READY |
| DSH-206 | [Schedule 自动化：把提醒和重复任务交给 DSH](chapters/02-core/06-schedule-automation/README.md) | 重复规则、投递目标、运行记录和宿主边界 | READY |

### 模块三：DSH 扩展与定制（5 篇）

| 编号 | 文章 | 学习重点 | 状态 |
| --- | --- | --- | --- |
| DSH-301 | [Profile、Bundle 与插件管理：安装、启用和回退扩展](chapters/03-extension/01-profiles-and-plugin-management/README.md) | Profile 分层、Bundle 安装、兼容性检查和配置回退 | READY |
| DSH-302 | [插件开发入门：编写并挂载一个自定义工具插件](chapters/03-extension/02-first-plugin-and-tool/README.md) | Cordis `apply`、依赖注入、`defineTool` 和本地加载 | READY |
| DSH-303 | [Skills 与 Agent 预设：定制可复用流程和会话能力](chapters/03-extension/03-skills-and-agent-presets/README.md) | 项目级技能、加载优先级、调用策略与预设选择 | READY |
| DSH-304 | [MCP 扩展：接入外部工具、资源与项目记忆](chapters/03-extension/04-mcp-integration/README.md) | stdio 与 Streamable HTTP、工具发现、记忆验证和安全边界 | READY |
| DSH-305 | [自动电脑操作：让 DSH 在授权桌面应用中执行任务](chapters/03-extension/05-computer-use/README.md) | 系统权限、应用授权、PTC 操作和失败边界 | READY |

### 模块四：DSH 项目实战（6 篇）

| 编号 | 文章 | 学习重点 | 状态 |
| --- | --- | --- | --- |
| DSH-401 | [项目一：接手陌生仓库，完成可复现的缺陷修复](chapters/04-projects/01-bugfix-and-regression/README.md) | 复现、定位、回归测试、最小修复和验收证据 | READY |
| DSH-402 | [项目二：用 Agent Teams 完成跨模块重构](chapters/04-projects/02-team-refactor/README.md) | 任务拆分、共享任务板、集成复核和测试回归 | READY |
| DSH-403 | [项目三：用 Office 技能生成并校验项目周报](chapters/04-projects/03-office-weekly-report/README.md) | 本地项目数据、Word 周报、渲染预览和交付校验 | READY |
| DSH-404 | [项目四：用 Schedule 搭建每日项目巡检](chapters/04-projects/04-scheduled-project-audit/README.md) | 定时投递、检查清单、运行记录和清理策略 | READY |
| DSH-405 | [项目五：开发并验证一个可安装的插件包](chapters/04-projects/05-plugin-package/README.md) | Bundle 清单、工具注册、版本兼容、安装和卸载验证 | READY |
| DSH-406 | [项目六：用 Python SDK 将 DSH 接入自动化流水线](chapters/04-projects/06-python-sdk-pipeline/README.md) | 隔离 Home、`DeepSeekHarness`、会话复用和结果验收 | READY |

### 模块五：DSH 技术架构与源码分析（5 篇）

| 编号 | 文章 | 学习重点 | 状态 |
| --- | --- | --- | --- |
| DSH-501 | [整体架构：Cordis 插件树、Profile 与 Bundle](chapters/05-architecture/01-cordis-profile-bundle/README.md) | 一切皆插件、服务、可逆副作用和配置分层 | READY |
| DSH-502 | [Agent Loop：一个轮次如何组装请求、调用工具并推进](chapters/05-architecture/02-agent-loop-turn/README.md) | Turn、Step、请求组装、工具循环和恢复边界 | READY |
| DSH-503 | [工具系统：注册表、执行流水线、策略钩子与结果记录](chapters/05-architecture/03-tool-pipeline/README.md) | 作用域、Schema、三段流水线、审批与结果持久化 | READY |
| DSH-504 | [会话日志与持久化：模型可见即已记录](chapters/05-architecture/04-session-persistence/README.md) | 追加日志、事件回放、投影、压缩与会话恢复 | READY |
| DSH-505 | [多智能体运行时：Subagent、Agent Teams 与协作边界](chapters/05-architecture/05-multi-agent-runtime/README.md) | 提供方接口、成员关系、共享任务板与并发边界 | READY |

### 模块六：DSH 最佳实践（3 篇）

| 编号 | 文章 | 学习重点 | 状态 |
| --- | --- | --- | --- |
| DSH-601 | [项目上下文设计：用 AGENTS.md、工作区与 Skills 建立稳定协作边界](chapters/06-best-practices/01-project-context/README.md) | 指令链、嵌套加载、Skills 分工和上下文预算 | READY |
| DSH-602 | [模型与成本策略：主模型、辅助模型、推理等级与数据边界](chapters/06-best-practices/02-models-and-cost/README.md) | 辅助模型路由、推理等级、上下文计量和日志上传 | READY |
| DSH-603 | [安全与可复现交付：权限、沙箱、凭据和验收证据](chapters/06-best-practices/03-security-and-reproducibility/README.md) | 权限预设、审批、沙箱边界、凭据保护和验收证据 | READY |

## 学习路线

### 主线：从会用到能交付

按 **模块一 → 模块二 → 模块三 → 模块四** 学习。模块一建立可运行环境和最小闭环；模块二掌握核心协作原语；模块三学会扩展和定制；模块四把能力用于完整项目。模块五、六按需穿插：想读源码时先学模块五，想建立团队规范时先学模块六。

### 插件与架构方向

`DSH-101` → `DSH-102` → `DSH-201` → `DSH-301` → `DSH-302` → `DSH-501` → `DSH-502` → `DSH-503` → `DSH-504` → `DSH-505`，配合 `DSH-405` 完成可安装插件包。重点理解 Profile/Bundle 分层、Cordis 插件和工具执行流水线。

### 自动化与实战方向

`DSH-101` 至 `DSH-105` → `DSH-201`、`DSH-202`、`DSH-206` → `DSH-304`、`DSH-305` → `DSH-402`、`DSH-403`、`DSH-404`、`DSH-406` → `DSH-602`、`DSH-603`。重点是任务拆分、外部能力接入、定时投递和安全边界，而不是介绍通用自动化概念。

各章具体前置条件以对应章节目录中的 `README.md` 为准；入门主线建议按编号顺序学习。

## 项目结构与本地检查

```text
deepseek-harness-101/
├── .github/workflows/    # 文档检查工作流
├── assets/               # 项目级共享素材
├── chapters/             # 六个模块、30 篇文章
├── docs/evidence/        # 全部 30 篇的脱敏实测记录
├── scripts/              # 文档检查器与自动测试
├── CHANGELOG.md          # 版本变更记录
├── CONTRIBUTING.md       # 贡献指南
├── LICENSE               # 教程内容：CC BY 4.0
├── LICENSE-MIT           # 代码：MIT License
├── README.md             # 项目首页
├── ROADMAP.md            # 里程碑与完整章节规划表
└── THIRD_PARTY_NOTICES.md # 第三方组件与许可证说明
```

每个章节拥有独立目录，正式图片位于该章的 `imges/` 目录（这是项目固定拼写，不是 `images`），需要独立代码的章节使用 `examples/`。图表在 `imges/archify/` 中保留原生 JSON、交互 HTML 与最终图片。

仓库检查只依赖 Python 3.10+ 标准库；CI 使用 Python 3.12。在仓库根目录运行：

```bash
python3 scripts/check_all.py
python3 -m unittest discover -s scripts/tests -p 'test_*.py' -v
```

检查覆盖 30 篇的目录与状态、完成稿结构、图片与 Archify 源配对、内部链接、锚点和敏感信息。自动检查不能替代技术事实、图片语义、版权与语言质量的人工复核。

## DeepSeek Harness 官方链接

- 官方项目：[deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness)
- 官方文档：[DeepSeek Harness Documentation](https://deepseek-harness.github.io/deepseek-harness/)
- 当前基线：[DSH v0.4.0-rc.1 官方标签](https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.4.0-rc.1)
- 官方仓库许可证：[MIT License](https://github.com/deepseek-ai/deepseek-harness/blob/master/LICENSE)

本教程独立编写；官方项目与文档是技术事实的主要依据。第三方名称、图标与商标归其权利人所有。

## 贡献方式

欢迎通过 [GitHub Issues](https://github.com/java2coffee/deepseek-harness-101/issues) 报告错别字、事实错误和命令失效，也欢迎 Pull Request 改进教程、图表与检查脚本。开始较大改动前，请先开 Issue 对齐范围，并阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

贡献时请遵守以下边界：

- 技术结论必须有官方依据或可复现实测，不能编造命令、输出、截图或运行结果。
- 提交前运行 `python3 scripts/check_all.py` 和自动测试；新增或修改检查规则时要补测试。
- 不要提交 API Key、Token、Cookie、账号信息、私有工作区内容或本机配置。
- 截图必须来自实际运行的 DSH，先脱敏；图片放入对应章节的 `imges/`。
- 章节状态变更由维护者根据独立验收结果处理，不要自行修改 READY 状态。

## 许可证

本仓库按内容类型分别许可：

- **教程内容**：文章正文、章节 README、项目文档、配图与图表采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，完整法律文本见 [LICENSE](LICENSE)。转载或改编时请署名 `DeepSeek Harness 101`，注明来源、许可与是否修改。
- **代码**：检查脚本、GitHub Actions 配置与示例代码采用 [MIT License](https://opensource.org/license/mit)，完整文本见 [LICENSE-MIT](LICENSE-MIT)；保留版权与许可声明。版权持有人为 `java2coffee`。
- **第三方内容**：图表内嵌的 Archify 运行时代码与字体等仍按各自许可证使用；完整说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

上述许可证不改变第三方组件原有的许可、署名或商标要求。

## 致谢

- [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness)：本教程介绍的产品与官方技术来源。
- [Archify](https://github.com/tt-a1i/archify)：技术图表的绘图工具，版本与许可证见第三方声明。
- [ClaudeCode101](https://github.com/surfalytics/ClaudeCode101)：仅作为教程组织与开源呈现方式的参考，未复制其代码或正文。

欢迎关注 [CHANGELOG.md](CHANGELOG.md) 了解项目进展。
