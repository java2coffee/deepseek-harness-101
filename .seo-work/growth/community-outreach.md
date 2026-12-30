# DeepSeek Harness 101 社区推广文案与外部引用执行稿

> 状态：文案已准备，未发布、未发送、未提交 Issue 或 PR  
> 适用日期：2026-12-29  
> 项目：DeepSeek Harness 101（非官方社区教程）  
> 仓库：https://github.com/java2coffee/deepseek-harness-101

## 1. 官方社区资源推荐文案

### 建议发布位置

- 仓库：`deepseek-ai/deepseek-harness`
- 位置：GitHub Discussions
- 建议分类：`General`
- 不建议分类：`Show Your Plugins!`（该分类用于插件展示，本资源是教程）
- 发布前确认：官方 CONTRIBUTING 鼓励社区撰写 DeepSeek Harness 博客文章和操作指南；如果维护者认为资源推荐不适合该分类，应尊重其建议，不重复发布。

### 标题

社区教程资源：DeepSeek Harness 101（30 篇中文图文教程，非官方）

### 正文

大家好，

我整理并开源了一套 DeepSeek Harness 中文图文教程，项目名为 **DeepSeek Harness 101**。它是非官方社区项目，与 DeepSeek 官方没有隶属、合作或背书关系。

项目地址：https://github.com/java2coffee/deepseek-harness-101

在线教程：https://java2coffee.github.io/deepseek-harness-101/

内容包含 6 个模块、30 篇教程：

- 快速入门：认识 DSH、安装、桌面版使用、模型配置与 Python SDK；
- 核心功能：文件工具、Bash、计划/Goal、Subagent、Agent Teams、MCP、Schedule；
- 扩展与定制：Profile、Bundle、插件开发、Skills、MCP；
- 项目实战：缺陷修复、团队重构、Office 周报、定时巡检、插件包、Python SDK；
- 源码架构：Cordis 插件树、Agent Loop、工具流水线、会话日志、多智能体运行时；
- 最佳实践：项目上下文、模型与成本、安全与可复现交付。

教程只讨论 DSH 本身，不单独介绍通用 LLM、Agent、Skill 概念。每章记录了验证环境和验证范围；部分章节使用脚本化受控测试模型验证工具、界面和流程，这些结果不代表真实模型能力。

完整目录：https://java2coffee.github.io/deepseek-harness-101/chapters/

如果这份中文资源对社区有帮助，欢迎阅读和反馈。也欢迎指出事实错误、失效命令或版本差异。若这条内容不适合当前分类，请告知，我会调整或删除。

### 短版

> 分享一套非官方的 DeepSeek Harness 中文图文教程：6 个模块、30 篇文章，覆盖安装、模型配置、Python SDK、核心功能、插件、Skills、MCP、项目实战、源码架构与最佳实践。项目记录了各章验证环境和未验证范围，适合中文开发者查阅：https://java2coffee.github.io/deepseek-harness-101/

## 2. Awesome DeepSeek Harness PR 文案

目标仓库：https://github.com/awesome-deepseekharness/awesome-deepseek-harness

规则依据：`CONTRIBUTING.md` 要求在同一个 PR 中同时修改 `README.md` 和 `README.zh.md`，一项目一 PR，并写明 DSH 关系、许可证、星数和无重复项。该列表有 `Learning & Guides` 分类。

### PR 标题

`Add java2coffee/deepseek-harness-101 to Learning & Guides`

### PR 正文建议

- **Relation to DSH**：A Chinese-language open-source tutorial series about DeepSeek Harness. It covers installation, the Web UI, model providers, tools, Skills, MCP, plugins, project practice, the agent loop, and architecture. It is not a plugin.
- **Content**：6 modules, 30 chapters; links below.
- **License**：MIT License (tutorial content, scripts, and example code).
- **Stars**：`1` as observed on 2026-12-29; update this number before submitting.
- **Duplicate check**：Searched both READMEs for `java2coffee/deepseek-harness-101`; no existing entry.
- **Why Learning & Guides**：The list has a Learning & Guides category for tutorials, handbooks, and principles. This project is a structured Chinese tutorial series rather than a plugin.

### 建议条目（README.md）

```markdown
| [java2coffee/deepseek-harness-101](https://github.com/java2coffee/deepseek-harness-101) | 30-chapter Chinese tutorial series covering DSH installation, tools, Skills, MCP, plugins, project practice, architecture, and best practices | 1 |
```

