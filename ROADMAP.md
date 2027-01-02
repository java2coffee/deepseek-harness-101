# ROADMAP

> 最后更新：2027-01-02  
> 当前阶段：六个模块 31 篇教程生产与独立验收完成；DSH-101 至 DSH-105、DSH-201 至 DSH-206、DSH-301 至 DSH-305、DSH-401 至 DSH-407、DSH-501 至 DSH-505 与 DSH-601 至 DSH-603 均已通过独立质量验收并标记 READY  
> 下一步：按 DSH 版本变化复核受影响章节，并继续扩充可复现实验与读者反馈修正  
> 章节状态：31 篇全部为 READY；无规划中或待复核章节

## 里程碑

| 阶段 | 状态 | 目标 | 退出条件 |
| --- | --- | --- | --- |
| M0 项目初始化 | 已完成（2026-12-28） | 建立可恢复的项目骨架、约束和状态文档 | 目录、规范和环境记录齐全 |
| M1 教程目录规划 | 已完成（2026-12-28） | 根据真实功能清单确定六模块 30 篇正式目录 | 30 篇文章均有编号、英文目录、章节 README、独立 `images/` 和完整规划；首页与路线图完成 |
| M2 技术基线冻结与样章验证 | 已完成（2026-12-29） | 用干净环境验证工具链、素材、来源和写作规范 | DSH 版本与官方 commit 冻结；测试 profile 干净可复现；至少完成一个完整样章及其真实配图、代码示例与逐项来源复核 |
| M3 教程生产 | 已完成（2026-12-29） | 按模块依赖顺序完成其余章节 | 30 篇正文、配图、示例与来源记录齐全；每篇通过事实核查 |
| M4 复核与发布准备 | 已完成（2026-12-29） | 完成全量技术、文字、图片、版权和结构复核 | 所有章节通过复核；许可与发布清单确认；远程创建或推送已另行取得明确批准 |
| M5 快速入门补强 | 已完成（2026-12-30） | 在模块一新增桌面版使用章节并顺延后续编号 | DSH-103 正文、11 张配图、导航与全部索引同步；当时 31 篇检查通过（随后 DSH-105/106 删除后一度为 29 篇） |
| M6 Python SDK 快速入门 | 已完成（2026-12-30） | 在模块一新增 DSH Python SDK 使用章节 | DSH-105 正文、3 张配图、导航、索引、站点与独立验收报告同步；当时项目为六个模块 30 篇 |
| M7 模块四工作台补强 | 已完成（2027-01-01） | 在模块四新增个人工作台章节并顺延后续编号 | DSH-401 正文、7 张引用配图、证据、导航与全部索引同步；DSH-402 至 DSH-407 顺延；项目为六个模块 31 篇 |

## 当前推进顺序

1. 已在隔离的 `DSH_HOME` 或干净测试 profile 中核对 `@deepseek-ai/dsh@0.4.0-rc.1` 的实际表现并记录测试环境；后续更新继续避免修改读者现有 profile。
2. DSH 版本与官方仓库 commit 冻结在 `0.4.0-rc.1` 与 `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`；各章继续记录适用版本与访问日期，涉及 PyPI SDK 等独立组件的章节同时标注实际安装版本。
3. 六个模块 31 篇均已通过独立验收并标记 READY；各章仍只做声明范围内的部分验证，后续按 DSH 版本变化复核受影响章节。
4. 内容更新保持“先取证、再写作”：官方资料固定到 commit，实际运行留下脱敏证据，不以规划或未验证推断替代正文。
5. 技术图表按内容选择形式：模块一、二的架构图沿用已验证的 Archify 3.5.0 流程并保留源文件；模块三至六使用真实界面或工具详情局部裁切截图，不使用占位图或示意图冒充运行结果。
6. 按 [CONTRIBUTING.md](CONTRIBUTING.md) 提交贡献；提交前运行 `python3 scripts/check_all.py` 与自动测试。文章只有通过独立质量验收后才能标记 READY，规划内容不得当作完成稿。

## 完整章节规划表

状态说明：**规划完成，正文未编写**表示目录、学习目标、主要内容和配图计划已建立，正文、正式图片和代码示例尚未产出；**已完成**表示正文、配图、来源与自动检查闭环已满足；**READY**表示在已完成基础上通过独立验收并达到文章级发布条件。图片数量为下限计划；配图内容与采集方式见各章 README。

