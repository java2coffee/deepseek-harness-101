# Changelog

本文件记录面向读者的版本变更，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，日期采用 ISO 8601。带版本号的公开发布确定后，将把 `Unreleased` 条目转为正式版本并记录版本号与日期。

## [Unreleased]

### Removed

- 删除 DSH-206（Schedule 自动化：把提醒和重复任务交给 DSH）章节及其 3 张配图、公开证据与站点页面，移除相关章节导航、前置条件、学习路线、索引、检查器与学习路线图中的引用。当时项目为六个模块 30 篇，实际章节配图 147 张（模块二 27 张），`examples/` 目录 15 个，配图下限计划 61 项。

### Added

- 新增 [DSH-401 · 项目一：打造你的专属 DeepSeek Harness 工作台](chapters/04-projects/01-personal-workbench/README.md)：正文覆盖 dshmarket 插件市场、Better Sidebar 文件/Git 面板、DSH Context 上下文与用量观察，以及图片理解、Agnes、ego lite 与本地应用自动化的验证边界；交付 1 张维护者提供的概览图、1 张 Archify 架构图与 5 张真实界面截图。原 DSH-401 至 DSH-406 顺延为 DSH-402 至 DSH-407；当前项目为六个模块 31 篇、132 张章节图片文件，学习路线图与站点已重建。
- 建立六模块、29 篇的完整章节目录与 [ROADMAP.md](ROADMAP.md)。
- 完成首篇教程 [DSH-101 · 认识 DeepSeek Harness](chapters/01-quick-start/01-what-is-dsh/README.md)：正文、2 张 Archify 技术图表与 1 张隔离环境 Web UI 截图；首篇通过独立质量验收，状态为 READY。
- 完成第二篇教程 [DSH-102 · 安装与首次启动：桌面版、npm 与 Python SDK](chapters/01-quick-start/02-install-and-launch/README.md)：正文、1 张本地启动边界图与 2 张隔离环境首次界面截图；通过独立质量验收，状态为 READY。
- 新增第三篇教程 [DSH-103 · DeepSeek Harness 桌面版使用](chapters/01-quick-start/03-dsh-desktop-usage/README.md)：正文与 11 张桌面版配图，覆盖下载安装、界面、模型与工作区配置、访问模式、CSV 统计、网页生成与插件入口；通过独立质量验收，状态为 READY。
- 完成第四篇教程 [DSH-104 · 模型配置：DeepSeek、目录提供方与自定义提供方](chapters/01-quick-start/04-configure-models/README.md)：正文、5 张表、1 个 YAML 配置示例与 8 张来源页面配图，覆盖提供方类型、密钥只写存储、模型列表更新、自定义提供方、推理等级、图片输入与排错；通过独立质量验收，状态为 READY。
- 完成第五篇教程 [DSH-105 · DSH Python SDK](chapters/01-quick-start/05-dsh-python-sdk/README.md)：正文、3 张表、多段 Python/YAML 示例与 3 张配图（维护者概览图、仓库示例截图、调用流程图），覆盖 SDK 安装、最小示例、`DeepSeekHarness` 调用、session id 复用、`str_replace_editor` patch、会话日志上传开关与 `danger-full-access` 边界；按当前官方文档修正页面中已移除的 `working_directory` 工具表述，通过独立质量验收，状态为 READY。
- 原 DSH-201 · 代码上下文与文件工具（历史版本，已于 2027-01-02 按用户要求重写为插件主题）：正文、3 张真实工具轨迹/测试/差异截图，以及可独立运行的 `slugify` 起始示例与回归测试；通过独立质量验收，状态为 READY。当前章节见本文件 Changed 条目，旧实测记录保留在 [dsh201-file-tools.txt](docs/evidence/dsh201-file-tools.txt)。
- 原 DSH-202 · 命令执行与后台任务（历史版本，已于 2027-01-02 按用户要求重写为自动化任务主题）：正文、2 张真实 Job 启动/停止轨迹截图，以及可安全启动和终止的心跳脚本示例；通过独立质量验收，状态为 READY。当前章节见本文件 Changed 条目，旧实测记录保留在 [dsh202-shell-and-jobs.txt](docs/evidence/dsh202-shell-and-jobs.txt)。
- 原 DSH-203 · 长任务管理（历史版本，已于 2027-01-02 按用户要求重写为多模态主题）：正文与 4 张真实计划评审、计划全文、Goal 条带和待办清单截图；通过独立质量验收，状态为 READY。当前章节见本文件 Changed 条目，旧实测记录保留在 [dsh203-plan-goal-todo.txt](docs/evidence/dsh203-plan-goal-todo.txt)。
- 原 DSH-204 · 委派与协作（历史版本，已于 2027-01-02 按用户要求重写为运行模式主题）：正文与 3 张真实子代理、Team 开关和共享任务板截图；通过独立质量验收，状态为 READY。当前章节见本文件 Changed 条目，旧实测记录保留在 [dsh204-subagents-and-teams.txt](docs/evidence/dsh204-subagents-and-teams.txt)。
- 原 DSH-205 · 联网、视觉与 Office（历史版本，已于 2027-01-02 按用户要求重写为 Harness 工作原理主题）：正文与 3 张真实网页抓取、图像读取和 Office 渲染工具详情截图；通过独立质量验收，状态为 READY。当前章节见本文件 Changed 条目，旧实测记录保留在 [dsh205-web-image-office.txt](docs/evidence/dsh205-web-image-office.txt)。
- 完成 DSH-206 · Schedule 自动化（历史版本，已于 2027-01-02 按用户要求删除）：正文与 3 张真实自动化任务、规则操作和投递记录截图；通过独立质量验收，状态为 READY。
- 完成模块三 [DSH-301 · Profile、Bundle 与插件管理](chapters/03-extension/01-profiles-and-plugin-management/README.md)、[DSH-302 · 插件开发入门](chapters/03-extension/02-first-plugin-and-tool/README.md)、[DSH-303 · Skills 与 Agent 预设](chapters/03-extension/03-skills-and-agent-presets/README.md)、[DSH-304 · MCP 扩展](chapters/03-extension/04-mcp-integration/README.md) 与 [DSH-305 · 自动电脑操作](chapters/03-extension/05-computer-use/README.md)：正文与 13 张真实界面/工具详情截图，交付本地 Bundle、greet 插件、项目 Skill/预设、最小 stdio MCP 服务器与只读 CUA 能力查询 5 个示例；通过独立质量验收，状态为 READY。
- 完成模块四 [DSH-402 · 可复现缺陷修复](chapters/04-projects/02-bugfix-and-regression/README.md)、[DSH-403 · Agent Teams 跨模块重构](chapters/04-projects/03-team-refactor/README.md)、[DSH-404 · Office 项目周报](chapters/04-projects/04-office-weekly-report/README.md)、[DSH-405 · Schedule 项目巡检](chapters/04-projects/05-scheduled-project-audit/README.md)、[DSH-406 · 可安装插件包](chapters/04-projects/06-plugin-package/README.md) 与 [DSH-407 · Python SDK 流水线](chapters/04-projects/07-python-sdk-pipeline/README.md)：正文与 25 张真实界面/工具详情截图，交付 ledger-demo、ledger-refactor-demo、周报生成、项目巡检、dsh-greeting-bundle 与 Python 流水线 6 个示例；通过独立质量验收，状态为 READY。
- 完成模块五 [DSH-501 · 整体架构](chapters/05-architecture/01-cordis-profile-bundle/README.md)、[DSH-502 · Agent Loop](chapters/05-architecture/02-agent-loop-turn/README.md)、[DSH-503 · 工具系统](chapters/05-architecture/03-tool-pipeline/README.md)、[DSH-504 · 会话日志与持久化](chapters/05-architecture/04-session-persistence/README.md) 与 [DSH-505 · 多智能体运行时](chapters/05-architecture/05-multi-agent-runtime/README.md)：正文与 19 张真实配置、轨迹、请求、任务板截图，以固定 commit 官方资料与局部实测解释架构；通过独立质量验收，状态为 READY。
- 完成模块六 [DSH-601 · 项目上下文设计](chapters/06-best-practices/01-project-context/README.md)、[DSH-602 · 模型与成本策略](chapters/06-best-practices/02-models-and-cost/README.md) 与 [DSH-603 · 安全与可复现交付](chapters/06-best-practices/03-security-and-reproducibility/README.md)：正文与 12 张真实指令、Skill、辅助模型、权限审批与审计截图，交付项目上下文夹具、本地测试网关与安全审计 3 个示例；通过独立质量验收，状态为 READY。
- 将 DSH-301 至 DSH-305、DSH-402 至 DSH-407、DSH-501 至 DSH-505 与 DSH-601 至 DSH-603 的 19 份脱敏实测记录放入 [docs/evidence](docs/evidence/README.md)。
- 增加章节结构、图片、链接与敏感信息检查脚本，以及 18 项自动测试。
- 增加 GitHub Actions 文档检查工作流。
- 建立各章的 `images/` 与规划所需章节的 `examples/` 目录结构。
- 增加贡献指南、变更记录和第三方声明。
- 加入项目许可证：[LICENSE](LICENSE)（MIT License）。
- 将各章的公开证据与说明放入 [docs/evidence](docs/evidence/README.md)。

