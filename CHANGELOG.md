# Changelog

本文件记录面向读者的版本变更，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，日期采用 ISO 8601。带版本号的公开发布确定后，将把 `Unreleased` 条目转为正式版本并记录版本号与日期。

## [Unreleased]

### Added

- 建立六模块、30 篇的完整章节目录与 [ROADMAP.md](ROADMAP.md)。
- 完成首篇教程 [DSH-101 · 认识 DeepSeek Harness](chapters/01-quick-start/01-what-is-dsh/README.md)：正文、2 张 Archify 技术图表与 1 张隔离环境 Web UI 截图；首篇通过独立质量验收，状态为 READY。
- 完成第二篇教程 [DSH-102 · 安装与首次启动：运行 DSH Web UI](chapters/01-quick-start/02-install-and-launch/README.md)：正文、1 张本地启动边界图与 2 张隔离环境首次界面截图；通过独立质量验收，状态为 READY。
- 完成第三篇教程 [DSH-103 · 配置模型与凭据](chapters/01-quick-start/03-configure-models/README.md)：正文、1 张凭据路径图、3 张隔离环境界面截图，以及只做模型发现的本地测试网关和配置片段示例；通过独立质量验收，状态为 READY。
- 完成第四篇教程 [DSH-104 · 工作区、会话与模式](chapters/01-quick-start/04-workspace-and-modes/README.md)：正文与 5 张隔离环境界面截图，覆盖工作区添加、主目录与第二文件夹、模式菜单、工具边界和只读探索；通过独立质量验收，状态为 READY。
- 完成第五篇教程 [DSH-105 · 第一个代码任务](chapters/01-quick-start/05-first-code-task/README.md)：正文、3 张隔离环境界面截图，以及最小 Node.js 示例、起始失败测试、实现、测试验收和权限审批演练记录；通过独立质量验收，状态为 READY。
- 完成模块二 [DSH-201 · 代码上下文与文件工具](chapters/02-core/01-files-and-code-context/README.md)：正文、3 张真实工具轨迹/测试/差异截图，以及可独立运行的 `slugify` 起始示例与回归测试；通过独立质量验收，状态为 READY。
- 完成 [DSH-202 · 命令执行与后台任务](chapters/02-core/02-shell-and-jobs/README.md)：正文、2 张真实 Job 启动/停止轨迹截图，以及可安全启动和终止的心跳脚本示例；通过独立质量验收，状态为 READY。
- 完成 [DSH-203 · 长任务管理](chapters/02-core/03-plan-goal-todo/README.md)：正文与 4 张真实计划评审、计划全文、Goal 条带和待办清单截图；通过独立质量验收，状态为 READY。
- 完成 [DSH-204 · 委派与协作](chapters/02-core/04-subagents-and-agent-teams/README.md)：正文与 3 张真实子代理、Team 开关和共享任务板截图；通过独立质量验收，状态为 READY。
- 完成 [DSH-205 · 联网、视觉与 Office](chapters/02-core/05-web-image-office/README.md)：正文与 3 张真实网页抓取、图像读取和 Office 渲染工具详情截图；通过独立质量验收，状态为 READY。
- 完成 [DSH-206 · Schedule 自动化](chapters/02-core/06-schedule-automation/README.md)：正文与 3 张真实自动化任务、规则操作和投递记录截图；通过独立质量验收，状态为 READY。
- 增加章节结构、图片、链接与敏感信息检查脚本，以及 18 项自动测试。
- 增加 GitHub Actions 文档检查工作流。
- 增加 30 章的 `imges/` 与规划中的 `examples/` 目录占位。
- 增加贡献指南、变更记录和第三方声明。
- 加入正式许可证：[LICENSE](LICENSE)（教程内容 CC BY 4.0）与 [LICENSE-MIT](LICENSE-MIT)（代码 MIT）。
- 将 DSH-101 至 DSH-105 的脱敏实测记录放入 [docs/evidence](docs/evidence/README.md)。

### Changed

- 重写项目首页，面向读者提供项目介绍、项目特色、适用读者、完整章节目录、当前进度、官方链接、贡献方式与许可证说明。
- 公开路线图只保留教程规划、里程碑与发布原则，移除仅与内部协作有关的记录。
- DSH-101 的实测记录链接改为指向公开的脱敏副本；技术内容、图片与 READY 状态未改变。
- 更新当前进度：DSH-101 至 DSH-105 与 DSH-201 至 DSH-206 共 11 篇为 READY，其余 19 篇仍为规划；DSH-102 至 DSH-105、DSH-201、DSH-202 的正文、图表、截图与示例使用公开交付路径。

### Security

- 首次发布清单不包含内部项目管理记录、本机配置、原始生成回执、API Key、Token、Cookie 或个人信息。
- 截图中未配置账号或真实模型凭据；DSH-103 使用明确非真实的占位值，DSH-104、DSH-105 使用本机回环上的脚本化受控测试模型（无推理）。启动 token 在公开记录中已脱敏。
- DSH-102 的两张真实界面截图在 token 换 cookie 后采集，公开启动记录中的 token 已替换为 `[REDACTED]`，未保留未脱敏日志。
- DSH-201 至 DSH-206 使用本机回环上的脚本化受控测试模型（无推理）、隔离目录与临时测试素材；未使用真实模型凭据。DSH-205 的网页素材、图片和 DOCX 均为本地生成的测试文件，DSH-206 的测试提醒只存在于隔离存储并已删除；公开记录不包含采集脚本、原始请求日志或本机 profile。

### Notes

- 当前技术基线为 DSH `0.4.0-rc.1`，对应官方标签 `dsh-v0.4.0-rc.1` 与 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`。
- DSH-101 至 DSH-105 与 DSH-201 至 DSH-206 共 11 篇已通过独立质量验收并标为 READY；其余 19 篇仅为章节规划，正文、配图和示例尚未完成。
- DSH-104、DSH-105 与 DSH-201 至 DSH-206 的模型侧使用脚本化受控测试模型，验证的是 DSH 的界面、工具、沙箱、审批、协作或调度流程，不代表真实模型的能力或输出质量。模块二六章均只做了各自章节声明的部分验证，具体边界见正文与公开证据。
- 教程内容采用 CC BY 4.0，脚本与示例代码采用 MIT License，代码版权持有人为 `java2coffee`；详见 [README.md](README.md#许可证)。第三方内容说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
