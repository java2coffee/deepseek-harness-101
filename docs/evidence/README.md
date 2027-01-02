# DSH 公开证据与说明

本目录保存教程的脱敏运行记录与配图说明，便于读者核对正文、截图与证据边界。

- [dsh-web-capture.txt](dsh-web-capture.txt)：DSH 0.4.0-rc.1 Web UI 首次启动与截图采集记录。
- [dsh-web-startup-redacted.txt](dsh-web-startup-redacted.txt)：隔离启动时的地址记录，进程 token 已替换为 `[REDACTED]`。
- [dsh102-startup-redacted.txt](dsh102-startup-redacted.txt)：DSH-102 的干净 `npx` 安装、启动、停止、默认监听与命令行错误观察。
- [dsh102-first-run.txt](dsh102-first-run.txt)：DSH-102 的首次进入界面、token 交换、默认工作区与输入区状态记录。
- [dsh103-desktop-usage.txt](dsh103-desktop-usage.txt)：DSH-103 的桌面版配图来源（6 张来源页面图片与 5 张维护者提供图片）、内容核对范围、隐私检查与许可状态说明；本次整理未重新执行桌面版两个实战任务。
- [dsh104-model-config.txt](dsh104-model-config.txt)：DSH-104 当前版本的资料集成记录：9 张图片的来源映射（8 张来源页面图片与 1 张维护者提供的概览图）、5 张表、配置示例与验证范围；正文不说明来源，来源页面图片的再分发许可待确认（`IMG-003`）。
- [dsh105-python-sdk.txt](dsh105-python-sdk.txt)：DSH-105 的资料集成记录：3 张图片映射（2 张来源页面图片与 1 张维护者提供的概览图）、2 张表、安装与导入的隔离核验、官方文档差异核对与许可状态；正文不说明来源，来源页面图片的再分发许可待确认（`IMG-004`）。
- [dsh104-model-settings.txt](dsh104-model-settings.txt)：DSH-104 Step 11 历史记录（当前正文已重写）：模型设置、只写凭据、本地模型发现与模型选择；使用非真实占位值和本地 `/v1/models` 测试网关。
- [dsh104-env-fallback.txt](dsh104-env-fallback.txt)：DSH-104 Step 11 历史记录（当前正文已重写）：`DEEPSEEK_API_KEY` 环境后备检测；未验证真实凭据。
- [dsh201-file-tools.txt](dsh201-file-tools.txt)：DSH-201 原“代码上下文与文件工具”版本的历史实测记录（当前正文已重写）：glob/grep、四次 read、apply_patch、8 个测试通过、exit=0 与最终差异记录；使用脚本化受控测试模型。
- [dsh201-plugins.txt](dsh201-plugins.txt)：DSH-201 当前插件主题的资料集成记录：8 张来源页面图片的 URL、尺寸、SHA-256 与正文图号映射；本次未重新执行插件安装或验证。
- [dsh202-shell-and-jobs.txt](dsh202-shell-and-jobs.txt)：DSH-202 原“命令执行与后台任务”版本的历史实测记录（当前正文已重写）：前台测试、后台 Job、job_output、job_kill 与最终 killed 状态；使用脚本化受控测试模型。
- [dsh202-automation-tasks.txt](dsh202-automation-tasks.txt)：DSH-202 当前自动化任务主题的资料集成记录：8 张来源页面图片的 URL、尺寸、SHA-256、正文图号映射与验证边界；本次未重新执行创建、修改或删除提醒。
- [dsh203-plan-goal-todo.txt](dsh203-plan-goal-todo.txt)：DSH-203 原“长任务管理”版本的历史实测记录（当前正文已重写）：计划评审与批准、待办清单、有限轮次 Goal 的创建与 Blocked 状态；使用脚本化受控测试模型。
- [dsh203-multimodal.txt](dsh203-multimodal.txt)：DSH-203 当前多模态主题的资料集成记录：2 张来源页面图示的 URL、转换后文件的尺寸、SHA-256、1 张维护者概览图的属性、正文图号映射、模型口径更新与验证边界；本次未重新执行视觉推理或 API 调用。
- [dsh204-subagents-and-teams.txt](dsh204-subagents-and-teams.txt)：DSH-204 原“委派与协作”版本的历史实测记录（当前正文已重写）：Subagent 委派/通知与 Agent Teams 共享任务板的创建、列表和 claim 记录。
- [dsh204-modes.txt](dsh204-modes.txt)：DSH-204 当前运行模式主题的资料集成记录：3 张来源页面图片的 URL、尺寸、SHA-256、2 张维护者图片（五种运行模式概览图与最新模式菜单截图）的属性、正文图号映射、已移除图片记录、五种模式口径更新与验证边界；本次未重新执行模式切换、聊天、PTC、极简或创造模式操作。
- [dsh205-web-image-office.txt](dsh205-web-image-office.txt)：DSH-205 原“联网、视觉与 Office”版本的历史实测记录（当前正文已重写）：本机回环 web_fetch、声明图片输入的 read_image、office 技能激活与 document_render 渲染。
- [dsh205-harness-working-principles.txt](dsh205-harness-working-principles.txt)：DSH-205 当前 Harness 工作原理主题的资料集成记录：来源页面 5 张 SVG 图示的 URL、原 SVG 与转换后 PNG 的尺寸、字节数、SHA-256、1 张维护者概览图的属性、正文图号映射、许可状态与验证边界；本次未重新执行 turn/step、callId、权限模式或 `/compact` 验证。
- [dsh301-profiles-and-plugins.txt](dsh301-profiles-and-plugins.txt)：DSH-301 的本地 Bundle 安装/移除、Profile/Bundle 层、Plugins 页面与 `--dump-config` 核对；未验证 HMR、远程安装与市场。
- [dsh302-first-plugin-tool.txt](dsh302-first-plugin-tool.txt)：DSH-302 的本地 greet 工具插件加载、模型工具目录变化、真实工具调用与移除记录；使用已安装 npm 包与 Node 类型擦除，不是官方源码 checkout。
- [dsh303-skills-and-agent-presets.txt](dsh303-skills-and-agent-presets.txt)：DSH-303 的项目 Skill 发现与 `.dsh` 优先级、`disable-model-invocation` 拒绝、自定义预设注册与设置页显示记录。
- [dsh304-mcp.txt](dsh304-mcp.txt)：DSH-304 的最小 stdio MCP 服务器、工具发现、`mcp__dshecho__remember/recall` 与会话 A 写入/会话 B 召回记录。
- [dsh305-computer-use.txt](dsh305-computer-use.txt)：DSH-305 的 CUA 权限页、`blockSystemInput` 配置与 `getCapabilities` 只读查询；没有执行桌面点击、截图或输入。
- [dsh401-personal-workbench.txt](dsh401-personal-workbench.txt)：DSH-401 的隔离 Profile 插件安装、Plugin Market、Better Sidebar 文件预览/编辑与 Git 面板、DSH Context 的 Context 与 Insights 页面记录；模型侧为脚本化受控测试模型。另记录 2027-01-02 维护者提供的 DSH Desktop 截图，展示图片理解、Agnes 出图与 ego lite 安装、网页任务。
- [dsh402-bugfix-and-regression.txt](dsh402-bugfix-and-regression.txt)：DSH-402 的 `/plan` 批准、基线 6 测试/1 失败、新增回归测试先失败、修复后 7 测试通过、`exit=0` 与最终差异。
- [dsh403-team-refactor.txt](dsh403-team-refactor.txt)：DSH-403 的 Team 开关与工具、两个任务及依赖/认领/完成、真实迁移、两次 16 测试通过，以及 `Edited 4 files` 与 `git diff` 的范围差异。
- [dsh404-office-weekly-report.txt](dsh404-office-weekly-report.txt)：DSH-404 的 `office` 技能激活、DOCX/XLSX 渲染、公式重算缓存、DOCX 转 PDF、复制与默认渲染器回退记录。
- [dsh405-scheduled-project-audit.txt](dsh405-scheduled-project-audit.txt)：DSH-405 的 Schedule 创建、工作日 09:00 规则、Run now 新会话巡检、工具结果、Records 与删除后隔离存储核对。
- [dsh406-plugin-package.txt](dsh406-plugin-package.txt)：DSH-406 的本地插件包安装、Plugins 页面、默认与覆盖配置调用、非法配置激活失败、移除与依赖布局披露。
- [dsh407-python-sdk-pipeline.txt](dsh407-python-sdk-pipeline.txt)：DSH-407 的 PyPI SDK 0.3.0rc2 安装、Messages 协议探测、受控端点运行、工具调用、宿主机验收、JSONL 会话查看与权限证据边界。
- [dsh501-cordis-profile-bundle.txt](dsh501-cordis-profile-bundle.txt)：DSH-501 的 `--dump-config` 层顺序、核心包、官方架构/发布文档读取与 Profile/Bundle 模板核对；无 examples。
- [dsh502-agent-loop-turn.txt](dsh502-agent-loop-turn.txt)：DSH-502 的一次隔离会话、Turn/Step 轨迹、解压后的 36 条事件与请求准备核对；无 examples。
- [dsh503-tool-pipeline.txt](dsh503-tool-pipeline.txt)：DSH-503 的只读拒绝、`approval/asked`/`approval/decided`、升权后成功与会话事件顺序；Allow once 由采集脚本点击。无 examples。
- [dsh504-session-persistence.txt](dsh504-session-persistence.txt)：DSH-504 的 `session.v4.jsonl.zstd`、66/67 个事件、字节数、`session/end-seed` 追加与恢复视图；查看日志使用隔离的实验性 inspector。无 examples。
- [dsh505-multi-agent-runtime.txt](dsh505-multi-agent-runtime.txt)：DSH-505 的 `subagent`/`subagent_fork` 并行、成员与通知、子会话事件统计、Team 工具与重启后的共享任务板；无 examples。
- [dsh601-project-context.txt](dsh601-project-context.txt)：DSH-601 的用户全局与项目根指令基线、读取子目录后的 Additional instructions、edit/删除后的 Updated/Removed 对账，以及项目 Skill 加载。
- [dsh602-models-and-cost.txt](dsh602-models-and-cost.txt)：DSH-602 的本地测试网关、标题/正文路由与推理等级、共享辅助模型设置、Session Log 上传开关和上下文估算。
- [dsh603-security-audit.txt](dsh603-security-audit.txt)：DSH-603 的 Read Only 沙箱拒绝、`Allow once` 审批、补丁后 12 项测试与审计 PASS，以及临时副本中合成凭据的负向验证。