| 编号 | 模块 | 文章 | 英文目录 | 前置章节 | 图片计划 | examples | 状态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DSH-101 | 快速入门 | [认识 DeepSeek Harness：定位、入口形态与能力边界](chapters/01-quick-start/01-what-is-dsh/README.md) | `chapters/01-quick-start/01-what-is-dsh` | 无 | 2 | 无 | READY |
| DSH-102 | 快速入门 | [安装与首次启动：桌面版、npm 与 Python SDK](chapters/01-quick-start/02-install-and-launch/README.md) | `chapters/01-quick-start/02-install-and-launch` | DSH-101 | 2 | 无 | READY |
| DSH-103 | 快速入门 | [DeepSeek Harness 桌面版使用：界面、首次配置与实战任务](chapters/01-quick-start/03-dsh-desktop-usage/README.md) | `chapters/01-quick-start/03-dsh-desktop-usage` | DSH-102 | 2 | 无 | READY |
| DSH-104 | 快速入门 | [模型配置：DeepSeek、目录提供方与自定义提供方](chapters/01-quick-start/04-configure-models/README.md) | `chapters/01-quick-start/04-configure-models` | DSH-102 | 2 | 有 | READY |
| DSH-105 | 快速入门 | [DSH Python SDK：安装、运行与隔离边界](chapters/01-quick-start/05-dsh-python-sdk/README.md) | `chapters/01-quick-start/05-dsh-python-sdk` | DSH-102 | 2 | 无 | READY |
| DSH-201 | 核心功能 | [插件：查找、安装、开发与验证](chapters/02-core/01-plugins-and-verification/README.md) | `chapters/02-core/01-plugins-and-verification` | DSH-103 | 2 | 无 | READY |
| DSH-202 | 核心功能 | [命令执行与后台任务：Bash、job_* 与终端工具](chapters/02-core/02-shell-and-jobs/README.md) | `chapters/02-core/02-shell-and-jobs` | DSH-103 | 2 | 有 | READY |
| DSH-203 | 核心功能 | [长任务管理：计划模式、Goal 与待办清单](chapters/02-core/03-plan-goal-todo/README.md) | `chapters/02-core/03-plan-goal-todo` | DSH-103 | 2 | 无 | READY |
| DSH-204 | 核心功能 | [委派与协作：Subagent、Agent Teams 与共享任务板](chapters/02-core/04-subagents-and-agent-teams/README.md) | `chapters/02-core/04-subagents-and-agent-teams` | DSH-103 | 2 | 无 | READY |
| DSH-205 | 核心功能 | [联网、视觉与 Office：网页检索、图像输入和文档处理](chapters/02-core/05-web-image-office/README.md) | `chapters/02-core/05-web-image-office` | DSH-103、DSH-104 | 3 | 无 | READY |
| DSH-206 | 核心功能 | [Schedule 自动化：把提醒和重复任务交给 DSH](chapters/02-core/06-schedule-automation/README.md) | `chapters/02-core/06-schedule-automation` | DSH-103 | 2 | 无 | READY |
| DSH-301 | 扩展与定制 | [Profile、Bundle 与插件管理：安装、启用和回退扩展](chapters/03-extension/01-profiles-and-plugin-management/README.md) | `chapters/03-extension/01-profiles-and-plugin-management` | DSH-102 | 2 | 有 | READY |
| DSH-302 | 扩展与定制 | [插件开发入门：编写并挂载一个自定义工具插件](chapters/03-extension/02-first-plugin-and-tool/README.md) | `chapters/03-extension/02-first-plugin-and-tool` | DSH-201、DSH-301 | 2 | 有 | READY |
| DSH-303 | 扩展与定制 | [Skills 与 Agent 预设：定制可复用流程和会话能力](chapters/03-extension/03-skills-and-agent-presets/README.md) | `chapters/03-extension/03-skills-and-agent-presets` | DSH-301 | 2 | 有 | READY |
| DSH-304 | 扩展与定制 | [MCP 扩展：接入外部工具、资源与项目记忆](chapters/03-extension/04-mcp-integration/README.md) | `chapters/03-extension/04-mcp-integration` | DSH-301 | 2 | 有 | READY |
| DSH-305 | 扩展与定制 | [自动电脑操作：让 DSH 在授权桌面应用中执行任务](chapters/03-extension/05-computer-use/README.md) | `chapters/03-extension/05-computer-use` | DSH-102、DSH-104 | 2 | 有 | READY |
| DSH-401 | 项目实战 | [项目一：打造你的专属 DeepSeek Harness 工作台](chapters/04-projects/01-personal-workbench/README.md) | `chapters/04-projects/01-personal-workbench` | DSH-102、DSH-103、DSH-104、DSH-301 | 2 | 无 | READY |
| DSH-402 | 项目实战 | [项目二：接手陌生仓库，完成可复现的缺陷修复](chapters/04-projects/02-bugfix-and-regression/README.md) | `chapters/04-projects/02-bugfix-and-regression` | DSH-103、DSH-202、DSH-203 | 2 | 有 | READY |
| DSH-403 | 项目实战 | [项目三：用 Agent Teams 完成跨模块重构](chapters/04-projects/03-team-refactor/README.md) | `chapters/04-projects/03-team-refactor` | DSH-204、DSH-402 | 2 | 有 | READY |
| DSH-404 | 项目实战 | [项目四：用 Office 技能生成并校验项目周报](chapters/04-projects/04-office-weekly-report/README.md) | `chapters/04-projects/04-office-weekly-report` | DSH-205、DSH-402 | 2 | 有 | READY |
| DSH-405 | 项目实战 | [项目五：用 Schedule 搭建每日项目巡检](chapters/04-projects/05-scheduled-project-audit/README.md) | `chapters/04-projects/05-scheduled-project-audit` | DSH-206、DSH-402 | 2 | 有 | READY |
| DSH-406 | 项目实战 | [项目六：开发并验证一个可安装的插件包](chapters/04-projects/06-plugin-package/README.md) | `chapters/04-projects/06-plugin-package` | DSH-301、DSH-302 | 2 | 有 | READY |
| DSH-407 | 项目实战 | [项目七：用 Python SDK 将 DSH 接入自动化流水线](chapters/04-projects/07-python-sdk-pipeline/README.md) | `chapters/04-projects/07-python-sdk-pipeline` | DSH-102、DSH-301 | 2 | 有 | READY |
| DSH-501 | 技术架构与源码分析 | [整体架构：Cordis 插件树、Profile 与 Bundle](chapters/05-architecture/01-cordis-profile-bundle/README.md) | `chapters/05-architecture/01-cordis-profile-bundle` | DSH-301、DSH-302 | 2 | 无 | READY |
| DSH-502 | 技术架构与源码分析 | [Agent Loop：一个轮次如何组装请求、调用工具并推进](chapters/05-architecture/02-agent-loop-turn/README.md) | `chapters/05-architecture/02-agent-loop-turn` | DSH-501 | 2 | 无 | READY |
| DSH-503 | 技术架构与源码分析 | [工具系统：注册表、执行流水线、策略钩子与结果记录](chapters/05-architecture/03-tool-pipeline/README.md) | `chapters/05-architecture/03-tool-pipeline` | DSH-502 | 2 | 无 | READY |
| DSH-504 | 技术架构与源码分析 | [会话日志与持久化：模型可见即已记录](chapters/05-architecture/04-session-persistence/README.md) | `chapters/05-architecture/04-session-persistence` | DSH-502 | 2 | 无 | READY |
| DSH-505 | 技术架构与源码分析 | [多智能体运行时：Subagent、Agent Teams 与协作边界](chapters/05-architecture/05-multi-agent-runtime/README.md) | `chapters/05-architecture/05-multi-agent-runtime` | DSH-204、DSH-502 | 2 | 无 | READY |
| DSH-601 | 最佳实践 | [项目上下文设计：用 AGENTS.md、工作区与 Skills 建立稳定协作边界](chapters/06-best-practices/01-project-context/README.md) | `chapters/06-best-practices/01-project-context` | DSH-103、DSH-303 | 2 | 有 | READY |
| DSH-602 | 最佳实践 | [模型与成本策略：主模型、辅助模型、推理等级与数据边界](chapters/06-best-practices/02-models-and-cost/README.md) | `chapters/06-best-practices/02-models-and-cost` | DSH-104、DSH-301 | 2 | 有 | READY |
| DSH-603 | 最佳实践 | [安全与可复现交付：权限、沙箱、凭据和验收证据](chapters/06-best-practices/03-security-and-reproducibility/README.md) | `chapters/06-best-practices/03-security-and-reproducibility` | DSH-103、DSH-402、DSH-602 | 2 | 有 | READY |

