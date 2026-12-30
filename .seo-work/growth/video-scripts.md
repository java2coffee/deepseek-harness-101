# DeepSeek Harness 101 短视频脚本

> 状态：文案已准备，视频未制作、未发布  
> 适用平台：B站、YouTube（可剪成竖版或横版）  
> 项目：DeepSeek Harness 101（非官方社区教程）  
> 统一描述链接：https://github.com/java2coffee/deepseek-harness-101

## 脚本一：60 秒，31 篇中文教程怎么学

**标题建议**：DeepSeek Harness 零基础怎么学？31 篇中文教程路线

**时长**：约 60–75 秒  
**画面基调**：GitHub 项目页、学习路线图、章节列表、真实截图局部；白底、蓝色强调，避免夸张营销包装。

### 镜头 1：开场（0:00–0:08）

- 画面：项目 README 的标题与学习路线图。
- 口播：如果你刚搜到 DeepSeek Harness，但不知道从哪开始，可以先看一套按顺序整理的中文教程。
- 屏幕字：DeepSeek Harness 零基础怎么学？
- 备注：不在画面中展示任何真实 API Key、token、本机路径或私有项目信息。

### 镜头 2：项目是什么（0:08–0:18）

- 画面：README 项目介绍；出现“非官方社区教程”字样。
- 口播：这是 DeepSeek Harness 101，一套非官方社区教程，包含六个模块、三十篇中文图文文章。
- 屏幕字：6 个模块 · 31 篇中文图文教程
- 屏幕字：非官方社区教程

### 镜头 3：主线路（0:18–0:36）

- 画面：学习路线图或模块目录，依次高亮模块一至模块四。
- 口播：主线从快速入门开始：安装启动、配置模型、工作区，再到第一个代码任务。然后是文件工具、Bash、计划模式、Subagent 和 Schedule。接着学习 Profile、插件、Skills 和 MCP，最后用六个项目把能力串起来。
- 屏幕字：快速入门 → 核心功能 → 扩展定制 → 项目实战

### 镜头 4：进阶方向（0:36–0:48）

- 画面：模块五、模块六的章节列表。
- 口播：想看源码，可以读模块五：Cordis 插件树、Agent Loop、工具流水线、会话日志和多智能体运行时。想建立团队规范，可以读模块六：项目上下文、模型成本和可安全复现的交付。
- 屏幕字：模块五：源码架构 / 模块六：最佳实践

### 镜头 5：为什么值得收藏（0:48–0:58）

- 画面：真实界面截图、项目中的架构图、示例目录。
- 口播：每篇文章都写明验证环境和验证范围；关键章节有示例、截图和可复现记录。它不代替官方文档，也不承诺验证所有版本。
- 屏幕字：真实截图 · 示例 · 可追溯依据
- 屏幕字：版本与验证边界见各章

### 镜头 6：行动引导（0:58–1:08）

- 画面：GitHub 仓库首页与 README 目录。
- 口播：项目地址在简介和置顶评论里。先读项目首页，再按模块一开始。也欢迎把命令失效和事实错误反馈到 Issues。
- 屏幕字：GitHub：java2coffee/deepseek-harness-101
- 口播补充：本站点是 GitHub 仓库；教程站点已上线，可在简介和置顶评论中提供站点链接。

### 发布信息建议

- B站简介：项目地址 + 31 篇目录 + 非官方声明；不要只放链接，补充 2–3 句内容说明。
- YouTube 描述：项目地址 + 章节概览 + “unofficial community tutorial” + 版本边界提示。
- 标签建议：DeepSeek Harness、DSH、AI Agent、中文教程、开源教程。
- 封面：项目 README 与学习路线图；不使用虚构用户评价、收益数据或“保证学会”字样。

## 脚本二：75 秒，用一张图看懂 Everything is a Plugin

**标题建议**：DeepSeek Harness 架构：为什么说“一切皆插件”？

**时长**：约 75–90 秒  
**画面基调**：项目架构图、官方架构文档截图（注明来源）、少量源码片段；避免把分组误读为调用顺序。

### 镜头 1：开场（0:00–0:10）

- 画面：架构图的顶部入口区。
- 口播：看 DeepSeek Harness 的架构，最容易被忽略的一点是：它没有一个需要打补丁的特权内核。
- 屏幕字：没有特权内核？

### 镜头 2：Cordis 与插件（0:10–0:26）

- 画面：架构图的“Cordis 插件框架”“一切皆插件”区域。
- 口播：官方文档把 Cordis 描述为底层的插件框架。插件通过共享上下文贡献服务、类型化事件和可逆副作用。模型适配器、工具注册表、会话日志，甚至 Agent Loop 本身，都可以从配置替换。
- 屏幕字：Cordis · 服务 · 事件 · 可逆副作用

### 镜头 3：入口与 Profile（0:26–0:40）

- 画面：Web UI、Desktop、CLI、ACP、Python SDK 的入口区域，以及 Profile / Bundle / Patch 区域。
- 口播：Web UI、Desktop、CLI、ACP 和 Python SDK 通过 Profile 启动。Profile 列出组合包；Bundle 提供配置行和挂载代码；Patch 按层覆盖或插入配置。后应用的层按行胜出，并替换整行 config。
- 屏幕字：Profile → Bundle / Patch → 插件树

### 镜头 4：核心服务（0:40–0:55）

- 画面：Agent Loop、Session、System Prompt、Tools、LLM Adapter、Agent Registry 区域。
- 口播：运行时里，Agent Loop 负责推进轮次和步骤，Session 保存追加日志，System Prompt 组装提示词与工具 schema，Tools 管理工具注册表和执行流水线，LLM Adapter 负责模型调用，Agent Registry 管理活跃 Agent。
- 屏幕字：Agent Loop · Session · System Prompt · Tools · LLM Adapter · Agent Registry

### 镜头 5：能力与边界（0:55–1:10）

- 画面：文件操作与 Bash、Skills 与 MCP、Subagent 与 Agent Teams、Schedule、权限预设、审批与沙箱。
- 口播：文件、Bash、Skills、MCP、Subagent、Agent Teams 和 Schedule 以插件形式接入。工具执行还要经过权限预设、审批和沙箱边界。注意，图里的分组表示职责和插件归属，不表示严格的源码调用顺序。
- 屏幕字：分组 ≠ 调用顺序

### 镜头 6：结尾（1:10–1:25）

- 画面：项目 README 的架构图与模块五目录。
- 口播：这张图来自 DeepSeek Harness 101 社区教程，项目里还有 Agent Loop、工具流水线、会话日志和多智能体运行时的逐篇分析。链接在简介；教程不是官方文档，具体行为请以你的 DSH 版本和官方资料为准。
- 屏幕字：GitHub：java2coffee/deepseek-harness-101
- 屏幕字：非官方社区教程

### 画面与字幕注意

- 架构图上的箭头只表示已核对的装配或服务关系，不表示严格调用顺序；口播必须同步说明。
- 不展示真实凭据、带 token 的启动地址、私有工作区路径和未脱敏日志。
- 若使用官方架构文档截图，应在画面或简介中标注“来源：DeepSeek Harness 官方文档”。
- 不使用“最强”“唯一”“零风险”等表述；不把社区教程写成官方背书。