采集使用全新的隔离 `DSH_HOME`、`DSH_AGENTS_HOME` 与工作目录，关闭遥测；未登录账号，未截取私有工作区或个人数据。DSH-101、DSH-102 未配置模型凭据；DSH-104 在 Step 11 使用明确非真实的占位值（当前正文已在 Step 63 重写，未重新采集）；DSH-301 至 DSH-305、DSH-401 至 DSH-407、DSH-501 至 DSH-505、DSH-601 至 DSH-603 使用本机回环上的脚本化受控测试模型（DSH-305 只做 CUA 只读能力查询），只按预设返回文本和工具调用，不执行真实推理，也不使用真实模型凭据。DSH-201 当前版本改为插件主题，DSH-202 当前版本改为自动化任务主题，DSH-203 当前版本改为多模态主题，DSH-204 当前版本改为运行模式主题，DSH-205 当前版本改为 Harness 工作原理主题；五章正文与配图来自用户指定的第三方教程页面（DSH-203 另含 1 张维护者概览图，DSH-204 另含 2 张维护者图片：五种运行模式概览图与当前版本模式菜单截图），本次只做资料集成；原文件工具、shell/jobs、长任务管理、委派协作与联网/图像/Office 记录保留为历史资料。DSH-404 的 DOCX/XLSX 由本地 Python 脚本在 DSH 会话外生成；DSH-407 使用 PyPI SDK 0.3.0rc2 与受控 Messages 端点，版本差异见该章。启动 token 只在脱敏前用于本次本地访问，未保留未脱敏的原始启动日志。DSH-102 的首次界面采集还通过临时 `--patch` 将默认工作区根目录覆盖到临时 Documents，以保护本机原有目录。DSH-205 原版本的网页、PNG 与 DOCX 都是本地生成的测试素材，相关记录已保留为历史资料。DSH-302 使用已安装 npm 包与 Node 类型擦除加载插件；DSH-405 的测试任务只在隔离存储创建并已删除；DSH-603 的负向凭据只使用运行时拼接的合成字符串。DSH-103 未纳入上述隔离采集：其当前 6 张图片来自用户指定的第三方教程页面，另有 4 张维护者提供的本地演示截图与 1 张能力概览图；交付截图已裁去侧栏与无关工作区名称，本次整理未重新执行两个实战任务。DSH-104 当前 8 张来源页面图片仍来自用户指定的第三方教程页面，另有 1 张维护者提供的概览图；本次只做资料集成，未使用真实凭据，也未重新执行模型配置或推理。DSH-105 的 2 张图片来自用户指定的 Python SDK 页面，另有 1 张维护者提供的概览图；本轮只在隔离虚拟环境完成 SDK 安装、导入、版本与 minimal.py --help 核验，未使用真实凭据，也未执行模型任务、会话复用、插件安装或日志上传。DSH-401 的 2027-01-02 增补截图由维护者提供，展示其 DSH Desktop 中的图片理解、Agnes 出图与 ego lite 安装、网页任务，不属于上述隔离采集。

