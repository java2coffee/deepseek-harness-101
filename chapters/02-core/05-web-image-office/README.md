# DSH-205 · 联网、视觉与 Office：网页检索、图像输入和文档处理

> **文章状态：规划完成，正文未编写**  
> 任务编号：`DSH-205`｜所属模块：模块二 DSH 核心功能｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 会用 `web_search`/`web_fetch` 获取并引用网页证据，区分搜索摘要与抓取到的原文。
- 知道图像输入依赖支持视觉的模型和可用附件通道，`read_image` 也不是所有路由都可用。
- 理解 `office` 技能何时加载、启用哪些文档工具，以及 Word、PowerPoint、Excel 的处理和校验差异。
- 对联网结果、截图解读和文档渲染结果都设置人工核对点，不把模型总结当作原始证据。

## 主要内容

1. 网页工具：`web_search` 返回来源，`web_fetch` 读取指定页面；根据 Web 提供方是否可用和网络策略执行，正文记录失败情形。
2. 引用与取证：保存最终来源 URL、访问日期和关键原文，避免仅引用模型摘要；禁止抓取的内容不绕过访问限制。
3. 图像输入：在模型设置中声明图片输入能力；`read_image` 需要附件存储与支持图像的模型路由，截图需先确认无敏感信息。
4. Office 技能：内置 `office` 技能提供文档指引，标准/PTC 等组合在加载后启用 `document_convert`、`document_recalculate` 和 `document_render`；服务不可用或格式不支持时如实记录限制。
5. 文档交付闭环：生成/编辑后把文件复制进工作区（需权限），渲染预览检查版式/公式结果，再说明输出格式、依赖和遗留问题。

## 前置条件

- 已完成 `DSH-103` 和 `DSH-105`，拥有支持图片的模型路由时可做视觉示例。
- 能访问示例网页，或准备可离线核验的本地资料；联网与抓取受网络配置和 `web_fetch` 规则约束。
- 使用标准模式或提供 Office 工具的组合；需要 Office 转换/渲染时确认对应服务可用。

## 实战案例

围绕一个小项目调研：用 `web_search`/`web_fetch` 查阅一项官方文档，再用一张已脱敏的真实界面截图说明当前问题，产出带 URL 和日期的技术备忘；随后加载 `office` 技能，把核对后的要点写成一份简短的 Word 文档，运行渲染预览并核对截图。每一步记录真实工具结果，缺失的模型视觉能力或 Office 渲染依赖不伪造。

## 技术依据

- `docs/tool-catalog.zh.md`：`web_search`、`web_fetch`、`read_image`、`document_convert`、`document_recalculate`、`document_render` 的使用条件。
- `docs/user/guide/providers.zh.md`：图片输入声明与模型路由拒绝规则。
- `@deepseek-ai/dsh-skill-office` README：`office` 技能、渐进加载、Python 环境与限制。
- `@deepseek-ai/dsh-web-app` README：标准/PTC 预设中的 Office 工具与宿主服务。

## 配图计划

> 当前均未制作。正文完成时至少落地三张真实配图到本章 `imges/`。

| 规划文件 | 内容与信息价值 | 采集方式 | 状态 |
| --- | --- | --- | --- |
| `imges/01-web-evidence.png` | 展示真实搜索/抓取结果与来源 URL，说明哪些是搜索命中、哪些是实际取回的原文 | 受控测试会话截图并标注 | 待制作 |
| `imges/02-image-input-result.png` | 展示向支持图像的模型提交脱敏截图后，DSH 对具体界面元素的识别与不确定性说明 | 真实附件输入与工具返回截图 | 待制作 |
| `imges/03-office-render-check.png` | 展示 `office` 技能生成的 Word 文档在 `document_render` 输出中的真实页面预览及版式问题 | 保存实际文档并渲染后截图 | 待制作 |

## 目录与代码示例

- `README.md`：本规划文档；正文待编写。
- `imges/`：当前仅含 `.gitkeep`，没有正式图片。
- 不设置独立 `examples/`：本章按官方文档做工具组合演示；所用输入数据与最终文档在正文中说明，不预置伪造结果。