### Removed

- 删除 DSH-105（工作区、会话与模式）和 DSH-106（第一个代码任务）两个章节及其配图、示例、公开证据与站点页面；移除相关章节导航、前置条件、学习路线、索引与检查器中的引用。当时项目为六个模块 29 篇，实际章节配图 120 张（模块一 33 张），`examples/` 目录 17 个，配图下限计划 59 项。

### Changed

- DSH-205 按用户指定 dshbook 第 14 章《Harness 的工作原理》重写：标题改为“Harness 的工作原理：Agent Loop、会话、工具调用与上下文管理”，目录改为 `chapters/02-core/05-harness-working-principles/`；正文覆盖从聊天助手到 Harness、消息与会话日志、surface 与 `deriveMessages()`、工具调用与结果返回、请求上下文、token 估算、缓存命中率、spill/裁剪/摘要与 `/compact`；引用来源页面全部 5 张图示（原 SVG 以 `rsvg-convert -z 2` 转为 PNG），另引用维护者提供的概览图 `dsh-harness-mechanism.png`（图 0），移除原 3 张联网、图像与 Office 工具详情截图，旧实测记录保留为历史资料。同步相邻导航、DSH-404 前置条件与 ROADMAP 前置列、DSH-401 图片输入交叉引用、README、ROADMAP、THIRD_PARTY_NOTICES、SOURCES、BLOCKERS（`IMG-009`）、公开证据索引、学习路线图、SEO 草稿与站点；当前项目为 30 篇、152 张章节图片文件（模块二 32 张）、15 个 `examples/`。
- DSH-204 按用户指定运行模式页面重写：标题改为“运行模式：标准、聊天、PTC、极简与创造模式”，目录改为 `chapters/02-core/04-modes/`；正文覆盖模式与插件组合、五种运行模式（标准、聊天、PTC、极简、创造）、模式选择决策表、创造模式首次体验、提示词技巧、演示案例、固化为自定义预设与安全事项，并按维护者提供的最新界面截图将运行模式更新为 5 种（新增聊天模式）；引用来源页面 3 张图片与维护者提供的 2 张图片（五种运行模式概览图 `dsh-5-models.png` 与当前版本模式菜单截图），移除原 3 张 Subagent/Agent Teams 截图，移除较早四项菜单等 3 张未再引用的页面截图。同步相邻导航、DSH-403/DSH-505 前置条件、索引、站点、公开证据、第三方声明与学习路线图；当前项目为 30 篇、149 张章节图片文件、15 个 `examples/`。
- DSH-203 按用户指定多模态页面重写：标题改为“多模态：视觉理解模型、图片输入与多模态 API”，目录改为 `chapters/02-core/03-multimodal/`；正文覆盖多模态概念、视觉模型选择、图片与 PPT 输入、多模态 API 的三种格式与三种图片传入方式、Files API、计费与限制，并按用户口径将最新模型更新为 DeepSeek-V4.1-Flash-1214（上一代实验模型 DeepSeek-V4-Flash-Vision-Exp 已下线）；引用来源页面 2 张技术图示（SVG 转 PNG）与 1 张维护者概览图 `dsh-multimodel.png`，移除原 4 张计划/Goal/待办截图与来源页面 2 张界面截图。同步相邻导航、DSH-402 前置条件、索引、站点、公开证据、第三方声明与学习路线图；当前项目为 30 篇、147 张章节图片文件、15 个 `examples/`。
- DSH-401 补充 6 张维护者提供的 DSH Desktop 实操截图（图片理解、Agnes 出图、ego lite 安装与网页任务），补回正文已引用但未嵌入的 3 张隔离界面截图，统一为图 0–图 13 的图号与图注；同步正文验证结论、公开证据、第三方声明与索引。当前项目为 31 篇、150 张章节图片文件、15 个 `examples/`。
- DSH-202 按用户指定自动化任务页面重写：标题改为“自动化任务：创建提醒、管理规则与核对投递”，目录改为 `chapters/02-core/02-automation-tasks/`；正文覆盖入口与模式边界、六类调度规则、任务页查看/修改/删除、投递语义、历史保留与不支持的边界；引用来源页面 8 张图片，移除原 2 张 Job 截图与 `examples/` 示例。同步相邻导航、DSH-402 前置条件、索引、站点、公开证据与学习路线图；当前项目为 31 篇、144 张章节图片文件、15 个 `examples/`。
- DSH-201 按用户指定插件页面重写：标题改为“插件：查找、安装、开发与验证”，目录改为 `chapters/02-core/01-plugins-and-verification/`；正文覆盖内置插件与额外安装、插件页查找与来源核对、让 DSH 开发并安装插件、`dsh plugin --profile` 命令与安装后四层验证；引用来源页面 8 张图片，移除原 3 张文件工具截图与 `examples/` 示例。同步相邻导航、前置条件、索引、站点与公开证据；学习路线图 DSH-201 节点改为“插件查找与安装”，由 Archify 重新导出 SVG/PNG；当前项目为 31 篇、140 张章节图片文件、16 个 `examples/`。
- 章节配图目录由 `imges/` 统一更名为 `images/`，同步更新全部正文图片链接、Archify 源 JSON 中的输出路径、公开证据、教程站点、检查脚本、自动测试与贡献说明。
- DSH-104 增加维护者提供的模型配置概览图（图 0），当前引用 9 张图片（8 张来源页面图片与 1 张维护者概览图）；同步图注、公开证据、第三方声明与 `SRC-038`，页面图片仍归 `IMG-003`。
- DSH-104 按用户指定资料重写：正文直接采用指定模型配置资料的内容、表格与图形（8 张配图、5 张表、1 个 YAML 配置示例），正文不说明来源；移除旧正文、Archify 凭据图、3 张隔离环境截图及其源文件；保留 `examples/` 目录但不再由正文引用；标题改为“模型配置：DeepSeek、目录提供方与自定义提供方”，当时章节配图总数为 128 张（模块一 41 张）。
- DSH-103 将“技术图表”小节前移，能力概览图改编号为图 0，并同步正文的能力表指引。
- DSH-103 将示例数据同步为 10 项任务（8 项已完成、计划 400 分钟，网页初始完成进度按任务数为 80%），更新 4 张桌面版截图并新增 1 张能力概览图，移除未被正文引用的图片；正文统计、图注与站点同步。
- DSH-103 将“桌面版是什么”“界面分区”和“首次配置模型”三处内容整合为表格，分别对应桌面版能力、界面区域与模型配置项目，保留原有操作步骤与配图并同步站点。
- 在模块一插入 DSH-103 桌面版使用章节，原 DSH-103、DSH-104、DSH-105 顺延为 DSH-104、DSH-105、DSH-106；同步 ROADMAP、README、章节导航、示例、公开证据、站点与检查器的 31 篇基线。章节配图总数增至 124 张（模块一 37 张）。
- DSH-102 调整为“桌面版、npm 与 Python SDK”三种安装入口，移除固定 DSH 版本号，新增桌面版下载与首次打开、Python SDK 安装与最小调用说明；加入三张安装配图并重新生成 Archify 启动边界图。章节配图总数由 109 张增至 112 张（模块一 25 张）。
- DSH-102 保留维护者新增的三种入口信息图，补充“首次配置与第一个任务”“桌面版与 Web UI 有什么区别？”与“常用命令速查”，并增加 Profile 模板/CLI 官方参考资料；补充浏览器打开 `127.0.0.1:3080` 白屏时改用 `localhost` 或无痕窗口的排查建议；章节配图总数更新为 113 张（模块一 26 张）。
- DSH-101 精简为定位与能力说明：版本号泛化为 `<version>`，移除“操作步骤”“实际案例”与“环境及版本说明”小节，并同步更新功能概览图、图注和参考资料。
- DSH-101 的两张 Archify 图改用 `editorial` 浅色样式（暖纸色、衬线标题、紫色与橙色强调）并重新生成，同步更新 SVG、HTML、JSON 源与站点副本。
- DSH-101 的两张 Archify 图进一步调整为白色卡片、蓝紫色文字与更浅的纸色背景，保留 `editorial` 的橙色主强调与紫色虚线；同步更新图表源、页面与站点副本。
- DSH-101 整合菜鸟教程《DeepSeek Harness 简介》的 DSH 定位、Cordis 架构、运行模式、入口与会话模式说明，并加入概念插图、架构示意图和模式菜单截图三张章节配图；新增“AI 工程范式的三次跃迁”和“Harness 与相关工具的关系”两节，分别标注为来源页面的归纳与第三方对比观点。页面中的过时 Node.js 版本和部分模式文案未直接采用，外部行业数据未纳入。
- DSH-101 的“AI 工程范式的三次跃迁”新增 `java2coffee-3-engineering-route.png` 配图，后续图号顺延；功能概览与整体流程图改用维护者提供的 `java2coffee-*` PNG，并同步站点。图片检查器同时支持 `java2coffee-` 前缀的 Archify 最终图，但仍要求与源 JSON、HTML 配对。
- 项目首页顶部加入教程封面图 `assets/DSH-cover.png`。
- 项目许可证统一为 MIT License，移除旧的内容许可证与分许可说明；README、贡献指南、第三方声明、路线图与站点页脚已同步。
- 重写项目首页，面向读者提供项目介绍、项目特色、适用读者、完整章节目录、当前进度、官方链接、贡献方式与许可证说明。
- 公开路线图只保留教程规划、里程碑与发布原则，移除仅与内部协作有关的记录。
- DSH-101 的实测记录链接改为指向公开的脱敏副本；技术内容、图片与 READY 状态未改变。
- 当时更新当前进度：六个模块 29 篇全部为 READY，没有规划中或待复核章节；所有章节的正文、配图、示例（如有）与证据均使用公开交付路径。根 [README.md](README.md) 与 [ROADMAP.md](ROADMAP.md) 已同步 29/29 状态、120 张实际章节配图与 17 个 examples 目录。