DSH-101 的图片与图表文件位于[该章 `images/` 目录](../../chapters/01-quick-start/01-what-is-dsh/images/)；正文见[章节 README](../../chapters/01-quick-start/01-what-is-dsh/README.md)。

DSH-102 的图片与图表文件位于[该章 `images/` 目录](../../chapters/01-quick-start/02-install-and-launch/images/)；正文见[章节 README](../../chapters/01-quick-start/02-install-and-launch/README.md)。

DSH-103 的图片文件位于[该章 `images/` 目录](../../chapters/01-quick-start/03-dsh-desktop-usage/images/)；正文见[章节 README](../../chapters/01-quick-start/03-dsh-desktop-usage/README.md)。该章当前引用 11 张图片：6 张来自用户指定的桌面版使用教程页面，4 张为维护者提供的本地演示截图，1 张为维护者提供的能力概览图。示例数据为 10 项任务、8 项已完成、计划 400 分钟，网页初始完成度 80%；本次整理未在隔离环境重新执行两个实战任务，也没有使用真实模型凭据。交付截图已裁去侧栏、其他工作区名称与账户信息；来源、版权与再分发许可状态见 [THIRD_PARTY_NOTICES](../../THIRD_PARTY_NOTICES.md)。

DSH-104 的图片文件位于[该章 `images/` 目录](../../chapters/01-quick-start/04-configure-models/images/)；正文见[章节 README](../../chapters/01-quick-start/04-configure-models/README.md)。该章当前引用 9 张图片：8 张来自用户指定的模型配置资料，1 张为维护者提供的概览图；正文不说明来源，来源映射、版权与再分发许可见 [THIRD_PARTY_NOTICES](../../THIRD_PARTY_NOTICES.md) 与 [dsh104-model-config.txt](dsh104-model-config.txt)。本次整理未在隔离环境重新执行模型配置，也没有使用真实模型凭据；Step 11 的初版实测记录保留为历史资料。

