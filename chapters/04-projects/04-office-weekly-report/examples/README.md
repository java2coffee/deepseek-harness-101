# 项目周报示例（DSH-404）

这个示例提供一份可重复生成的 Office 项目周报：`data/weekly.json` 描述 8 条任务，`scripts/build_weekly_report.py` 生成 `weekly-report.docx` 与 `weekly-metrics.xlsx`。数据、日期与数字均为教学示例，不代表真实项目。

仓库中已保存生成物，因此可以直接让 DSH 加载 `office` 技能后渲染、重算和转换；也可以先重新运行脚本再验证。

## 文件

| 路径 | 作用 |
| --- | --- |
| `data/weekly.json` | 项目、周期、负责人、摘要、风险、下周计划与 8 条任务 |
| `scripts/build_weekly_report.py` | 用 python-docx 与 openpyxl 生成 DOCX 与 XLSX |
| `scripts/validate_weekly_report.py` | 无第三方测试框架的校验脚本，核对文档结构、公式与重算缓存 |
| `weekly-report.docx` | 2 页周报：摘要、本周完成、风险与阻塞、下周计划、全部任务明细 |
| `weekly-metrics.xlsx` | `Weekly` 工作表：任务行、状态、工时与公式；公式没有预置缓存值 |

## 依赖与生成

使用 Python 3.10 及以上，安装 [`requirements.txt`](requirements.txt) 中的两个库：

```bash
python3 -m pip install -r requirements.txt
python3 scripts/build_weekly_report.py
python3 scripts/validate_weekly_report.py
```

本章验证环境为 Python 3.12.8，`python-docx 1.2.0`，`openpyxl 3.1.5`。实际生成输出：

```text
wrote weekly-report.docx
wrote weekly-metrics.xlsx
docx: 3 tables, detail rows 9 - OK
xlsx source cached values: {'E11': None, 'F11': None, 'E12': None, 'E13': None, 'E14': None}
xlsx: headers, task rows and formulas - OK
PASS
```

`detail rows 9` 包含 1 行表头与 8 条任务。

`weekly-metrics.xlsx` 的 `E11:F11`、`E12`、`E13`、`E14` 分别保存合计、完成率、阻塞数与剩余工时公式。openpyxl 写入公式时不会写缓存结果，脚本刚生成的工作簿用 `data_only=True` 读取这些单元格会得到 `None`。渲染或打开时 LibreOffice、Excel 可以重新计算显示，但需要把结果写回文件时，应使用 DSH 的 `document_recalculate`，或由表格软件保存。

## 在 DSH 中校验

在 DSH 会话中加载 Office 技能，从下一步起即可看到 `document_render`、`document_convert` 与 `document_recalculate`。本章实际执行的核心请求是：

```text
请加载 office 技能，校验工作区中的项目周报：渲染 weekly-report.docx 第 1 页；
渲染 weekly-metrics.xlsx 的 Weekly 工作表；重算该工作簿并复制结果后再次渲染核对；
把 DOCX 转成 PDF 并复制后渲染第 1 页。最后报告产物与限制。
```

实际观察（DSH `0.4.0-rc.1`，受控测试模型不执行推理）：

- `document_render` 渲染 `weekly-report.docx` 第 1 页：`2 in the document`、144 DPI、`libreoffice`、页面 `1224x1584 px`。
- `document_render` 渲染 `weekly-metrics.xlsx` 的 `Weekly` 工作表 `A1:G14`：`libreoffice`，并报告缺失字体 `Calibri`；该字体来自工作簿中默认但未被单元格使用的字体项，显式单元格使用 Arial。
- `document_recalculate` 生成 9484 字节的重算工作簿，把临时路径返回给模型；用 shell 复制到 `out/weekly-metrics-recalculated.xlsx` 后，脚本校验缓存值为 `E11=35`、`F11=27`、`E12=0.625`、`E13=1`、`E14=8`。
- `document_convert` 把 DOCX 转成 `pdf`（203305 字节、2 页）；复制到 `out/weekly-report.pdf` 后，按默认渲染器可渲染第 1 页。该安装没有 Poppler 可执行文件，显式指定 `renderer: "poppler"` 会报错，默认设置回退到 LibreOffice。
- 重算后由 LibreOffice 保存的 `out/weekly-metrics-recalculated.xlsx` 不再报告缺失 `Calibri`。

复制重算结果后的缓存校验命令：

```bash
python3 scripts/validate_weekly_report.py --recalculated out/weekly-metrics-recalculated.xlsx
```

## 限制

- 周报是教学夹具：没有真实项目数据、真实人员、真实排期或真实工时汇总。
- DOCX 使用 `Arial` 与 `Hiragino Sans GB`；缺少这些字体的渲染环境会发生字体替换，分页与版式可能不同。
- 公式完成率 `E12` 以状态文本 `Done` 计数，依赖 `data/weekly.json` 中的状态取值。
- 示例不创建 Git 提交或推送；`out/` 是 DSH 运行时的产物目录，不属于起始示例。
