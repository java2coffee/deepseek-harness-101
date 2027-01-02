# 第三方组件与许可证声明

本文件记录仓库中出现的第三方内容、组件及其许可信息。**它不是本项目的许可证**；本项目采用 MIT License，范围见 [README.md](README.md#开源许可证) 与 [LICENSE](LICENSE)。本项目的许可证不改变第三方组件原有的许可、署名或商标要求。

## Archify 与生成图表

- 组件：Archify `3.5.0`，固定 commit [`4bf3d33a43a7f95e8c0af6c6194eafda4fcc8c87`](https://github.com/tt-a1i/archify/tree/4bf3d33a43a7f95e8c0af6c6194eafda4fcc8c87)。
- 许可：Apache License 2.0，保留历史 MIT 授权与第三方声明。版权归 `tt-a1i (Archify)`、`Cocoon AI` 及相应作者所有。
- 使用方式：DSH-101 的两张图表与 DSH-102 的本地启动边界图由 Archify 3.5.0 生成；仓库保留其原生 JSON、交互 HTML 与最终图（DSH-102 的最终图由维护者替换为 `java2coffee-local-startup-boundary.png`，同 stem 的源 JSON/HTML 保留）。Archify CLI/Skill 本体不纳入首版公开文件；生成物内嵌 Archify 运行时代码与模板。
- 许可文本位置：每个生成的交互 HTML 在 `archify-software-notices` 中保留完整软件声明与许可证；导出的 SVG 也内嵌字体与软件许可声明。再分发时请不要删除这些声明。
- 上游资料：[Archify 仓库](https://github.com/tt-a1i/archify)、[Archify LICENSE](https://github.com/tt-a1i/archify/blob/main/LICENSE)、[Archify NOTICE](https://github.com/tt-a1i/archify/blob/main/NOTICE)、[Archify THIRD_PARTY_NOTICES](https://github.com/tt-a1i/archify/blob/main/THIRD_PARTY_NOTICES.md)。

Archify 的软件许可覆盖其内嵌运行时与模板，不改变用户创作内容（例如图表标题、节点文案与排版数据）的归属。Archify 随附的第三方图标、品牌标记与字体仍受各自条款约束；本次发布的两张图表使用通用图标，不使用第三方品牌标志。

### 字体

- **JetBrains Mono**：版权归 The JetBrains Mono Project Authors，SIL Open Font License 1.1。上游：<https://github.com/JetBrains/JetBrainsMono>。
- **Excalifont**：版权归 Excalidraw，SIL Open Font License 1.1。上游：<https://github.com/excalidraw/excalifont>。

两种字体以子集形式内嵌在 Archify 生成的 HTML/SVG 中；完整许可文本随生成物保存。中文或未覆盖字符仍使用系统字体回退，本项目不单独分发字体文件。

## DeepSeek Harness

- 官方项目：[deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness)，MIT License，Copyright (c) 2026 DeepSeek。
- 使用方式：本教程以其官方文档、官方源码信息与真实 Web UI 截图为技术依据，并在各章正文的参考资料中标注来源。首版公开清单不包含官方源码或文档副本。
- 本项目是非官方社区教程；DeepSeek、DeepSeek Harness 及相关名称、图标与商标归其权利人所有。本项目的使用不表示官方认可或合作。

官方许可证固定位置：<https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/LICENSE>。

为便于核对，DeepSeek Harness 官方项目的许可证文本如下（Copyright (c) 2026 DeepSeek）：

```text
MIT License

Copyright (c) 2026 DeepSeek

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 菜鸟教程页面观点引用

- 来源页面：[菜鸟教程《DeepSeek Harness 简介》](https://www.runoob.com/deepseek-harness/deepseek-harness-intro.html)，版权归原作者或权利人所有；使用条款见[菜鸟教程免责声明](https://www.runoob.com/disclaimer)。
- 引用方式：DSH-101 的“AI 工程范式的三次跃迁”和“Harness 与相关工具的关系”两节是对该页面相关段落与表格的改写引用。当前版本的公开文件未包含该页面的图片或完整正文。
- 观点归属：上述两节分别转述该页面的归纳和产品对比观点。“AI 工程范式的三次跃迁”的划分不是 DSH 官方术语；“Harness 与相关工具的关系”中的第三方产品定位与对比仅代表该页面观点，不是本项目的独立评测。DSH 自身的技术事实以本项目引用的官方资料为准，其他产品请以各自官方说明为准。

## 菜鸟教程安装页图片

- 来源页面：[菜鸟教程《DeepSeek Harness 安装教程：桌面版、npm、源码与 Python SDK》](https://www.runoob.com/deepseek-harness/deepseek-harness-install.html)，版权归原作者或权利人所有；使用条款见[菜鸟教程免责声明](https://www.runoob.com/disclaimer)。
- 引用方式：DSH-102 的图 1（官网桌面端下载入口）、图 2（桌面端界面示例）与图 3（`dsh web` 终端输出）来自该页面，按原图复制并重新命名，分别保存为 `desktop-download-page.png`、`desktop-app-interface.png` 与 `npm-web-ui-terminal.png`。原图 URL 为：
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1792211603051.png>
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1dd.png>
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1787194344146.png>
- 许可状态：该页免责声明只说明用于个人学习、研究或欣赏及其他非商业性、非盈利性用途，未确认允许本项目在 MIT 许可下再分发这些图片；已在项目内部发布阻塞记录中登记 `IMG-001`。图片不在本项目 MIT 许可范围内。
- 当前树：DSH-102 包含上述三张图片；若后续确认授权、替换或移除，应同步章节、站点与本节声明。该页另有一张 `npx` 首次安装提示图未纳入当前章节。

## 菜鸟教程桌面版页面图片

- 来源页面：[菜鸟教程《DeepSeek Harness 桌面版使用》](https://www.runoob.com/deepseek-harness/deepseek-harness-desktop.html)，版权归原作者或权利人所有；使用条款见[菜鸟教程免责声明](https://www.runoob.com/disclaimer)。
- 引用方式：DSH-103 当前保留并引用该页面的 6 张图片，按原图下载并重命名保存于 `chapters/01-quick-start/03-dsh-desktop-usage/images/`。其余 4 张教程操作截图与 1 张能力概览图由维护者提供，不属于该页面图片，来源与哈希记录在 `docs/evidence/dsh103-desktop-usage.txt`。正文不单列来源，出处与许可信息统一记录于本声明。原图与本地文件名对应如下：
  - <https://www.runoob.com/wp-content/uploads/2026/10/deepseek-harness-desktop-3.png> → `desktop-download-entry.png`
  - <https://www.runoob.com/wp-content/uploads/2026/10/deepseek-harness-desktop-1.png> → `desktop-install-packages.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/harness-0.2.1-models.jpg> → `desktop-model-settings.jpg`
  - <https://www.runoob.com/wp-content/uploads/2026/08/harness-0.2.1-permissions.jpg> → `desktop-access-modes.jpg`
  - <https://www.runoob.com/wp-content/uploads/2026/08/harness-0.2.1-plugins.jpg> → `desktop-plugins.jpg`
  - <https://www.runoob.com/wp-content/uploads/2026/10/deepseek-harness-desktop-11.png> → `desktop-plugin-creator.png`
- 文字与示例改编：DSH-103 的操作流程、示例提示词、三张表格（桌面版能力、界面分区、首次配置模型）与两个实战任务的预期结果也改写自该页面；正文不单列来源。该页面内容的再分发许可同样受上述免责声明约束，当前仅作为用户指定资料保留并登记 `IMG-002`。
- 已移除：DSH-103 原先使用的主界面、侧栏、侧栏预览与交互图，以及已由维护者本地截图替换的工作区菜单、只读结果、写入结果与网页预览图，不再属于该页面的当前引用。
- 许可状态：该页免责声明仅说明内容用于个人学习、研究或欣赏及其他非商业性、非盈利性用途，未确认允许本项目在 MIT 许可下再分发当前保留的 6 张图片；已登记为发布阻塞项 `IMG-002`。这些图片不在本项目 MIT 许可范围内。
- 当前树：DSH-103 包含上述 6 张来源页面图片与 5 张维护者提供的图片；若后续确认授权、替换或移除，应同步章节、站点、检查与本节声明。

## 菜鸟教程模型配置页图片

- 来源页面：[菜鸟教程《DeepSeek Harness 模型配置》](https://www.runoob.com/deepseek-harness/deepseek-harness-model-providers.html)，版权归原作者或权利人所有；使用条款见[菜鸟教程免责声明](https://www.runoob.com/disclaimer)。
- 引用方式：DSH-104 当前保留并引用该页面的 8 张图片，按原图下载并重命名保存于 `chapters/01-quick-start/04-configure-models/images/`。正文不单列来源，出处、图片映射与许可信息统一记录于本声明。原图与本地文件名对应如下：
  - <https://www.runoob.com/wp-content/uploads/2026/08/harness-0.2.1-models.jpg> → `model-settings-page.jpg`
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1787307137292.png> → `add-provider.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1787307137292-1.png> → `zhipu-coding-plan.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1787307457143.png> → `model-selector-glm.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1787307671181.png> → `add-custom-provider.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/harness-0.2.1-custom-provider.jpg> → `custom-provider-form.jpg`
  - <https://www.runoob.com/wp-content/uploads/2026/08/providers-custom-form.zh_.png> → `custom-provider-fields.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/harness-0.2.1-image-input.jpg> → `image-input-options.jpg`
- 维护者提供的概览图：DSH-104 另引用 `chapters/01-quick-start/04-configure-models/images/java2coffee-dsh-model-config.png`（1672×941，3,323,386 字节，SHA-256 `8b74f4bb34c7372767f6f2e7f183ea35959abbcc9f8d31637a8c8abbe6e6372a`），由维护者于 2026-12-30 加入，正文作为图 0 引用。该图不是从上述来源页面下载，不属于该页面的 8 张图片或 `IMG-003`。
- 文字、表格与示例引用：DSH-104 当前正文的提供方类型、模型列表更新、目录提供方、自定义提供方、推理等级、图片输入与排错内容，以及提供方类型表、原生认证表、自定义提供方字段表、推理等级兼容配置表、排错表和 YAML 提供方配置示例，均来自该页面；正文不单列来源。原 Archify 凭据图、三张隔离环境截图及其源文件已从当前树移除；旧版 Step 11 证据保留为历史资料。页面中的界面版本、模型名称与菜单项可能与本机版本不同。
- 许可状态：该页免责声明只说明内容用于个人学习、研究或欣赏及其他非商业性、非盈利性用途，未确认允许本项目在 MIT 许可下再分发这些图片与正文；已在项目内部发布阻塞记录中登记 `IMG-003`。相关图片与文字不在本项目 MIT 许可范围内。
- 图片画面：原图保留演示账号 `xxx`、会话标题与来源页面的演示内容（部分画面可见 RUNOOB.COM 字样）。这些画面不含真实 API 密钥；正文未利用这些画面说明来源。
- 当前树：DSH-104 包含上述 8 张来源页面图片与 1 张维护者提供的概览图；若后续确认授权、替换或移除页面图片，应同步章节、站点、证据与本节声明。

## 菜鸟教程插件页面图片

- 来源页面：[菜鸟教程《DeepSeek Harness 插件：制作、查找、安装与验证》](https://www.runoob.com/deepseek-harness/deepseek-harness-plugins.html)，版权归原作者或权利人所有；使用条款见[菜鸟教程免责声明](https://www.runoob.com/disclaimer)。
- 引用方式：DSH-201 当前保留并引用该页面的 8 张图片，按原图下载并重命名保存于 `chapters/02-core/01-plugins-and-verification/images/`。正文不单列来源，出处、图片映射与许可信息统一记录于本声明。原图与本地文件名对应如下：
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1792916722117.png> → `builtin-plugin-config.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/harness-0.2.1-plugins.jpg> → `plugin-management.jpg`（同一原图也用于 DSH-103 的 `desktop-plugins.jpg`）
  - <https://www.runoob.com/wp-content/uploads/2026/10/runoob_1792914549446.png> → `create-plugin-entry.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1792915615647.png> → `ai-plugin-install-guide.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1792915684017.png> → `add-plugin-local-path.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1792915711297.png> → `plugin-installed.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1792915782898.png> → `plugin-enabled.png`
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1792915885906.png> → `plugin-source-in-editor.png`
- 文字引用：DSH-201 当前正文围绕内置插件与额外安装、插件页来源核对、用 DSH 开发并安装插件、`dsh plugin` 安装到指定 profile，以及安装后的四层验证展开，内容来自该页面并按教程结构重写；正文不单列来源。原文件工具章节、旧截图与 `examples/` 示例已从当前树移除，旧证据保留为历史资料。
- 许可状态：该页免责声明只说明内容用于个人学习、研究或欣赏及其他非商业性、非盈利性用途，未确认允许本项目在 MIT 许可下再分发这些图片与正文；已在项目内部发布阻塞记录中登记 `IMG-005`。相关图片与文字不在本项目 MIT 许可范围内。
- 图片画面：原图保留演示账号 `xxx`、演示会话标题、示例路径与插件包名（部分画面可见 RUNOOB.COM 字样）。这些画面来自公开发布的来源页面，不含真实 API 密钥；正文提醒读者使用本机的实际路径与插件来源。
- 当前树：DSH-201 包含上述 8 张来源页面图片；若后续确认授权、替换或移除，应同步章节、站点、证据与本节声明。

## 菜鸟教程自动化任务页面图片

- 来源页面：[菜鸟教程《DeepSeek Harness 自动化任务》](https://www.runoob.com/deepseek-harness/deepseek-harness-schedule.html)，版权归原作者或权利人所有；使用条款见[菜鸟教程免责声明](https://www.runoob.com/disclaimer)。
- 引用方式：DSH-202 当前保留并引用该页面的 8 张图片，按原图下载并重命名保存于 `chapters/02-core/02-automation-tasks/images/`。正文不单列来源，出处、图片映射与许可信息统一记录于本声明。原图与本地文件名对应如下：
  - <https://www.runoob.com/wp-content/uploads/2026/10/runooob_1792917296027.png> → `01-automation-tasks-empty.png`
  - <https://www.runoob.com/wp-content/uploads/2026/10/runoob_1792918045565.png> → `02-task-list.png`
  - <https://www.runoob.com/wp-content/uploads/2026/10/runoob-1792917784134.png> → `03-rule-panel.png`
  - <https://www.runoob.com/wp-content/uploads/2026/10/runoob_1792918329004.png> → `04-task-menu.png`
  - <https://www.runoob.com/wp-content/uploads/2026/10/runoob_1792917725899.png> → `05-create-reminder-prompt.png`
  - <https://www.runoob.com/wp-content/uploads/2026/10/runoob_1792917763091.png> → `06-reminder-created.png`
  - <https://www.runoob.com/wp-content/uploads/2026/10/runoob_1792918500936.png> → `07-repeat-rule-menu.png`
  - <https://www.runoob.com/wp-content/uploads/2026/10/runoob_1792918530772.png> → `08-delete-confirm-dialog.png`
- 文字引用：DSH-202 当前正文围绕自动化任务入口、两条创建路径、模式边界、六类调度规则、任务页查看/修改/暂停/恢复/立即执行/删除、投递目标与历史保留展开，内容来自该页面并按教程结构重写；其中工具名、手动创建、暂停/恢复、每次新建会话与投递语义按本机 0.4.0-rc.2 随包文档校正。正文不单列来源。原 shell/jobs 章节、2 张 Job 截图与 `examples/` 示例已从当前树移除，旧证据保留为历史资料。
- 许可状态：该页免责声明只说明内容用于个人学习、研究或欣赏及其他非商业性、非盈利性用途，未确认允许本项目在 MIT 许可下再分发这些图片与正文；已在项目内部发布阻塞记录中登记 `IMG-006`。相关图片与文字不在本项目 MIT 许可范围内。
- 图片画面与版本差异：原图保留演示账号 `xxx`、演示会话标题、演示工作区名、“预览版”标记与来源页面的红框标注（部分画面可见 RUNOOB.COM 字样），不含真实 API 密钥。来源页未标注 DSH 版本，其文字中的 `schedule_update`/`schedule_delete` 与当前 0.4.0-rc.2 的 `schedule_view`/`schedule_edit` 不同。
- 当前树：DSH-202 包含上述 8 张来源页面图片；若后续确认授权、替换或移除，应同步章节、站点、证据与本节声明。

## 菜鸟教程多模态页面图片

- 来源页面：[菜鸟教程《DeepSeek Harness 多模态》](https://www.runoob.com/deepseek-harness/deepseek-harness-modality.html)，版权归原作者或权利人所有；使用条款见[菜鸟教程免责声明](https://www.runoob.com/disclaimer)。
- 引用方式：DSH-203 当前保留并引用该页面的 2 张技术图示，保存于 `chapters/02-core/03-multimodal/images/`。正文不单列来源，出处、图片映射与许可信息统一记录于本声明。原图与本地文件名对应如下：
  - <https://www.runoob.com/wp-content/uploads/2026/08/multimodal-pipeline.svg> → `03-multimodal-pipeline.png`（原 SVG 转为 PNG，输出 1960×660，未改写图中内容）
  - <https://www.runoob.com/wp-content/uploads/2026/08/image-input-paths.svg> → `04-image-input-paths.png`（原 SVG 转为 PNG，输出 1920×840，未改写图中内容）
- 维护者提供的概览图：DSH-203 另引用 `chapters/02-core/03-multimodal/images/dsh-multimodel.png`（1672×941，2,967,194 字节，SHA-256 `3e19226b81d22c18ec87e4db7495a7c77ba64f2d26c33a2a568ff850ed5208f5`），由维护者于 2027-01-02 加入，正文作为图 0 引用。该图不是从上述来源页面下载，不属于 `IMG-007` 的第三方图片。
- 文字与示例引用：DSH-203 当前正文围绕多模态概念、视觉理解模型、在 DSH 中选择视觉模型并输入图片或 PPT、多模态 API 的三种格式与三种图片传入方式、Files API、计费、缩放与限制展开，内容来自该页面并按教程结构重写；用户明确将最新模型校正为 DeepSeek-V4.1-Flash-1214，并说明其与上一代实验模型 DeepSeek-V4-Flash-Vision-Exp 同属图文理解型多模态、Vision-Exp 已下线且 V4.1-Flash-1214 整体更强，正文与该口径同步。正文不单列来源。原长任务管理章节、4 张计划/Goal/待办截图以及来源页面的 2 张界面截图已从当前树移除，旧证据保留为历史资料。
- 许可状态：该页免责声明只说明内容用于个人学习、研究或欣赏及其他非商业性、非盈利性用途，未确认允许本项目在 MIT 许可下再分发这些图片与正文；已在项目内部发布阻塞记录中登记 `IMG-007`。相关图片与文字不在本项目 MIT 许可范围内。
- 图片画面与版本差异：两张图保留原图模型名示例（包含旧模型名称 DeepSeek-V4-Flash-Vision-Exp，画面可见 RUNOOB.COM 字样），不含真实 API 密钥。正文与图注已说明旧模型已下线，当前应使用 DeepSeek-V4.1-Flash-1214；图示未重绘。维护者概览图中的模型名称为 DeepSeek-V4.1-Flash-1214。
- 当前树：DSH-203 包含上述 2 张来源页面图示与 1 张维护者概览图；若后续确认授权、替换或移除，应同步章节、站点、证据与本节声明。

## 菜鸟教程运行模式页面图片

- 来源页面：[菜鸟教程《DeepSeek Harness 运行模式》](https://www.runoob.com/deepseek-harness/deepseek-harness-modes.html)，版权归原作者或权利人所有；使用条款见[菜鸟教程免责声明](https://www.runoob.com/disclaimer)。
- 引用方式：DSH-204 当前保留并引用该页面的 3 张界面截图，按原图下载并重命名保存于 `chapters/02-core/04-modes/images/`。正文不单列来源，出处、图片映射与许可信息统一记录于本声明。原图与本地文件名对应如下：
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob4_1793753970271.png> → `04-standard-mode-read.png`
  - <https://www.runoob.com/wp-content/uploads/2026/11/runooob_1793757263074.png> → `06-creator-prompt.png`
  - <https://www.runoob.com/wp-content/uploads/2026/11/runoob_1793757559193.png> → `07-pomodoro-result.png`
- 维护者提供的图片：DSH-204 另引用 `chapters/02-core/04-modes/images/01-five-modes.png`（2068×1161，256,639 字节，SHA-256 `c3da36325fa8c7698e3b54297ec71a7624acc2b76585d5b673b9587e7f3158fb`）作为图 1，以及 `chapters/02-core/04-modes/images/dsh-5-models.png`（1672×941，3,563,908 字节，SHA-256 `dbca87b26633e2166324f54676e8496c52f305a42787d4a98b5d41d0afa716dd`）作为图 0，均由维护者于 2027-01-02 提供。两张图不是从上述来源页面下载，不属于该页面的 3 张图片或 `IMG-008`；图 0 是五种运行模式概览图，不是本项目用 Archify 生成的图表。
- 文字、表格与示例引用：DSH-204 当前正文围绕模式与插件组合、五种运行模式、模式选择决策表、创造模式首次体验、提示词技巧、演示案例、固化为自定义预设与安全事项展开，内容来自该页面并按教程结构重写；用户明确将最新版本运行模式更新为 5 种（新增聊天模式），并参考维护者截图；正文同时说明来源页面较早截图仅为四项，以及极简模式在来源页面与最新版界面中的描述差异。正文不单列来源。原委派与协作章节、3 张 Subagent/Agent Teams 截图已从当前树移除，旧证据保留为历史资料。
- 许可状态：该页免责声明只说明内容用于个人学习、研究或欣赏及其他非商业性、非盈利性用途，未确认允许本项目在 MIT 许可下再分发这些图片与正文；已在项目内部发布阻塞记录中登记 `IMG-008`。相关图片与文字不在本项目 MIT 许可范围内。
- 图片画面与版本差异：来源页面 3 张图保留演示工作区名、演示模型名与红框标注（部分画面可见 RUNOOB.COM 字样），“预览版”标记可见，不含真实 API 密钥；较早四项模式菜单、工作区与模型选择、旧创造模式菜单 3 张页面截图已从当前树移除。维护者截图展示最新五项模式菜单，概览图概括五种模式分工。正文与图注已说明版本差异。
- 当前树：DSH-204 包含上述 3 张来源页面截图与 2 张维护者图片；若后续确认授权、替换或移除，应同步章节、站点、证据与本节声明。

## dshbook《Harness 的工作原理》页面图片

- 来源页面：[《从零开始玩转 DeepSeek Harness》第 14 章 Harness 的工作原理](https://dshbook.penguin.ooo/chapter14/)，来源仓库 [Prism-Shadow/dsh-book](https://github.com/Prism-Shadow/dsh-book)，版权归原作者或权利人所有。仓库根目录未提供 LICENSE 文件，GitHub API 的 license 字段为 `null`，未确认允许本项目在 MIT 许可下再分发这些图片与正文。
- 引用方式：DSH-205 当前保留并引用该页面的 5 张图示，均按原 SVG 使用 `rsvg-convert -z 2` 转为 PNG 保存于 `chapters/02-core/05-harness-working-principles/images/`。正文不单列来源，出处、图片映射与许可信息统一记录于本声明。原图、本地文件名与输出规格对应如下：
- 维护者提供的概览图：DSH-205 另引用 `chapters/02-core/05-harness-working-principles/images/dsh-harness-mechanism.png`（1672×941，3,278,540 字节，SHA-256 `0ed2b8b12c4e0f3f7c34eb01fbe28364a8459ba9a4729467924aa82152fca24b`），由维护者于 2027-01-02 加入，正文作为图 0 引用。该图不是从上述来源页面下载，不属于本页面的 5 张图示或 `IMG-009`。
  - <https://dshbook.penguin.ooo/assets/chapter14/14-1-01-agent-loop.svg> → `01-agent-loop.png`（3200×1000）
  - <https://dshbook.penguin.ooo/assets/chapter14/14-2-01-session-surface.svg> → `02-session-surface.png`（3200×1400）
  - <https://dshbook.penguin.ooo/assets/chapter14/14-3-01-tool-call-pipeline.svg> → `03-tool-call-pipeline.png`（3200×1280）
  - <https://dshbook.penguin.ooo/assets/chapter14/14-4-01-request-context.svg> → `04-request-context.png`（3040×1360）
  - <https://dshbook.penguin.ooo/assets/chapter14/14-4-02-history-compaction.svg> → `05-history-compaction.png`（3200×1300）
- 文字与示例引用：DSH-205 当前正文围绕 Harness 与 Agent Loop、turn 与 step、消息与会话日志、surface 与 `deriveMessages()`、工具调用与结果返回、请求上下文、token 估算、缓存命中率、spill/裁剪/摘要与 `/compact` 展开，内容整理自该页面并按教程结构重写；正文不单列来源。原“联网、视觉与 Office”章节的 3 张工具详情截图已从当前树移除，旧证据保留为历史资料。
- 许可状态：该页面与来源仓库未提供明确的再分发授权，未确认允许本项目在 MIT 许可下再分发这些图片与正文；已在项目内部发布阻塞记录中登记 `IMG-009`。相关图片与文字不在本项目 MIT 许可范围内。
- 图片画面：5 张图示均为白底矢量示意图，不含水印、账号、真实密钥或第三方品牌标志；转成 PNG 时未改写图中文字与结构。
- 当前树：DSH-205 包含上述 5 张来源页面图示与 1 张维护者提供的概览图；若后续确认授权、替换或移除页面图示，应同步章节、站点、证据与本节声明。

## 菜鸟教程 Python SDK 页面图片

- 来源页面：[菜鸟教程《DeepSeek Harness Python SDK 调用》](https://www.runoob.com/deepseek-harness/deepseek-harness-python-sdk.html)，版权归原作者或权利人所有；使用条款见[菜鸟教程免责声明](https://www.runoob.com/disclaimer)。
- 引用方式：DSH-105 当前保留并引用该页面的 2 张图片，保存于 `chapters/01-quick-start/05-dsh-python-sdk/images/`。正文不单列来源，出处、图片映射与许可信息统一记录于本声明。原图、本地文件名与处理方式对应如下：
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob_1787307872508.png> → `python-sdk-minimal-example.png`（原 PNG，未改写）
  - <https://www.runoob.com/wp-content/uploads/2026/08/runoob-20261025-1.svg> → `python-sdk-flow.png`（原 SVG 转为 PNG，输出 1720×860，未改写图中内容）
- 维护者提供的概览图：DSH-105 另引用 `chapters/01-quick-start/05-dsh-python-sdk/images/java2coffee-dsh-python-sdk.png`（1672×941，3,270,841 字节，SHA-256 `78f08a65df2d1d16b0ca8b9d6ff90a3ed8256d4ef6e845aeef61ebf095a97a93`），由维护者于 2026-12-30 加入。该图不是从上述来源页面下载，不属于该页面的 2 张图片或 `IMG-004`；图注已澄清 `final_response` 与会话日志的区别。
- 文字、表格与示例引用：DSH-105 当前正文的 SDK 用途、前置要求表、sdk-minimal 组合表、安装命令、最小示例、`DeepSeekHarness` 程序调用、session id 复用、`str_replace_editor` patch、会话日志上传与 `danger-full-access` 边界内容整理自该页面，并按固定 commit 的官方文档核对；正文不说明来源。页面中的 `working_directory` 工具在官方 v0.2.2-rc.3 升级指南中已标记移除，正文表格与常见问题按当前官方文档书写，流程图保留原图并在图注中说明该差异；页面提到 OpenAI 兼容代理的表述改为兼容代理，并在正文链接 DSH-407 的协议实测。
- 许可状态：该页免责声明只说明内容用于个人学习、研究或欣赏及其他非商业性、非盈利性用途，未确认允许本项目在 MIT 许可下再分发这些图片、表格与正文；已在项目内部发布阻塞记录中登记 `IMG-004`。相关图片与文字不在本项目 MIT 许可范围内。
- 当前树：DSH-105 包含上述 2 张来源页面图片、1 张维护者提供的概览图与相应文字、表格、代码示例；若后续确认授权、替换或移除页面图片，应同步章节、站点、证据与本节声明。

## DSH-401 截图中的第三方插件界面

- DSH-401 另含 1 张维护者提供的三层能力概览图 `java2coffee-dsh-dashboard.png`（1672×941，3,094,171 字节，SHA-256 `de3bff99bc0be949816468a6b352fccb9a4deb424c1a3591d98ecc3443ca2f62`，2027-01-01 加入）；它是能力概览，不是实机截图。
- DSH-401 另含维护者提供的 DSH Desktop 截图 7 张：1 张插件市场标注截图 `java2coffee-dsh-market.png`（3021×1758，686,319 字节，SHA-256 `c196f820ba42f9636fe53b86c880d6e3d2d015e28e70bbd6fcc11bb785c6966f`，2027-01-01 加入）与 6 张实操截图（图片理解 2 张、Agnes 出图 2 张、ego lite 安装与网页任务各 1 张，2027-01-02 加入）。这些截图由维护者在其 DSH Desktop 中实际使用后提供，用于展示操作过程，不是从第三方教程页面下载的图片；截图中的工作区名称、会话标题与费用数字仅反映该次界面，第三方插件界面、站点内容与商标归各自权利人所有。
- DSH-401 的 5 张界面截图由本项目在隔离的 DSH 0.4.0-rc.1 Web Profile 中实际运行并截取，不是从第三方教程页面下载的图片。截图包含 dshmarket `1.89.4`（MIT）、dsh-better-sidebar `0.37.0`（MIT）与 dsh-context `0.103.0`（Apache-2.0）的界面。
- 这些插件的源码不随教程分发；截图仅用于说明安装、文件预览、Git 与上下文观察等界面行为。Agnes 与 ego lite 的软件同样不随教程分发；步骤 5、6 只展示在 DSH 中的接入、生成或网页任务结果，其中出现的第三方站点内容归原站点与权利人所有。插件名称、图标与界面设计归各自作者所有，本项目不表示与插件作者存在官方合作或背书关系。
- 本节的 1 张架构图由 Archify 3.5.0 从本章原生 JSON 生成，不包含上述插件的品牌素材；新增的维护者提供截图不属于第三方教程页面图片，也未扩大 `IMG-001` 至 `IMG-004` 的范围。
- `SRC-039` 至 `SRC-041` 记录了三个插件的项目与 npm 元数据来源；`SRC-042` 与 `SRC-043` 记录了 Agnes 与 ego lite 的官方资料。它们用于技术依据、接入说明、验证边界与来源核对，未在教程中分发其软件或图片。

## GitHub Actions 依赖

工作流引用 GitHub 官方动作，不在仓库中复制其代码：

- [`actions/checkout@v4`](https://github.com/actions/checkout/tree/v4)：MIT License。
- [`actions/setup-python@v5`](https://github.com/actions/setup-python/tree/v5)：MIT License。

## 参考项目

[surfalytics/ClaudeCode101](https://github.com/surfalytics/ClaudeCode101) 仅作为教程组织方式与开源呈现的参考。本项目未复用其正文、代码、图片或品牌素材；DSH 技术内容来自官方来源与本项目实测。

## 检查范围

- 检查器与自动测试仅使用 Python 标准库，不引入第三方 Python 依赖。
- 本项目自行采集的正式截图来自实际运行的 DSH 核验版本（记录见各章证据）；自行采集的截图文件已移除 EXIF，启动 token 已脱敏。维护者提供的截图由维护者纳入教程，界面中可见的工作区名称、会话标题与金额仅是该次运行的展示。DSH-102 另含三张第三方安装页图片，DSH-103 含 6 张第三方桌面版页面图片与 5 张维护者提供的图片，DSH-104 含 8 张第三方模型配置页图片、1 张维护者提供的概览图及相应文字、表格，DSH-105 含 2 张第三方 Python SDK 页面图片、1 张维护者提供的概览图与相应文字、表格、代码示例，DSH-201 含 8 张第三方插件页面图片与相应正文，DSH-202 含 8 张第三方自动化任务页面图片与相应正文，DSH-203 含 2 张第三方多模态页面图示、1 张维护者提供的概览图与相应正文，DSH-204 含 3 张第三方运行模式页面截图与 2 张维护者图片及相应正文，DSH-205 含 5 张第三方 Harness 工作原理页面图示、1 张维护者提供的概览图与相应正文；DSH-401 含 1 张维护者提供的概览图、1 张维护者提供的 DSH Desktop 插件市场标注截图、6 张维护者提供的 DSH Desktop 实操截图、1 张 Archify 架构图与 5 张本项目自行采集的隔离 Web Profile 界面截图，截图中的第三方插件界面与站点内容许可见上节。出处与许可见上节。
- 如后续提交新增第三方内容，贡献者必须同时更新本声明并确认许可允许再分发。DSH-104 当前包含 8 张第三方模型配置页图片与相应文字、表格（`IMG-003`）；DSH-105 当前包含 2 张第三方 Python SDK 页面图片与相应文字、表格（`IMG-004`）；DSH-201 当前包含 8 张第三方插件页面图片与相应正文（`IMG-005`）；DSH-202 当前包含 8 张第三方自动化任务页面图片与相应正文（`IMG-006`）；DSH-203 当前包含 2 张第三方多模态页面图示与相应正文（`IMG-007`）；DSH-204 当前包含 3 张第三方运行模式页面截图与相应正文（`IMG-008`）；DSH-205 当前包含 5 张第三方 Harness 工作原理页面图示与相应正文（`IMG-009`），另含 1 张维护者提供的概览图。维护者概览图与截图另行标注，不扩大对应门禁的图片数量。