DSH-105 的图片文件位于[该章 `images/` 目录](../../chapters/01-quick-start/05-dsh-python-sdk/images/)；正文见[章节 README](../../chapters/01-quick-start/05-dsh-python-sdk/README.md)。该章当前引用 3 张图片：2 张来自用户指定的 Python SDK 资料，1 张为维护者提供的概览图；正文不说明来源，来源映射、版权与再分发许可见 [THIRD_PARTY_NOTICES](../../THIRD_PARTY_NOTICES.md) 与 [dsh105-python-sdk.txt](dsh105-python-sdk.txt)。本次仅完成隔离虚拟环境中的 SDK 安装、导入、版本与 `minimal.py --help` 核验，未使用真实凭据，也未执行模型任务。

DSH-201 的图片文件位于[该章 `images/` 目录](../../chapters/02-core/01-plugins-and-verification/images/)；正文见[章节 README](../../chapters/02-core/01-plugins-and-verification/README.md)。当前版本为插件主题，引用 8 张用户指定来源页面的图片，正文不单列来源；本次只做资料集成，未重新执行插件安装、AI 开发插件或 CLI 验证。图片映射、尺寸与 SHA-256 见 [dsh201-plugins.txt](dsh201-plugins.txt)；原文件工具版本的实测记录 [dsh201-file-tools.txt](dsh201-file-tools.txt) 保留为历史资料。

