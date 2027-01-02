---
layout: tutorial
title: "DSH-401 · 项目一：打造你的专属 DeepSeek Harness 工作台"
description: "DeepSeek Harness 101 教程：项目一：打造你的专属 DeepSeek Harness 工作台"
---

# DSH-401 · 项目一：打造你的专属 DeepSeek Harness 工作台

> **文章状态：READY**  
> 任务编号：`DSH-401`｜所属模块：模块四 DSH 项目实战｜最后更新：2027-01-02  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

DeepSeek Harness（DSH）可以被打造成面向办公、开发、内容创作和研究任务的个人工作台。本章从一个已经安装并能正常运行的 DSH 出发，先建立可观察、可管理的核心工作台，再按来源和授权逐项评估多模态与自动化能力。整个过程强调“装一个、验一个”，而不是一次性批量安装后默认所有能力都成功。

## 学习目标

读完本文后，你将能够：

- 在 Plugins 中安装、启用并核对插件，在 Plugin Market 中发现和核对插件；理解 DSH 版本、Profile 与插件兼容性的关系。
- 使用 Better Sidebar 查看工作区文件、预览和编辑 Markdown，并在 Git 面板中核对变更。
- 使用 DSH Context 查看上下文组成、工具调用与用量，区分上下文占用量、计费 Token 与预估费用。
- 按验收清单完成图片理解、Agnes 生图与 ego lite 安装、网页任务的核对，并说明本地应用自动化等尚未验证的边界。


## 核心内容

![个人 DSH 工作台的三层能力概览](images/java2coffee-dsh-dashboard.png)

*图 0：个人 DSH 工作台的三层能力概览（维护者提供）。图中“CLI 安装已验证”对应本文隔离 Web Profile 的验证记录；操作步骤按 DSH Desktop 入口书写，桌面版安装路径按插件官方说明核对。该图是能力概览，不是实机截图。*

### 把工作台分成三层

先把“工作台”拆成可以分别验收的三层，能避免把“装了插件”误当成“能力已经可用”。

| 层次 | 组件 | 解决的问题 | 本文状态 |
| --- | --- | --- | --- |
| 管理 | dshmarket | 在 DSH 内浏览、搜索和安装社区插件 | 市场页面已验证；隔离环境经 CLI 安装（桌面版安装路径按插件官方说明核对） |
| 观察 | Better Sidebar | 文件树、预览与编辑、Git 变更、任务与时间线 | 文件预览、编辑与 Git 面板已验证 |
| 观察 | DSH Context | 上下文组成、Token、费用、Fleet 与多 Agent 协作 | Context、Insights 与 Fleet 已验证 |
| 扩展 | 视觉输入模型 | 识别与分析上传的图片 | 步骤 4 展示了一次图片分析与标注 |
| 扩展 | Agnes | 图片与视频生成 | 步骤 5 展示了接入与图片生成；视频未验证 |
| 扩展 | ego lite | 浏览器自动化 | 步骤 6 展示了安装与一次网页比价任务 |
| 扩展 | 本地应用操作 | 操作受支持的桌面应用 | 本文未验证；能力与权限边界见 DSH-305（该章也未执行应用操作） |

dshmarket 是第三方社区插件市场，不是 DSH 本体。Better Sidebar 与 DSH Context 也是第三方插件。它们让 DSH 更容易管理和观察，但并不改变 DSH 的权限模型：插件与 DSH 共用运行身份，可能读取工作区、调用工具或访问本地资源。安装前应核对项目来源、版本兼容性和许可证。

### DSH Market：DeepSeek Harness 的插件市场

DSH Market（包名 `dshmarket`，项目地址 <https://github.com/dsh-market/dsh-market>）是可直接安装在 DSH Desktop 与 Web UI 中的第三方社区插件市场，不是 DSH 本体内置的应用商店。它本身也是一个插件：先通过 Plugins → Add plugin 安装并启用，DSH 才会出现 Plugin Market 标签；侧栏入口是可选开关，可在市场卡片中开启或关闭。