### Security

- 首次发布清单不包含内部项目管理记录、本机配置、原始生成回执、API Key、Token、Cookie 或个人信息。DSH-104 当前包含 8 张用户指定资料页面图片与相应文字、表格，来源与再分发许可状态见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)（`IMG-003`）。
- 本项目自行采集的截图中未配置账号或真实模型凭据；DSH-104 在 Step 11 使用明确非真实的占位值（当前正文已重写）；DSH-301 至 DSH-305、DSH-402 至 DSH-407、DSH-501 至 DSH-505、DSH-601 至 DSH-603 使用本机回环上的脚本化受控测试模型（无推理）。DSH-103 当前保留 6 张指定教程页面图片（图中可见演示账号名称、模型名称与界面内容，不含密钥），另有 5 张维护者提供的桌面版截图与能力概览图；交付截图中的侧栏、其他工作区名称与账户信息已裁去。DSH-201 当前版本改为插件主题，DSH-202 当前版本改为自动化任务主题，DSH-203 当前版本改为多模态主题，DSH-204 当前版本改为运行模式主题，DSH-205 当前版本改为 Harness 工作原理主题；五章正文与配图来自用户指定的第三方教程页面（DSH-203 另含 1 张维护者概览图，DSH-204 另含 2 张维护者图片（概览图与当前版本模式菜单截图）；图中含演示账号、演示路径、模型名称或工作区名，不含真实 API 密钥），本次未重新执行页面操作。来源与许可状态见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。启动 token 在公开记录中已脱敏。
- DSH-102 的两张真实界面截图在 token 换 cookie 后采集，公开启动记录中的 token 已替换为 `[REDACTED]`，未保留未脱敏日志。
- DSH-301 至 DSH-305、DSH-402 至 DSH-407、DSH-501 至 DSH-505、DSH-601 至 DSH-603 使用本机回环上的脚本化受控测试模型（无推理）、隔离目录与临时测试素材；未使用真实模型凭据。DSH-305 只做 CUA 只读能力查询，没有执行桌面输入；DSH-404 的 DOCX/XLSX 是本地生成的测试文档；DSH-603 的凭据扫描失败路径只使用合成字符串，没有放入真实密钥。DSH-205 原版本的网页素材、图片和 DOCX 均为本地生成的测试文件，相关记录已保留为历史资料；DSH-206 的测试提醒只存在于隔离存储并已删除；公开记录不包含采集脚本、原始请求日志或本机 profile。