DSH-202 的图片文件位于[该章 `images/` 目录](../../chapters/02-core/02-automation-tasks/images/)；正文见[章节 README](../../chapters/02-core/02-automation-tasks/README.md)。当前版本为自动化任务主题，引用 8 张用户指定来源页面的图片，正文不单列来源；本次只做资料集成，未重新执行创建、修改或删除提醒。图片映射、尺寸与 SHA-256 见 [dsh202-automation-tasks.txt](dsh202-automation-tasks.txt)；原 shell/jobs 版本的实测记录 [dsh202-shell-and-jobs.txt](dsh202-shell-and-jobs.txt) 保留为历史资料。

DSH-203 的图片文件位于[该章 `images/` 目录](../../chapters/02-core/03-multimodal/images/)；正文见[章节 README](../../chapters/02-core/03-multimodal/README.md)。当前版本为多模态主题，引用 2 张用户指定来源页面图示（由 SVG 转成的 PNG）与 1 张维护者概览图 `dsh-multimodel.png`，正文不单列来源；本次只做资料集成，未重新执行视觉推理或 API 调用。模型口径按用户要求更新为 DeepSeek-V4.1-Flash-1214，并说明上一代实验模型 DeepSeek-V4-Flash-Vision-Exp 已下线。图示与概览图映射、尺寸与 SHA-256 见 [dsh203-multimodal.txt](dsh203-multimodal.txt)；原长任务管理版本的实测记录 [dsh203-plan-goal-todo.txt](dsh203-plan-goal-todo.txt) 保留为历史资料。

DSH-204 的图片文件位于[该章 `images/` 目录](../../chapters/02-core/04-modes/images/)；正文见[章节 README](../../chapters/02-core/04-modes/README.md)。当前版本为运行模式主题，引用 3 张用户指定来源页面的界面截图与 2 张维护者提供的图片（五种运行模式概览图 `dsh-5-models.png` 与当前版本模式菜单截图），正文不单列来源；五种模式口径按维护者截图更新为最新版本，本次只做资料集成，未重新执行模式切换或创造模式插件操作。图片映射、尺寸与 SHA-256 见 [dsh204-modes.txt](dsh204-modes.txt)；原委派与协作版本的实测记录 [dsh204-subagents-and-teams.txt](dsh204-subagents-and-teams.txt) 保留为历史资料。

DSH-205 的图片文件位于[该章 `images/` 目录](../../chapters/02-core/05-harness-working-principles/images/)；正文见[章节 README](../../chapters/02-core/05-harness-working-principles/README.md)。当前版本为 Harness 工作原理主题，引用 5 张用户指定来源页面图示（由 SVG 转为 PNG）与 1 张维护者提供的概览图 `dsh-harness-mechanism.png`，正文不单列来源；本次只做资料集成，未重新执行 turn/step、callId、权限模式或 `/compact` 验证。图片映射、尺寸与 SHA-256 见 [dsh205-harness-working-principles.txt](dsh205-harness-working-principles.txt)；原“联网、视觉与 Office”版本的实测记录 [dsh205-web-image-office.txt](dsh205-web-image-office.txt) 保留为历史资料。