它的作用是降低插件发现成本。打开 Plugin Market 后，可以在 Discover、Themes、Favorites、Installed 等页签中按关键词检索或分类浏览社区插件，查看插件名称、来源、版本、已安装状态与兼容性提示，并从市场发起安装。本文隔离运行中的市场页面显示当时目录约为 18.6k 个插件，并提示隐藏了 1 个与 DSH 0.4.0-rc.1 不兼容的插件；这类提示只能辅助筛选，不能代替对插件来源、权限和代码的检查。

![Plugins 页的 Add plugin 对话框](images/01-plugin-install.png)

*图 1：隔离 Web Profile 的 Plugins → Add plugin 对话框。输入框、安装来源选项与第三方插件提示可见；本文实验环境通过 CLI 安装三个插件。*

![Plugin Market 的 Discover 页面](images/02-plugin-market.png)

*图 2：隔离 Web Profile 安装 dshmarket 1.89.4 后的 Plugin Market。页面显示目录约 18.6k、隐藏 1 个与 DSH 0.4.0-rc.1 不兼容的插件，dsh-context 与 DSH Better Sidebar 标为 Installed。*

DSH Market 只负责发现和管理入口，不会因为装了它就自动获得 Better Sidebar 或 DSH Context；这两个插件仍需分别安装并验收。本文隔离验证使用的版本是 `dshmarket@1.89.4`（MIT），市场页面见图 3。

### Better Sidebar：把文件与 Git 放到会话旁边

