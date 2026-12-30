# 第三方组件与许可证声明

本文件记录仓库中出现的第三方内容、组件及其许可信息。**它不是本项目的许可证**；本项目采用 MIT License，范围见 [README.md](README.md#开源许可证) 与 [LICENSE](LICENSE)。本项目的许可证不改变第三方组件原有的许可、署名或商标要求。

## Archify 与生成图表

- 组件：Archify `3.5.0`，固定 commit [`4bf3d33a43a7f95e8c0af6c6194eafda4fcc8c87`](https://github.com/tt-a1i/archify/tree/4bf3d33a43a7f95e8c0af6c6194eafda4fcc8c87)。
- 许可：Apache License 2.0，保留历史 MIT 授权与第三方声明。版权归 `tt-a1i (Archify)`、`Cocoon AI` 及相应作者所有。
- 使用方式：DSH-101 的两张图表由 Archify 3.5.0 生成；仓库保留其原生 JSON、交互 HTML 与最终 SVG。Archify CLI/Skill 本体不纳入首版公开文件；生成物内嵌 Archify 运行时代码与模板。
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

## 菜鸟教程页面与图片

- 来源：[菜鸟教程《DeepSeek Harness 简介》](https://www.runoob.com/deepseek-harness/deepseek-harness-intro.html)（访问日期 2026-12-30）；[菜鸟教程免责声明](https://www.runoob.com/disclaimer)。
- 使用方式：DSH-101 采用该页“模型 + Harness”的概念框架，并将以下三张教程图片转换为 PNG 保存在 `chapters/01-quick-start/01-what-is-dsh/imges/`：
  - `runoob-harness-cover.png`（原 `dsh-1-1.webp`，1080×432）；
  - `runoob-web-modes.png`（原 `dsh-7.webp`，1080×606）；
  - `runoob-cordis-architecture.png`（原 `cordis-arch-fixed.svg`，渲染为 1560×860）。
- 原始地址：<https://www.runoob.com/wp-content/uploads/2026/08/dsh-1-1.webp>、<https://www.runoob.com/wp-content/uploads/2026/08/cordis-arch-fixed.svg>、<https://www.runoob.com/wp-content/uploads/2026/08/dsh-7.webp>。
- 权利说明：菜鸟教程免责声明称其内容来源于网络，供个人学习、研究或欣赏及其他非商业性/非盈利性用途，并提示遵守著作权法。上述图片的版权归原作者/权利人所有；本项目未取得额外授权，也未将其重新许可为 MIT。图中其他产品名称与标识归各自权利人所有，不表示合作或背书。
- 发布前事项：维护者需要确认来源页面条款是否允许这些图片在公开仓库中再分发；如不允许，应替换为可再分发素材或移除图片。

## GitHub Actions 依赖

工作流引用 GitHub 官方动作，不在仓库中复制其代码：

- [`actions/checkout@v4`](https://github.com/actions/checkout/tree/v4)：MIT License。
- [`actions/setup-python@v5`](https://github.com/actions/setup-python/tree/v5)：MIT License。

## 参考项目

[surfalytics/ClaudeCode101](https://github.com/surfalytics/ClaudeCode101) 仅作为教程组织方式与开源呈现的参考。本项目未复用其正文、代码、图片或品牌素材；DSH 技术内容来自官方来源与本项目实测。

## 检查范围

- 检查器与自动测试仅使用 Python 标准库，不引入第三方 Python 依赖。
- 正式截图来自实际运行的 DSH 0.4.0-rc.1；截图文件不含 EXIF 或个人数据；启动 token 已脱敏。
- 如后续提交新增第三方内容，贡献者必须同时更新本声明并确认许可允许再分发。
