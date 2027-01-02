#!/usr/bin/env python3
"""Build the DSH-404 weekly report DOCX and metrics XLSX from weekly.json.

The generated files are teaching fixtures, not real project data. The XLSX
contains formulas without cached values; DSH's document_recalculate tool (or
LibreOffice/Excel on open) is needed to persist calculated results.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.writer.theme import theme_xml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "weekly.json"
DOCX = ROOT / "weekly-report.docx"
XLSX = ROOT / "weekly-metrics.xlsx"

LATIN_FONT = "Arial"
CJK_FONT = "Hiragino Sans GB"
NAVY = "1F4E79"
LIGHT_NAVY = "D9E2F3"
GRID = "BFBFBF"
STATUS_COLORS = {
    "Done": "2E7D32",
    "In Progress": "B26A00",
    "Blocked": "C62828",
}


def load_data() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


def set_style_font(style, size: float, bold: bool | None = None, color: str | None = None) -> None:
    style.font.name = LATIN_FONT
    style.element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), CJK_FONT)
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if color:
        style.font.color.rgb = RGBColor.from_string(color)


def style_run(run, size: float = 10.5, bold: bool = False, color: str | None = None) -> None:
    run.font.name = LATIN_FONT
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), CJK_FONT)
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def shade_cell(cell, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:color"), "auto")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def fill_cell(cell, text: str, size: float = 9, bold: bool = False,
              color: str | None = None, fill: str | None = None) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(0)
    run = paragraph.add_run(text)
    style_run(run, size=size, bold=bold, color=color)
    if fill:
        shade_cell(cell, fill)


def add_table(document, headers: list[str], rows: list[list[str]],
              widths: list[float], status_column: int | None = None):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        fill_cell(cell, header, size=9, bold=True, color="FFFFFF", fill=NAVY)
        cell.width = Cm(widths[index])
    for values in rows:
        cells = table.add_row().cells
        for index, value in enumerate(values):
            color = None
            if status_column is not None and index == status_column:
                color = STATUS_COLORS.get(str(value))
            fill_cell(cells[index], str(value), size=9, color=color)
            cells[index].width = Cm(widths[index])
    return table


def build_docx(data: dict) -> None:
    document = Document()
    section = document.sections[0]
    section.top_margin = Cm(1.7)
    section.bottom_margin = Cm(1.5)
    section.left_margin = Cm(1.9)
    section.right_margin = Cm(1.9)

    set_style_font(document.styles["Normal"], 10, color="262626")
    set_style_font(document.styles["Title"], 22, bold=True, color=NAVY)
    set_style_font(document.styles["Heading 1"], 12.5, bold=True, color=NAVY)
    for style_name in ("Normal", "Title", "Heading 1"):
        document.styles[style_name].paragraph_format.space_after = Pt(2)

    title = document.add_paragraph(style="Title")
    title_run = title.add_run("项目周报")
    style_run(title_run, size=22, bold=True, color=NAVY)
    subtitle = document.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(8)
    subtitle_run = subtitle.add_run(
        f"{data['week']} · {data['period']} · {data['project']}"
    )
    style_run(subtitle_run, size=10.5, color="595959")

    meta = document.add_table(rows=2, cols=4)
    meta.style = "Table Grid"
    meta.autofit = False
    meta_values = [
        ("项目", data["project"], "周期", data["week"]),
        ("负责人", data["owner"], "生成日期", data["generated"]),
    ]
    for row_index, values in enumerate(meta_values):
        for col_index, value in enumerate(values):
            cell = meta.rows[row_index].cells[col_index]
            bold = col_index % 2 == 0
            fill_cell(cell, str(value), size=9, bold=bold,
                      fill="F2F2F2" if bold else None)
            cell.width = Cm(3.2 if bold else 5.2)

    heading = document.add_paragraph(style="Heading 1")
    heading.add_run("一、本周摘要")
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(6)
    style_run(paragraph.add_run(data["summary"]), size=10.5)

    heading = document.add_paragraph(style="Heading 1")
    heading.add_run("二、本周完成任务")
    done = [task for task in data["tasks"] if task["status"] == "Done"]
    add_table(
        document,
        ["任务", "负责人", "实际工时(h)", "状态"],
        [[task["title"], task["owner"], f"{task['actual']:.1f}", task["status"]] for task in done],
        widths=[8.2, 2.4, 2.4, 2.6],
        status_column=3,
    )

    heading = document.add_paragraph(style="Heading 1")
    heading.add_run("三、风险与阻塞")
    for item in data["risks"]:
        paragraph = document.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.space_after = Pt(0)
        style_run(paragraph.add_run(item), size=10)

    heading = document.add_paragraph(style="Heading 1")
    heading.add_run("四、下周计划")
    for index, item in enumerate(data["next_week"], start=1):
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(0)
        style_run(paragraph.add_run(f"{index}. {item}"), size=10)

    heading = document.add_paragraph(style="Heading 1")
    heading.add_run("五、全部任务明细")
    add_table(
        document,
        ["编号", "任务", "负责人", "状态", "预估(h)", "实际(h)"],
        [[task["id"], task["title"], task["owner"], task["status"],
          f"{task['estimate']:.1f}", f"{task['actual']:.1f}"] for task in data["tasks"]],
        widths=[1.6, 7.2, 2.2, 2.6, 1.9, 1.9],
        status_column=3,
    )

    note = document.add_paragraph()
    note.paragraph_format.space_before = Pt(8)
    style_run(
        note.add_run("示例数据由 data/weekly.json 与 scripts/build_weekly_report.py 生成，不代表真实项目数据。"),
        size=8.5,
        color="808080",
    )
    document.save(DOCX)


def build_xlsx(data: dict) -> None:
    workbook = Workbook()
    # openpyxl normally writes Calibri as the default theme font. Keep the
    # workbook consistent with the explicit Arial cells; the unused Calibri
    # font record may still trigger a LibreOffice substitution notice.
    workbook._named_styles["Normal"].font = Font(name=LATIN_FONT, size=10)
    normal_font = workbook._named_styles["Normal"].font
    if normal_font in workbook._fonts:
        workbook._cell_styles[0].fontId = workbook._fonts.index(normal_font)
    workbook.loaded_theme = theme_xml.replace("Calibri", LATIN_FONT).encode()
    sheet = workbook.active
    sheet.title = "Weekly"
    headers = ["编号", "任务", "负责人", "状态", "预估工时(h)", "实际工时(h)", "备注"]
    sheet.append(headers)
    for task in data["tasks"]:
        sheet.append([task["id"], task["title"], task["owner"], task["status"],
                      task["estimate"], task["actual"], task["note"]])
    sheet["A11"] = "合计"
    sheet["E11"] = "=SUM(E2:E9)"
    sheet["F11"] = "=SUM(F2:F9)"
    sheet["A12"] = "完成率"
    sheet["E12"] = '=COUNTIF(D2:D9,"Done")/COUNTA(D2:D9)'
    sheet["A13"] = "阻塞数"
    sheet["E13"] = '=COUNTIF(D2:D9,"Blocked")'
    sheet["A14"] = "剩余工时(h)"
    sheet["E14"] = "=E11-F11"

    thin = Side(style="thin", color=GRID)
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_fill = PatternFill("solid", fgColor=NAVY)
    for cell in sheet[1]:
        cell.font = Font(name=LATIN_FONT, bold=True, color="FFFFFF", size=11)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    sheet.row_dimensions[1].height = 26

    status_fills = {
        "Done": ("C6EFCE", "006100"),
        "In Progress": ("FFEB9C", "9C6500"),
        "Blocked": ("FFC7CE", "9C0006"),
    }
    for row in sheet.iter_rows(min_row=2, max_row=9, min_col=1, max_col=7):
        for cell in row:
            cell.border = border
            cell.font = Font(name=LATIN_FONT, size=10)
            cell.alignment = Alignment(vertical="center", wrap_text=cell.column in (2, 7))
        status_cell = row[3]
        fill, color = status_fills[status_cell.value]
        status_cell.fill = PatternFill("solid", fgColor=fill)
        status_cell.font = Font(name=LATIN_FONT, size=10, bold=True, color=color)
        status_cell.alignment = Alignment(horizontal="center", vertical="center")

    for cell in sheet[10]:
        cell.font = Font(name=LATIN_FONT, size=10)
    for row in sheet.iter_rows(min_row=11, max_row=14, min_col=1, max_col=7):
        for cell in row:
            cell.border = border
            cell.font = Font(name=LATIN_FONT, size=10, bold=True)
            cell.fill = PatternFill("solid", fgColor=LIGHT_NAVY)
    sheet["E12"].number_format = "0.0%"
    sheet["E13"].number_format = "0"
    sheet["E14"].number_format = "0.0"
    sheet["E11"].number_format = "0.0"
    sheet["F11"].number_format = "0.0"
    for row in range(2, 10):
        sheet.cell(row=row, column=5).number_format = "0.0"
        sheet.cell(row=row, column=6).number_format = "0.0"

    widths = {"A": 8, "B": 34, "C": 10, "D": 13, "E": 13, "F": 13, "G": 22}
    for column, width in widths.items():
        sheet.column_dimensions[column].width = width
        sheet.column_dimensions[column].font = Font(name=LATIN_FONT, size=10)
    for row_index in range(1, 15):
        sheet.row_dimensions[row_index].font = Font(name=LATIN_FONT, size=10)
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = "A1:G9"
    sheet.sheet_view.showGridLines = False
    sheet.print_area = "A1:G14"
    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 1
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.oddFooter.center.text = "示例数据：每周项目指标，非真实项目"
    workbook.save(XLSX)


def main() -> int:
    data = load_data()
    build_docx(data)
    build_xlsx(data)
    print(f"wrote {DOCX.relative_to(ROOT)}")
    print(f"wrote {XLSX.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