### 建议条目（README.zh.md）

```markdown
| [java2coffee/deepseek-harness-101](https://github.com/java2coffee/deepseek-harness-101) | 30 篇中文图文教程，覆盖 DSH 安装、工具、Skills、MCP、插件、项目实战、架构与最佳实践 | 1 |
```

提交前以仓库最新格式与当前星数为准。项目没有 `dsh-plugin` 主题，因为它是教程而不是插件；不要为了进入列表而添加不相关标签。

## 3. libukai/awesome-deepseek-harness 建议文案

目标仓库：https://github.com/libukai/awesome-deepseek-harness

该仓库 README 标示 Issues welcome，并维护“分析教程”表。未发现独立 CONTRIBUTING 文件，建议先用简短 Issue 征询维护者意见。

### Issue 标题

建议收录教程资源：DeepSeek Harness 101（30 篇中文图文教程）

### Issue 正文

你好，

看到仓库的“分析教程”表，想推荐一个非官方社区教程项目：

https://github.com/java2coffee/deepseek-harness-101

它包含 6 个模块、30 篇中文图文教程，覆盖安装、模型配置、Python SDK、文件工具、Bash、Subagent、Agent Teams、Skills、MCP、插件、项目实战、Cordis 插件树、Agent Loop、工具流水线、会话日志与最佳实践。

建议在“分析教程”表中补充一行：

| 教程 | 形式 | 内容 |
| --- | --- | --- |
| [DeepSeek Harness 101](https://github.com/java2coffee/deepseek-harness-101) | 中文图文教程 | 30 篇，覆盖安装配置、核心功能、插件/Skills/MCP、项目实战、源码架构与最佳实践 |

项目采用 MIT License；不属于官方项目，也不含付费内容。如果不符合收录标准，忽略即可，谢谢。

## 4. free-programming-books-zh_CN PR 文案

目标仓库：https://github.com/justjavac/free-programming-books-zh_CN

该仓库 README 明确欢迎投稿并使用 Pull Request；AI 分类已收录多份免费中文教程。

### PR 标题

`Add DeepSeek Harness tutorial to AI section`

### 建议条目

放在 AI 分类：

```markdown
* [DeepSeek Harness 零基础保姆级教程](https://github.com/java2coffee/deepseek-harness-101)
```

### PR 正文建议

- 项目是免费的中文图文教程，6 个模块、30 篇；
- 非官方社区项目；
- 项目采用 MIT License；
- 已确认 AI 分类中没有同一项目；
- 只新增这一行，不修改其他条目。

## 5. 发布前检查清单

- [ ] 官方社区和 Awesome List 的最新规则已重新阅读；
- [ ] 站点已上线并已确认可访问；发布前检查 `https://java2coffee.github.io/deepseek-harness-101/` 与对应章节链接；
- [ ] 目标列表中没有同一项目；
- [ ] 星数、许可证、项目描述和平台要求一致；
- [ ] 文案说明了非官方身份，不夸大验证范围；
- [ ] 没有“求 Star”“求转发”“互赞”等表述；
- [ ] 没有使用自动化账号、批量私信或重复发帖；
- [ ] 发布账号为维护者本人，且已确认所需权限；
- [ ] 发布后在同一周把外部引用记录到 `metrics.csv` 的备注中。

## 6. 不建议使用的渠道或方式

- 不使用无关的 AI 工具列表强行提交教程项目；
- 不在官方仓库 `Show Your Plugins!` 分类发布教程；
- 不在相关项目的 Discussions 中发广告式内容；
- 不向多个维护者重复发送相同私信；
- 不购买 Star、流量、评论或外链；
- 不把一篇文章机械复制成多份投稿。

## 7. 备选目标与状态

- `fendouai/awesome-deepseek-harness`：README 目录包含 `Tutorials & Learning` 与 `Submit a Project`，但本次未完整读取到提交格式，需人工确认后再提交。
- `wsxiaoys/awesome-ai-coding`：通用 AI Coding 列表，没有明确教程分类；不列入首批。
- `deepseek-ai/awesome-deepseek-agent`：面向 DeepSeek 模型集成到其他工具的指南，本项目不是该格式，不提交。
- `awesome-dsh-plugin/awesome-dsh-plugin`、`Dominic789654/awesome-deepseek-harness`、`0xsline/awesome-deepseek-harness`：以插件/工具/基础设施为主，本次不强行提交教程。