DSH-301 的图片文件位于[该章 `images/` 目录](../../chapters/03-extension/01-profiles-and-plugin-management/images/)；正文见[章节 README](../../chapters/03-extension/01-profiles-and-plugin-management/README.md)。该章验证本地 Bundle 的安装、加载与移除，未验证 HMR、远程安装或市场下载。

DSH-302 的图片文件位于[该章 `images/` 目录](../../chapters/03-extension/02-first-plugin-and-tool/images/)；正文见[章节 README](../../chapters/03-extension/02-first-plugin-and-tool/README.md)。该章使用已安装的 npm 包与 Node 类型擦除加载 TypeScript 插件；没有走官方源码 checkout 与 `pnpm dsh web` 路径。

DSH-303 的图片文件位于[该章 `images/` 目录](../../chapters/03-extension/03-skills-and-agent-presets/images/)；正文见[章节 README](../../chapters/03-extension/03-skills-and-agent-presets/README.md)。该章验证项目 Skill 的优先级与调用策略，自定义预设只注册并在设置页查看，没有选择该预设运行会话。

DSH-304 的图片文件位于[该章 `images/` 目录](../../chapters/03-extension/04-mcp-integration/images/)；正文见[章节 README](../../chapters/03-extension/04-mcp-integration/README.md)。该章验证最小 stdio MCP 服务器的工具发现、写入与跨会话召回；没有验证 Streamable HTTP、OAuth、资源工具或服务器重连。

DSH-305 的图片文件位于[该章 `images/` 目录](../../chapters/03-extension/05-computer-use/images/)；正文见[章节 README](../../chapters/03-extension/05-computer-use/README.md)。该章只做 CUA 权限与能力查询，没有点击应用、截取桌面或输入内容；未验证真实桌面任务、应用审批与其他操作系统。

DSH-401 的图片文件位于[该章 `images/` 目录](../../chapters/04-projects/01-personal-workbench/images/)；正文见[章节 README](../../chapters/04-projects/01-personal-workbench/README.md)。该章当前引用 14 张图片：1 张维护者提供的三层能力概览图、1 张维护者提供的 DSH Desktop 插件市场标注截图、6 张维护者提供的 DSH Desktop 实操截图（图片理解、Agnes 出图、ego lite 安装与网页任务）、5 张本项目在隔离 Profile 采集的界面截图与 1 张 Archify 架构图。隔离 Profile 安装 dshmarket 1.89.4、dsh-better-sidebar 0.37.0、dsh-context 0.103.0，模型侧为脚本化受控测试模型；步骤 4–6 的桌面实操以维护者提供的截图记录，未在隔离环境复现，本地应用自动化仍未验证。

DSH-402 的图片文件位于[该章 `images/` 目录](../../chapters/04-projects/02-bugfix-and-regression/images/)；正文见[章节 README](../../chapters/04-projects/02-bugfix-and-regression/README.md)。该章展示了计划批准、基线失败、回归测试先失败、修复通过和最终差异的完整证据链，模型侧为脚本化受控测试模型。

DSH-403 的图片文件位于[该章 `images/` 目录](../../chapters/04-projects/03-team-refactor/images/)；正文见[章节 README](../../chapters/04-projects/03-team-refactor/README.md)。该章由根会话顺序完成两个 Team 任务并执行真实迁移与测试，没有启动额外成员，未验证并行写入与 CAS 冲突。

DSH-404 的图片文件位于[该章 `images/` 目录](../../chapters/04-projects/04-office-weekly-report/images/)；正文见[章节 README](../../chapters/04-projects/04-office-weekly-report/README.md)。该章的 DOCX/XLSX 由 Python 脚本在 DSH 会话外生成，DSH 负责技能加载、渲染、重算、转换与复制；未验证原生 Word/Excel 兼容性与复杂公式/图表。

DSH-405 的图片文件位于[该章 `images/` 目录](../../chapters/04-projects/05-scheduled-project-audit/images/)；正文见[章节 README](../../chapters/04-projects/05-scheduled-project-audit/README.md)。该章任务由 Run now 验证投递，未验证真实时钟到期、暂停/恢复、宿主重启补投；投递记录不等于巡检工作完成。