当前规模：**31 篇 READY 文章、31 个独立章节目录、31 个独立 `images/` 目录、16 个 `examples/` 目录、63 项下限配图计划**。实际交付 140 张章节图片文件：模块一 39 张（含 3 张 Archify 图表、DSH-103 的 11 张桌面版配图与 2 张工作区既有未引用截图、DSH-104 的 9 张模型配置配图、DSH-105 的 3 张 Python SDK 配图）、模块二 23 张（DSH-201 的 8 张来源页面配图）、模块三 13 张、模块四 34 张（DSH-401 含 1 张维护者提供的概览图、1 张维护者新增的 DSH Market 配图、1 张 Archify 图表的 PNG/SVG 两个导出文件与 5 张真实界面截图）、模块五 19 张、模块六 12 张。DSH-301 至 DSH-305、DSH-402 至 DSH-407 与 DSH-601 至 DSH-603 共新增 69 张真实界面/工具详情局部裁切截图；DSH-501 至 DSH-505 无 `examples/`。

## 发布与推进原则

- 当前 31 篇全部为 READY；`READY` 只表示文章级发布条件已达到，不改写各章“部分验证”的范围。
- `READY` 不是“所有能力都已人工实测”的证明，也不替代读者在目标环境中的复核。
- 每章在正文完成后必须补充对应版本、来源证据、真实配图和示例验证；未验证内容不能标为完成。
- 章节状态必须与各章 README 一致；状态变更、验证范围和遗留问题都应可追溯。
- 公开版本只发布教程内容、贡献与变更文档、许可证、检查脚本和必要的脱敏证据；内部项目管理记录、本机配置与原始生成回执不纳入。
- 除第三方内容外，本项目采用 MIT License，版权持有人为 `java2coffee`；详见 [README.md](README.md#开源许可证)。
- 后续远程变更、版本标签或公开发布仍须由维护者明确批准后执行。