### Notes

- 当前技术基线为 DSH `0.4.0-rc.1`，对应官方标签 `dsh-v0.4.0-rc.1` 与 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`。
- 六个模块共 30 篇均已通过独立质量验收并标为 READY；没有仅停留在规划的章节。
- DSH-202 至 DSH-206 与新增 19 章的模型侧大多使用脚本化受控测试模型，验证的是 DSH 的界面、工具、沙箱、审批、协作、调度、持久化或渲染流程，不代表真实模型的能力或输出质量；DSH-201 当前版本来自用户指定插件页面，DSH-202 当前版本来自用户指定自动化任务页面，DSH-203 当前版本来自用户指定多模态页面，DSH-204 当前版本来自用户指定运行模式页面，DSH-205 当前版本来自用户指定 dshbook 第 14 章，五章均未重新执行对应验收流程；DSH-203 的模型口径按用户要求更新为 DeepSeek-V4.1-Flash-1214；DSH-204 按维护者提供的最新界面截图将运行模式更新为 5 种。各章只做了自己声明的部分验证，具体边界见正文与公开证据。
- DSH-407 实际安装 PyPI `deepseek-harness-sdk 0.3.0rc2` 与 runtime `0.3.0rc2`，请求协议、会话格式和权限证据均按该版本的实测记录，与 `0.4.0-rc.1` 文档基线的差异在章内单独说明，未把 0.4.0-rc.1 的描述当作已在该 SDK 上验证。
- 本项目采用 MIT License，版权持有人为 `java2coffee`；详见 [README.md](README.md#开源许可证)。第三方内容说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