DSH-406 的图片文件位于[该章 `images/` 目录](../../chapters/04-projects/06-plugin-package/images/)；正文见[章节 README](../../chapters/04-projects/06-plugin-package/README.md)。该章验证本地插件包的安装、工具调用、配置覆盖、非法配置激活失败与移除；peerDependencies 布局与官方依赖分类的差异已在正文披露。

DSH-407 的图片文件位于[该章 `images/` 目录](../../chapters/04-projects/07-python-sdk-pipeline/images/)；正文见[章节 README](../../chapters/04-projects/07-python-sdk-pipeline/README.md)。该章实际安装 PyPI SDK 0.3.0rc2，原始会话没有权限事件；在 0.4.0-rc.1 Web 中查看时补入的权限事件属于查看器设置，不是 SDK 运行时证据。

DSH-501 的图片文件位于[该章 `images/` 目录](../../chapters/05-architecture/01-cordis-profile-bundle/images/)；正文见[章节 README](../../chapters/05-architecture/01-cordis-profile-bundle/README.md)。该章基于固定 commit 官方资料与局部读取验证解释 Profile/Bundle 分层；未验证 HMR、动态注册与桌面 profile。

DSH-502 的图片文件位于[该章 `images/` 目录](../../chapters/05-architecture/02-agent-loop-turn/images/)；正文见[章节 README](../../chapters/05-architecture/02-agent-loop-turn/README.md)。该章记录 1 turn/4 steps 与 36 条会话事件；未验证重试、取消、失败恢复、恢复会话与 Fork。

DSH-503 的图片文件位于[该章 `images/` 目录](../../chapters/05-architecture/03-tool-pipeline/images/)；正文见[章节 README](../../chapters/05-architecture/03-tool-pipeline/README.md)。该章记录只读拒绝与一次升权审批的完整事件顺序；`Allow once` 由采集脚本点击，不是真人审批，未验证拒绝、取消与并发审批。

DSH-504 的图片文件位于[该章 `images/` 目录](../../chapters/05-architecture/04-session-persistence/images/)；正文见[章节 README](../../chapters/05-architecture/04-session-persistence/README.md)。该章验证 `session.v4.jsonl.zstd` 写入、重启恢复与 `session/end-seed` 追加；使用隔离 profile 的实验性 Session inspector 查看日志，未验证 Fork 与损坏尾部恢复。

DSH-505 的图片文件位于[该章 `images/` 目录](../../chapters/05-architecture/05-multi-agent-runtime/images/)；正文见[章节 README](../../chapters/05-architecture/05-multi-agent-runtime/README.md)。该章真实运行了并行子代理、消息/等待、Team 工具与重启后的任务板；未验证嵌套孙代理、容量耗尽、任务依赖阻塞与 `interrupt_agent`。

DSH-601 的图片文件位于[该章 `images/` 目录](../../chapters/06-best-practices/01-project-context/images/)；正文见[章节 README](../../chapters/06-best-practices/01-project-context/README.md)。该章验证用户全局与项目根指令、子目录增量指令、Updated/Removed 对账与项目 Skill 加载；未验证更深嵌套、指令去重与预算边界。

DSH-602 的图片文件位于[该章 `images/` 目录](../../chapters/06-best-practices/02-models-and-cost/images/)；正文见[章节 README](../../chapters/06-best-practices/02-models-and-cost/README.md)。该章验证主/辅助模型路由、标题请求推理等级、上传开关和上下文估算；最终示例的流式响应未携带 usage，界面显示 0 不代表真实计费。

DSH-603 的图片文件位于[该章 `images/` 目录](../../chapters/06-best-practices/03-security-and-reproducibility/images/)；正文见[章节 README](../../chapters/06-best-practices/03-security-and-reproducibility/README.md)。该章在 Read Only 下得到真实沙箱拒绝，并由采集脚本点击一次 `Allow once` 完成补丁与审计；负向凭据验证只使用临时副本中的合成字符串，没有使用真实密钥或进行真实攻击。