Better Sidebar（[项目地址](https://github.com/omdsh-dev/DSH-better-sidebar)）在会话底部增加工作台。本文验证版本默认折叠，点击 **Expand bottom panel** 后可以看到 Files、Side Chat、Git、Clues、Tasks、Terminal 等入口；不同版本的名称可能变化。Files 面板可以浏览工作区文件，选中 Markdown 后右侧会打开 Preview、Live、Edit 视图。本文在隔离工作区中预览了 `workspace-report.md`，并通过 Edit 在文件末尾追加一行后保存成功。Git 面板读取工作区仓库，在演示仓库中显示 `Changes 1`、分支 `main*` 与 `No upstream`；整个过程没有提交或推送。

面板布局与入口可在 **Settings → Side card** 或侧栏的 Sidebar settings 中调整。本文只验证了 Files 预览/编辑和 Git 状态，没有逐项测试 Clues、Tasks、Timeline、子 Agent 拓扑与 Terminal。若当前工作区不是 Git 仓库，Git 面板会提示初始化仓库；是否初始化由你决定。

### DSH Context：看清上下文与用量

DSH Context（[项目地址](https://github.com/bowenliang123/dsh-context)）提供多个观察入口：左侧的 **Context Insights** 用于跨会话查看计费 Token、预估费用、缓存命中、活动热力图与会话卡；会话顶部的 **Context** 标签页显示统计、组成、时间线、事件、文件与命令活动；**Fleet** 显示 Agent 网络与子 Agent 协作；插件文档还提供 `/context` 命令与偏好设置卡片。本文打开了 Context、Insights 与 Fleet 页面；`/context` 命令和偏好设置未单独验证。

需要区分三个口径：**当前上下文占用量**是这一刻窗口里有哪些内容；**累计计费 Token** 是请求中被计费的数量；**预估费用** 是按插件掌握的定价与 usage 计算的估算值。费用以服务商账单为准，不在价格表中的模型会显示 `Not priced`。在本文运行中，Context 标签页显示 1 turn、5 steps、6 次工具调用和 1 次命令执行；受控端点未返回 usage，Token Stats 为 0，但 Context Browser 仍给出约 11.8k Token 的组成估算。这不是矛盾，而是“上下文里有什么”和“账单计了多少”两个不同问题。

DSH Context 提供的是可观察性，不保证自动缩短上下文、降低成本或恢复历史信息。发现上下文过长或费用异常时，应先定位实际消耗来源，再决定精简输入、减少重复工具输出或另起会话。

### 图片理解、Agnes、ego lite 与本地应用

图片理解取决于所选模型与接入方式是否支持视觉输入。DSH 可以通过文件与图像工具读取图片，具体用法见 DSH-203。步骤 4 展示了在 DSH Desktop 中选择支持视觉输入的模型后，要求它从短视频封面角度指出问题并标注修改位置的结果；验收时应看回答是否基于图像内容，而不能把“能生成图片”当成“能理解图片”。

[Agnes AI 官方文档](https://agnes-ai.cn/zh-Hans/docs/overview)提供 OpenAI 兼容的文本 API 以及独立的媒体端点：图片使用 `POST /v1/images/generations`，视频使用 `POST /v1/videos` 创建任务并按文档轮询结果。[AgnesAI-Models 官方模型目录](https://github.com/AgnesAI-Labs/AgnesAI-Models)列出国际站 Base URL 为 `https://apihub.agnes-ai.com/v1`；中国站接入文档给出 `https://api.agnes-ai.cn/v1`。两站的模型与计费不同，应以官方定价页与接入文档为准。DSH 的聊天模型配置不会自动把这些媒体端点变成工具，需要可信的第三方插件或自定义工具桥接。步骤 5 展示了把 `AGNES_API_KEY` 放在环境变量中、让 DSH 接入出图能力并生成一张图片的过程；视频生成、计费与中国站/国际站差异仍需按官方文档核对，本文未验证视频生成。

[ego lite](https://github.com/citrolabs/ego-lite) 是 citrolabs/ego-lite 项目提供的、供人与 Agent 并行使用的浏览器。步骤 6 展示了在 DSH 中安装 ego lite，并让它搜索 300 元以内的机械键盘、比较价格、评分和差评后生成对比表的过程；首次设置（是否导入浏览器数据）由使用者自行决定，接入时仍应核对项目来源。本地应用操作由 DSH 的 Computer Use 能力提供，是否可用取决于主机、平台权限与用户授权，具体边界见 DSH-305；本文没有验证 Notes、Calendar 或 Finder；DSH-305 也只做了能力查询，没有执行应用操作。

## 操作步骤

以下步骤按 DSH Desktop 的界面顺序书写。步骤 1–3 的隔离验证截图来自与 DSH Desktop 共用同一套界面组件的 Web Profile；步骤 4–6 是 DSH Desktop 的实际操作截图。桌面版三个核心插件的安装路径按插件官方说明核对，相关验证边界见各步骤说明。


### 步骤 1：在 DSH Desktop 中安装并确认三个核心插件

1. 打开 DSH Desktop，点击左侧 **Plugins**（插件），再点击右上角 **Add plugin**（添加插件）。
2. 在输入框中填入 `dshmarket`，点击 **Install**，按界面提示启用；安装后 Plugins 页会出现 **插件市场** 标签，左侧也可能出现 插件市场入口。

3. 用同样方式安装 `dsh-better-sidebar` 与 `dsh-context`。如果提示版本不兼容，按插件 README 的兼容矩阵选择版本，不要直接升级 DSH Desktop。安装后如入口未出现，按插件说明刷新页面、重新打开工作台或重启 DSH Desktop。
4. 回到 **My plugins**，确认 Better Sidebar、Context (dsh-context) 与 dshmarket 均出现在 Installed 且已启用；打开 **插件市场**，确认目录能加载并显示已安装状态。

![DSH Market](images/java2coffee-dsh-market.png)

*图 3：DSH Desktop 的插件市场（维护者提供）。页面显示已安装 3 个插件，红框标注了侧栏入口与 Better Sidebar、DSH Context 两个已安装插件；该图与图 1、图 2 不是同一次运行。*

### 步骤 2：在 DSH Desktop 中生成报告，用 Better Sidebar 预览、编辑与核对 Git

在 DSH Desktop 中打开一个 Git 仓库工作区，新建会话并选择已配置的模型，然后发送：

```text
请分析当前工作区，生成一份 Markdown 格式的项目分析报告。

内容包括项目概况、目录结构、主要功能和技术架构。
将报告保存为 workspace-report.md，不修改现有项目源码。
对于不能确认的信息，请明确标注。
```

桌面版操作与验收：

在会话底部展开 Better Sidebar 工作台（按钮可能显示为 **Expand bottom panel**），选择 **Files**，在文件树中打开 `workspace-report.md`，界面见图 4。

![Better Sidebar 的 Files 预览与工作区文件树](images/03-files-preview.png)

*图 4：隔离 Web Profile 中 Better Sidebar 的 Files 预览与工作区文件树。`workspace-report.md` 是本次会话生成的文件，报告内容与 Git 状态见公开证据。*


### 步骤 3：在 DSH Desktop 中打开 DSH Context，读取上下文与用量

1. 在桌面版会话顶部点击 **Context** 标签页，查看 Context Stats、Input / Output、Tool Calls、Token Stats、Context Timeline 与 Context Browser，界面见图 5。
2. 若已运行子 Agent 或 Team 任务，再查看 **Fleet**；本文会话没有子 Agent，Fleet 显示空状态。
3. 在桌面版左侧点击 **Context Insights**，按时间范围查看会话卡、计费 Token、预估费用、缓存命中与活动热力图，界面见图 6。
4. 需要在不离开聊天时查看上下文，可使用插件文档列出的 `/context` 命令；本文没有单独验证该命令的弹窗。

![DSH Context 的 Context 标签页](images/04-context-tab.png)

*图 5：DSH Context 的 Context 标签页（隔离 Web Profile，受控测试模型）。页面包含 Context Stats、Token Stats、Current Context、Context Browser、Context Timeline 与 Plugin Info。Token Stats 为 0 是因为受控端点未返回 usage；Context Browser 仍显示约 11.8k Token 的组成估算。*

![DSH Context 的 Context Insights 页面](images/05-context-insights.png)

*图 6：隔离 Web Profile 的 Context Insights 页面（受控测试模型）。页面显示 1 个会话、6 次工具调用、270ms 活跃时间；由于端点未返回 usage，Tokens Used 为 0、费用显示为 —。*

### 步骤 4：在 DSH Desktop 中用视觉模型分析图片

**图片理解**：在桌面版模型选择器中选择明确支持图片输入的模型，上传或拖入自己拥有使用权的图片，再要求它逐项分析。验收标准是输出基于实际图像内容，而不是复述文件名或猜测。

1. 选择要分析的图片，比如短视频封面，然后输入“从短视频封面的角度挑毛病，告诉我哪里不清楚，哪里需要修改，在图中标记出来”。

   ![DSH 图片理解：上传短视频封面并提出修改要求](images/image-analysis-01.png)

   *图 7：DSH Desktop 中上传短视频封面并输入分析要求（维护者提供）。*

2. DSH 会给出分析建议，并在图上标注需要修改的位置。

   ![DSH 图片理解：输出修改建议并标注问题位置](images/image-analysis-02.png)

   *图 8：DSH Desktop 返回的分析结果（维护者提供）。回复在封面上标注 6 处问题，并在右侧给出修改建议。*

### 步骤 5：在 DSH Desktop 中接入 Agnes 并生成图片

**Agnes**：先按官方文档确认中国站或国际站的 Base URL、模型、端点、API Key、计费与异步视频查询方式，再选择可信的接入方式（第三方插件或自定义工具）。不要仅凭产品名安装同名包。验收标准是真实生成并打开图片或视频，并记录输出位置与可获得的费用信息。

1. 访问 <https://platform.agnes-ai.com/>，注册账号后创建 API Key。
2. 配置环境变量 `AGNES_API_KEY`。
3. 输入“请帮我接入Agnes的出图能力，Key保存在环境变量AGNES_API_KEY里，从文件读取，不要写进代码”。

   ![接入 Agnes 出图能力](images/agnes-plugin.png)

   *图 9：DSH Desktop 中输入 Agnes 出图能力接入请求（维护者提供）。提示词要求从环境变量 `AGNES_API_KEY` 读取 Key。*

4. 输入“帮我用Agnes生成一只坐在窗台上的橘猫”，验证 Agnes 生图功能。

   ![Agnes 生成的窗台橘猫](images/agnes-image-generation.png)

   *图 10：同一会话用 Agnes 生成窗台橘猫的结果（维护者提供）。界面显示生成结果与工具调用摘要。*

### 步骤 6：在 DSH Desktop 中安装并使用 ego lite

1. 输入“帮我安装ego lite 浏览器”，让 DSH 安装 ego lite 浏览器。

   ![DSH 安装 ego lite 浏览器的完成结果](images/ego-lite-install.png)

   *图 11：DSH 完成 ego lite 安装后的回复（维护者提供）。界面列出 ego lite 0.6.6.32（Apple Silicon 原生版）、来源与签名校验结果，以及已注册的 `ego-browser` 技能。*

2. 输入“用ego lite帮我搜索三百元以内的机械键盘，比较价格、评分和差评，最后出一张对比表格”。

   ![用 ego lite 搜索并整理机械键盘对比表](images/ego-lite-browser-use.png)

   *图 12：DSH 使用 ego lite 完成机械键盘比价后的回复与对比表（维护者提供）。界面说明京东登录验证需本人操作，数据来自商品页公开展示的价格与累计口碑。*


## 技术图表

图 1、图 2、图 4–图 6 来自隔离 Web Profile（与 DSH Desktop 共用同一套界面组件）；图 3 与图 7–图 12 是维护者提供的 DSH Desktop 实际操作截图。桌面版三个核心插件的安装路径按插件官方说明核对。

![个人 DSH 工作台的能力分层与验证边界](images/java2coffee-workbench-architecture.png)

*图 13：个人 DSH 工作台的能力分层与验证边界（Archify 生成，源文件保留在本章 `images/archify/`）。*


## 常见问题

### dshmarket、Better Sidebar 和 DSH Context 是 DSH 官方内置的吗？

不是。它们是需要单独安装的社区插件；本文验证的是它们在 DSH 0.4.0-rc.1 隔离 Profile 中的加载与界面。DSH 内置的插件管理入口负责安装和启用这些插件，插件本身的能力与后续更新由各自项目负责。

### 为什么 DSH Context 显示 Token 为 0，但上下文浏览器里还有内容？

本文使用的是脚本化受控测试模型，端点没有返回 usage，所以计费 Token 为 0。Context Browser 仍会根据请求中的系统提示、工具定义、消息和工具结果估算组成。真实模型请求通常会产生 usage，但估算费用仍只是参考，实际费用以服务商账单为准。

### 安装 Agnes 或 ego lite 后就能直接生成图片、视频或浏览网页吗？

安装只是接入的第一步。Agnes 的媒体端点与 DSH 的聊天协议不同，需要插件或自定义工具桥接；步骤 5 展示了 Agnes 的图片生成，步骤 6 展示了 ego lite 安装与一次网页比价任务，Agnes 的视频生成、不同站点的配置与费用仍需按官方文档核对。ego lite 的首次设置与登录由使用者自行完成；接入前要确认来源、版本、权限、登录与费用要求。

## 本章小结

- 先把工作台分成管理、观察、扩展三层，逐层安装并验收，不批量安装后默认成功。
- dshmarket 解决插件发现，Better Sidebar 解决文件与 Git 观察，DSH Context 解决上下文与用量观察；三者都在隔离 Profile 中实际加载并打开。
- 受控测试模型可以验证 DSH 的工具与界面流程，但不能替代真实模型的识图、生成和诊断能力。
- 图片理解、Agnes 与 ego lite 已在步骤 4–6 展示实际操作；本地应用自动化仍需单独核对来源、接入方式、权限与费用，未执行的能力不能标为已验证。


## 章节导航

[← 上一篇：DSH-305 自动电脑操作](../../03-extension/05-computer-use/) ｜ [返回目录](../../../) ｜ [下一篇：DSH-402 项目二：接手陌生仓库，完成可复现的缺陷修复 →](../02-bugfix-and-regression/)
