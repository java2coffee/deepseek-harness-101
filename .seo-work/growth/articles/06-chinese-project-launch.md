# DeepSeek Harness 101：面向中文开发者的 31 篇开源图文教程

> 状态：草稿，未发布  
> 项目：DeepSeek Harness 101（非官方社区教程）  
> 仓库：https://github.com/java2coffee/deepseek-harness-101

DeepSeek Harness（DSH）是一个快速演进的开源智能体运行框架。它可以接入模型、工具、插件、MCP 和多种运行入口，但对第一次上手的中文开发者来说，真正困难的地方往往不是某一个按钮，而是：入口怎么选、模型怎么配、工具怎么用、扩展怎么做、源码从哪里读。

DeepSeek Harness 101 就是围绕这些问题整理的一套中文图文教程。项目包含 6 个模块、31 篇文章，从安装与首次启动开始，逐步进入核心功能、扩展与定制、项目实战、源码架构和最佳实践。

项目地址：https://github.com/java2coffee/deepseek-harness-101

在线教程：https://java2coffee.github.io/deepseek-harness-101/

> 本项目是非官方社区教程，与 DeepSeek 官方没有隶属、合作或背书关系。DeepSeek Harness 的名称、界面与相关权利归其权利人所有。

## 包含什么

- **模块一：DSH 快速入门（6 篇）**：认识 DSH、安装与启动、桌面版使用、配置模型与凭据、工作区与会话、第一个代码任务。
- **模块二：DSH 核心功能（6 篇）**：文件与代码上下文、Bash 与后台任务、计划/Goal/待办、Subagent 与 Agent Teams、联网/视觉/Office、Schedule 自动化。
- **模块三：DSH 扩展与定制（5 篇）**：Profile/Bundle/插件管理、编写工具插件、Skills 与 Agent 预设、MCP、自动电脑操作。
- **模块四：DSH 项目实战（6 篇）**：缺陷修复、Agent Teams 重构、Office 周报、定时巡检、可安装插件包、Python SDK 流水线。
- **模块五：技术架构与源码分析（5 篇）**：Cordis 插件树、Agent Loop、工具执行流水线、会话日志、多智能体运行时。
- **模块六：DSH 最佳实践（3 篇）**：项目上下文、模型与成本、安全与可复现交付。

## 它和一般教程有什么不同

### 1. 只讲 DSH，不写通用 AI 入门

每篇文章都围绕 DSH 的真实入口、功能、约束和源码依据展开。它不会用大量篇幅解释 LLM、Agent、Skill 的通用概念，也不会把其他工具的教程改个名字。

### 2. 图文、示例和验证记录一起给出

项目包含真实操作截图、技术图表、关键章节的可运行示例，以及脱敏后的实测记录。每章都记录验证环境和验证范围；有些章节使用脚本化受控测试模型验证工具与界面流程，并不代表真实模型能力。阅读时可以看到哪些结论来自实际运行，哪些只是官方文档说明。

### 3. 先给出边界，再给结论

涉及凭据、工作区、Profile、插件、MCP 和桌面操作的内容，都在隔离环境或测试条件中进行。教程会明确哪些路径已经实测、哪些没有验证，避免把“页面能打开”写成“功能全部可用”。

### 4. 可以按路线读，也可以按问题查

项目提供主线学习路线：模块一 → 模块二 → 模块三 → 模块四。模块五和模块六作为进阶方向，可以按需阅读。完整的章节目录、学习重点和链接都在 README 中。

## 适合谁

- 希望从零开始学习 DSH 的中文开发者，不需要 DSH 使用经验；
- 已能使用终端、Git 和基本命令行工具，希望用 DSH 处理真实项目的开发者；
- 希望了解 DSH 模型接入、工具执行、会话、插件、MCP、自动化、Agent Teams 与源码架构的读者；
- 正在评估 DSH，需要可复现步骤和明确能力边界的团队。

阅读前建议准备 Node.js/npm 等基础环境；各章会在正文中列出具体前置条件与验证环境。

## 从哪里开始

- [项目首页](https://github.com/java2coffee/deepseek-harness-101)
- [认识 DeepSeek Harness](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/01-what-is-dsh/)
- [安装与首次启动](https://java2coffee.github.io/deepseek-harness-101/chapters/01-quick-start/02-install-and-launch/)
- [完整章节目录](https://java2coffee.github.io/deepseek-harness-101/chapters/)
- [技术架构总览](https://java2coffee.github.io/deepseek-harness-101/chapters/05-architecture/01-cordis-profile-bundle/)

## 开源与贡献

本项目采用 MIT License，教程正文、检查脚本、GitHub Actions 配置与示例代码均按该许可证提供。仓库内置结构、图片、链接和敏感信息检查，贡献前可以在本地运行检查脚本。

欢迎通过 GitHub Issues 报告错别字、事实错误和失效命令，也欢迎提交 Pull Request 改进教程、图表与检查脚本。对于较大的改动，建议先开 Issue 对齐范围。

项目地址：https://github.com/java2coffee/deepseek-harness-101

如果这套教程对你有帮助，欢迎阅读、反馈和引用；如果发现事实或环境差异，也欢迎用可复现的方式指出。
