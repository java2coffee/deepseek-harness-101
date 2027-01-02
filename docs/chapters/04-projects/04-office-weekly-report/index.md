---
layout: tutorial
title: "DSH-404 · 项目四：用 Office 技能生成并校验项目周报"
description: "DeepSeek Harness 101 教程：项目四：用 Office 技能生成并校验项目周报"
---

# DSH-404 · 项目四：用 Office 技能生成并校验项目周报

> **文章状态：READY**  
> 任务编号：`DSH-404`｜所属模块：模块四 DSH 项目实战｜最后更新：2026-12-29  
> [项目首页](../../../) · [完整路线图](https://github.com/java2coffee/deepseek-harness-101/blob/main/ROADMAP.md)

周报的价值在于可核对：本周完成了什么、哪些数字来自哪里、哪些内容还没确认。本章的 Word 与 Excel 内容由 Python 脚本在 DSH 会话外生成；DSH 负责加载 `office` 技能、激活文档工具、渲染 Word 页面、重算 Excel 公式、把 DOCX 转成 PDF，并把这些输出复制到工作区。输入是教学数据，不是真实团队结论。

## 学习目标

读完本文后，你将能够：

- 将本地项目资料整理成可核对的周报输入，而不是让模型凭空编写进展。
- 会显式加载 `office` 技能，并理解 Word/Excel 内容、文档渲染与交付文件的关系。
- 使用 `document_render` 检查页面、表格与公式显示，用 `document_recalculate` 持久化公式结果。
- 区分源文件、临时转换结果与人工复核，不把示例周报或受控模型的文字当作真实团队结论。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | `0.4.0-rc.1`；官方标签 `dsh-v0.4.0-rc.1` 指向 commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` |
| 验证环境 | macOS 27.3.1 arm64；Node.js `v26.14.0`；Google Chrome `159.0.8154.113`；DSH Web UI 英文界面；全新隔离的 `DSH_HOME`、`DSH_AGENTS_HOME`、`HOME`、隔离工作区与临时 Documents；示例由 Python 3.12.8、`python-docx 1.2.0`、`openpyxl 3.1.5` 生成 |
| 验证状态 | **部分验证**：实际加载 `office` 技能并看到 `Tools Updated · 3 added`；渲染 DOCX 第 1 页（共 2 页）、渲染 `Weekly` 工作表、调用 `document_recalculate` 并校验缓存值、把 DOCX 转成 2 页 PDF 并用默认渲染器渲染。受控测试模型不执行推理，assistant 文字为脚本；渲染、重算、转换与 shell 复制由 DSH 实际完成。未验证 Microsoft Word/Excel 原生应用兼容性、其他 Office 格式、复杂公式、编辑操作或真实模型对版式的判断。 |
| 最后验证日期 | 2026-12-29 |

受控测试模型只调用 `skill`、`document_render`、`document_recalculate`、`document_convert` 与 `bash` 的预设序列；`Usage 0 tok` 是因为端点未返回 usage，不代表真实 token 消耗。示例生成脚本本次在 DSH 会话外实际运行，DSH 侧负责技能加载、渲染、重算、转换与复制；没有让脚本读取真实公司数据。

## 核心内容

### 输入先行：数据决定周报内容

示例的 `data/weekly.json` 定义了项目 `ledger-toolkit`、周期 `2026-W52`、负责人、生成日期、摘要、两条风险、三条下周计划与 8 条任务。每条任务有编号、标题、负责人、状态、预估工时、实际工时与备注。摘要与统计必须能从任务数据复核：8 条任务中 5 条 `Done`、2 条 `In Progress`、1 条 `Blocked`；预估工时合计 35 小时，实际工时合计 27 小时，完成率 5 / 8 = 62.5%，剩余 8 小时。

`scripts/build_weekly_report.py` 根据这份 JSON 生成两个文件：

- `weekly-report.docx`：2 页 Word 周报，含标题、元数据表、本周摘要、本周完成任务表、风险与阻塞、下周计划、全部任务明细和“示例数据”说明。
- `weekly-metrics.xlsx`：`Weekly` 工作表中 8 行任务、状态色块与 5 个公式，分别是预估合计、实际合计、完成率、阻塞数与剩余工时。

示例生成由本地 Python 脚本完成，仓库中也保留了生成物，因此 DSH 可以直接读取它们做渲染校验。这样做的原因是：周报数字必须有来源，不能让模型凭印象补进展；真实项目可以把脚本接到任务清单或仓库日志上，但本章不虚构这种接线。

### Office 技能：先加载，再出现工具

第一次请求的工具列表中没有 `document_render`、`document_convert` 或 `document_recalculate`。加载 `office` 技能后，Trajectory 显示 `Tools Updated · 3 added`，下一次模型请求才声明这三个工具。它们不是常驻工具，也不是技能本身在转换文档：技能提供说明，真正的渲染、转换与重算由 Office 套件执行。

Office 套件用 LibreOffice Kit 渲染 DOCX 与 XLSX，用 Poppler 或 LibreOffice 渲染 PDF。本次 `document_render` 的 `renderer` 字段记录实际后端：DOCX 与 XLSX 使用 `libreoffice`，PDF 在默认设置下也回退到 `libreoffice`。本安装没有 Poppler 可执行文件；主运行使用默认渲染顺序并回退到 LibreOffice 成功，另一次同一示例的隔离运行中显式要求 `renderer: "poppler"` 时工具报错 `pdfinfo was not found on PATH`。这不是文档损坏，而是本机渲染依赖的差异。

### 渲染、重算与转换各自解决什么问题

`document_render` 只把页面、幻灯片或工作表区域变成图片供模型查看，不往工作区写图片文件。本次 DOCX 结果为 2 页、144 DPI、1224×1584 px；XLSX 为 `Weekly` 工作表 A1:G14、1252×441 px。渲染图片作为附件进入工具结果，前提是模型路由声明支持图片输入；本示例的受控模型只确认收到图片，不进行视觉审阅。页面图通过工具结果附件预览查看；本版 Trajectory 的 Office 行按官方 `ui-tool` 说明只展开文本结果，两者不是同一条展示路径。

`document_recalculate` 用来重算工作簿公式，并把公式结果写回一个新的工作簿。示例 XLSX 由 openpyxl 写入公式，刚生成时用 `data_only=True` 读取 `E11`、`F11`、`E12`、`E13`、`E14` 都是 `None`。LibreOffice 渲染时会算出显示值，但文件没有保存缓存值；DSH 重算后返回 9484 字节的新工作簿，复制到 `out/weekly-metrics-recalculated.xlsx` 后，校验脚本读到 35、27、0.625、1、8，与任务数据一致。读取缓存值的程序应执行这一步，而不是只看渲染图。

`document_convert` 不修改输入，返回一个新的临时文件。本次 DOCX 转 PDF 返回 203305 字节、2 页；工具提示该临时文件可能在保留期后被清理、为释放空间被清理，或在会话结束时删除，因此必须立刻用 shell 复制到目标位置。转换结果位于 Office 套件的私有输出存储，不是工作区文件；本章用 `cp` 复制到 `out/`。

### 字体提示与版式判断

XLSX 渲染结果显示 `Fonts not installed and substituted: Calibri`。示例显式把单元格字体设为 Arial，但工作簿仍保留一个未被单元格使用的默认 Calibri 字体项；LibreOffice 报告并替换了它。重算后由 LibreOffice 保存的工作簿不再出现这条提示。字体替换可能改变列宽、换行与分页，因此渲染结果只能说明当前环境下的版式，不能保证与原生 Microsoft Excel 或 Word 完全一致。

## 操作步骤

### 前置条件

- 已完成 `DSH-402`，知道如何查看工具结果与生成真实证据；Office 技能会在本章首次加载。
- DSH 环境挂载了 `office` 技能、Office 套件与文档工具；用 Python 重新生成示例时，需要 `python-docx` 与 `openpyxl`。
- 使用隔离工作区，避免把教学周报写进真实项目目录。

### 步骤

1. 在 `examples/` 中重新生成或核对示例文件：

```bash
python3 -m pip install -r requirements.txt
python3 scripts/build_weekly_report.py
python3 scripts/validate_weekly_report.py
```

本次生成输出确认：DOCX 有 3 张表、任务明细 9 行（1 行表头 + 8 条任务）；XLSX 的 `Weekly` 表头与 8 条任务正确；源工作簿的 5 个公式单元格没有缓存值；校验脚本最后打印 `PASS`。

2. 在 DSH 会话中发送请求，实际内容为：

```text
请加载 office 技能，校验工作区中的项目周报：渲染 weekly-report.docx 第 1 页；
渲染 weekly-metrics.xlsx 的 Weekly 工作表；重算该工作簿并复制结果后再次渲染核对；
把 DOCX 转成 PDF 并复制后渲染第 1 页。最后报告产物与限制。
```

3. 观察 Trajectory 中 `skill {"name":"office"}` 后的 `Tools Updated · 3 added`，确认下一步请求出现三个文档工具。若工具未出现，检查技能是否真正加载成功，而不是直接改用系统 LibreOffice 命令。

4. 渲染 `weekly-report.docx` 的第 1 页。工具结果应包含页数、DPI、渲染后端与页面尺寸；点击结果图片可打开原始尺寸预览，逐项核对标题、摘要、任务表、风险与下周计划。本示例的 DOCX 有 2 页，第 1 页显示到全部任务明细的前几行。

5. 渲染 `Weekly` 工作表并查看区域；然后调用 `document_recalculate`，用 shell 把返回的临时文件复制到 `out/`，再次渲染重算后的文件，并执行缓存校验：

```bash
python3 scripts/validate_weekly_report.py --recalculated out/weekly-metrics-recalculated.xlsx
```

本次缓存校验输出为 `E11=35`、`F11=27`、`E12=0.625`、`E13=1`、`E14=8`。

6. 调用 `document_convert` 把 DOCX 转为 PDF，用 shell 复制到 `out/weekly-report.pdf`，再渲染 PDF 第 1 页。转换结果应包含字节数、页数与临时路径；渲染结果应确认页数仍为 2，第 1 页与 DOCX 内容一致。

### 常见失败与清理

- **Poppler 不可用**：另一次隔离运行中显式设置 `renderer: "poppler"` 因缺少 `pdfinfo` 失败；主运行省略该参数让 Office 套件按配置回退到 LibreOffice。不要在 DSH 外部偷偷改用系统 `soffice`，否则记录与渲染后端不一致。
- **字体替换提示**：`Fonts not installed and substituted` 不是渲染失败，但可能影响版式。检查源文件字体、渲染结果与目标交付环境；本示例的 Calibri 来自默认字体项，重算保存后消失。
- **临时文件未复制**：转换与重算返回的是临时文件路径，不是工作区文件。复制前先确认目标目录，复制后再用校验脚本或文件大小核对；不要假设临时文件会长期保留。
- **清理**：关闭 DSH 进程；若按本章方式使用受控测试模型，一并结束其进程。删除隔离工作副本与 `out/` 下的测试产物；本次没有创建 Git 提交或推送，临时副本中的基线提交仅为隔离准备。

## 技术原理

Office 技能是渐进加载的说明提供者，不直接注册工具。加载成功后，`tool-document` 监听技能结果并激活三个工具；模型路由还需声明图片输入，`document_render` 才能把渲染图片作为附件送进请求。`document_render` 的图片由 Office 套件在 Host 进程内生成，再保存到附件存储；页面图不是工作区文件。`document_convert` 与 `document_recalculate` 在私有输出存储中生成文件并返回临时路径，shell 复制受当前沙箱与审批约束。

渲染的保真度、字体与分页取决于 LibreOffice Kit，PDF 后端也可能与 LibreOffice 页面不同。因此本章把“渲染成功”定位为交付前检查的一部分：它验证当前环境能打开并显示所选页面，不证明数值、文案或版式在所有 Office 客户端中都正确。受控模型没有视觉判断能力，页面的内容判断仍需人工完成。

## 技术图表

![DSH 中渲染的周报第 1 页](images/01-weekly-report-page1.png)

*图 1：DSH 图片预览中的周报第 1 页：标题“项目周报”、周期与项目元数据表、本周摘要（本周完成 5 项、2 项进行中、1 项阻塞；27 小时 / 35 小时；剩余 8 小时）、本周完成任务表、风险与阻塞、下周计划，以及全部任务明细的开头。渲染由受控测试模型脚本触发；模型不执行推理。用量说明见环境表与正文，裁切不含状态栏。*

![重算后的 Weekly 工作表](images/02-metrics-weekly.png)

*图 2：DSH 图片预览中的 `Weekly` 工作表 A1:G14：8 条任务与状态色块，合计 35.0、27.0，完成率 62.5%，阻塞数 1，剩余工时 8.0。*

![document_recalculate 的工具结果](images/03-recalculate-result.png)

*图 3：`document_recalculate` 的工具详情抽屉（截图为 Chat 视图，`Trajectory` 页签未选中）。Result 说明工作簿重算为 9484 字节并提示立即用 shell 复制，`missingFonts` 为 `["Calibri"]`。*

![转换后的 PDF 第 1 页](images/04-pdf-page1.png)

*图 4：`out/weekly-report.pdf` 的图片预览第 1 页，页面显示标题、摘要、完成任务表、风险、下周计划与任务明细开头。*

![document_convert 的工具结果](images/05-convert-result.png)

*图 5：`document_convert` 的工具详情抽屉（截图为 Chat 视图，`Trajectory` 页签未选中）。Result 写明 `weekly-report.docx` 转为 `pdf`、203305 字节、2 页，并返回临时路径及立即用 shell 复制的提示。*

## 实际案例

本次隔离运行先由 Python 脚本生成 DOCX 与 XLSX，再用受控模型会话加载 `office` 技能。DSH 实际渲染了 DOCX 第 1 页、原始 XLSX 的 `Weekly` 工作表、重算后的 XLSX 和转换后的 PDF，并用 shell 把重算工作簿与 PDF 复制到 `out/`。校验脚本对重算结果的缓存值检查通过：预估合计 35、实际合计 27、完成率 62.5%、阻塞数 1、剩余工时 8；转换后的 PDF 为 2 页。

这个案例演示了 Office 交付链的四个可观察结果：技能激活后工具出现、DOCX 页面可渲染、工作簿公式可通过重算持久化、DOCX 可转为 PDF 并渲染。它没有验证原生 Microsoft Word/Excel 的显示一致性、复杂公式、图表或图片编辑，也没有验证真实模型是否能根据项目资料自行改写周报内容。示例数据均为教学模拟；周报本身也写明“不代表真实项目数据”。

公开渲染记录、缓存校验与隔离信息见 [dsh404 实测记录](../../../evidence/dsh404-office-weekly-report.txt)，生成脚本与校验命令见 [weekly-report 示例说明](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/04-office-weekly-report/examples/README.md)。

## 常见问题

### 渲染图里已经看到了合计数，为什么还要重算？

渲染时 LibreOffice 可以现算公式并显示结果，但 openpyxl 生成的源工作簿没有保存缓存值。下游程序、审阅者或只读缓存值的工具可能读不到这些数。`document_recalculate` 会生成带有刷新缓存的新工作簿；本次校验用 `data_only=True` 读取，源文件为 `None`，重算副本为期望数字。

### 为什么显式指定 Poppler 会失败？

DSH 的 Office 套件支持 Poppler 与 LibreOffice 两种 PDF 渲染后端，但本安装没有可执行的 Poppler 工具，显式指定时工具的报错指出找不到 `pdfinfo`。本章主运行省略 `renderer`，按默认顺序回退到 LibreOffice 并渲染成功；显式指定 Poppler 的失败记录来自另一次同一示例的隔离运行。若要固定使用 Poppler，需要先确保安装与配置可用，不能把失败归因于 PDF 文件本身。

## 本章小结

- 周报内容从结构化输入与生成脚本开始，避免让模型凭空补写进展。
- `office` 技能先加载、后激活三个文档工具；渲染、重算与转换由 Office 套件执行。
- `document_render` 用于检查当前环境的页面与区域显示；`document_recalculate` 用于把公式结果写入新工作簿；转换文件必须由 shell 复制到目标位置。
- 本次验证覆盖 DOCX/XLSX 渲染、公式缓存、DOCX→PDF 转换与 PDF 渲染；不覆盖原生 Office 兼容性、复杂公式或真实模型的内容生成。

## 参考资料

1. [Office 技能说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/skill/skill-office/README.zh.md)
2. [Document 工具说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/document/tool-document/README.zh.md)
3. [Office Kit 子系统说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/office-kit.zh.md)
4. [Office Kit 包说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/document/office-kit/README.zh.md)
5. [工具目录（中文）](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/tool-catalog.zh.md)
6. [工具 UI 说明](https://github.com/deepseek-ai/deepseek-harness/blob/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/client/ui-tool/README.zh.md)
7. [公开实测记录 dsh404](../../../evidence/dsh404-office-weekly-report.txt)
8. [本章可运行示例 weekly-report](https://github.com/java2coffee/deepseek-harness-101/blob/main/chapters/04-projects/04-office-weekly-report/examples/README.md)

## 章节导航

[← 上一篇：DSH-403 用 Agent Teams 完成跨模块重构](../03-team-refactor/) ｜ [返回目录](../../../) ｜ [下一篇：DSH-405 用 Schedule 搭建每日项目巡检 →](../05-scheduled-project-audit/)
