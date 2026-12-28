#!/usr/bin/env python3
"""Validate the DSH-403 weekly report fixtures.

No third-party test framework is required. With --recalculated, also verify
the workbook produced by DSH document_recalculate carries cached formula values.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from docx import Document
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
DOCX = ROOT / "weekly-report.docx"
XLSX = ROOT / "weekly-metrics.xlsx"
EXPECTED_IDS = ["T-101", "T-102", "T-103", "T-104", "T-105", "T-106", "T-107", "T-108"]
EXPECTED_HEADERS = ["编号", "任务", "负责人", "状态", "预估工时(h)", "实际工时(h)", "备注"]


def check_docx() -> None:
    document = Document(DOCX)
    text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    assert "项目周报" in text, "missing title"
    assert "本周完成 5 项任务" in text, "missing summary"
    assert "风险与阻塞" in text and "下周计划" in text, "missing report sections"
    table_text = "\n".join(
        cell.text for table in document.tables for row in table.rows for cell in row.cells
    )
    for task_id in EXPECTED_IDS:
        assert task_id in table_text, f"missing {task_id} in tables"
    assert len(document.tables) >= 3, "expected meta, completed and detail tables"
    detail = document.tables[-1]
    assert len(detail.rows) == 9, f"expected header plus 8 tasks, got {len(detail.rows)} rows"
    print(f"docx: {len(document.tables)} tables, detail rows {len(detail.rows)} - OK")


def check_xlsx(recalculated: Path | None) -> None:
    workbook = load_workbook(XLSX)
    assert workbook.sheetnames == ["Weekly"], workbook.sheetnames
    sheet = workbook["Weekly"]
    headers = [cell.value for cell in sheet[1]]
    assert headers == EXPECTED_HEADERS, headers
    ids = [sheet.cell(row=row, column=1).value for row in range(2, 10)]
    assert ids == EXPECTED_IDS, ids
    formulas = {
        "E11": "=SUM(E2:E9)",
        "F11": "=SUM(F2:F9)",
        "E12": '=COUNTIF(D2:D9,"Done")/COUNTA(D2:D9)',
        "E13": '=COUNTIF(D2:D9,"Blocked")',
        "E14": "=E11-F11",
    }
    for cell_ref, formula in formulas.items():
        assert sheet[cell_ref].value == formula, (cell_ref, sheet[cell_ref].value)
    cached = load_workbook(XLSX, data_only=True)["Weekly"]
    print("xlsx source cached values:", {ref: cached[ref].value for ref in formulas})

    if recalculated:
        recalculated_sheet = load_workbook(recalculated, data_only=True)["Weekly"]
        expected = {"E11": 35, "F11": 27, "E12": 0.625, "E13": 1, "E14": 8}
        actual = {ref: recalculated_sheet[ref].value for ref in expected}
        assert actual == expected, actual
        print("recalculated cached values:", actual)
    print("xlsx: headers, task rows and formulas - OK")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recalculated", type=Path, help="workbook produced by document_recalculate")
    args = parser.parse_args()
    check_docx()
    check_xlsx(args.recalculated)
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
