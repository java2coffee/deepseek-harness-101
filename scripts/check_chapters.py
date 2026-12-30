#!/usr/bin/env python3
"""Check chapter structure, Markdown basics, completion metadata, navigation and secrets."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

from doccheck_common import (
    ALLOWED_STATUSES,
    DONE_STATUSES,
    MODULE_COUNTS,
    PLANNED,
    PROJECT_ROOT,
    classify_target,
    extract_links,
    find_secrets,
    get_status,
    get_task_id,
    heading_sections,
    is_template,
    iter_markdown,
    lint_markdown,
    mask_code,
    parse_roadmap,
    read_text,
    rel_posix,
    resolve_local,
    strip_html_comments,
)

REQUIRED_SECTIONS = (
    "学习目标",
    "核心内容",
    "技术图表",
    "本章小结",
    "参考资料",
    "章节导航",
)
OPTIONAL_SECTIONS = ("环境及版本说明", "实际案例")
PROCEDURE_HEADINGS = ("操作步骤", "技术原理")
PLACEHOLDER_RE = re.compile(
    r"(\{\{[^{}\n]+\}\}|\b(?:TODO|TBD|FIXME)\b|待补充|待编写|待制作|待核实|待完成|正文未编写|占位符|此处填写|请替换)"
)


def section_is_empty(value: str) -> bool:
    return not strip_html_comments(value).strip()


def find_link_to(section: str, root: Path, source: Path, wanted: Path) -> list[tuple[str, bool]]:
    """Return [(label, resolves_to_wanted)] for links in a navigation section."""
    found: list[tuple[str, bool]] = []
    for reference in extract_links(section):
        if reference.kind != "link":
            continue
        kind, _ = classify_target(reference.target)
        if kind != "local":
            continue
        target, _, problem = resolve_local(root, source, reference.target)
        if problem or target is None:
            continue
        matched = target.resolve() == wanted.resolve()
        found.append((reference.text, matched))
    return found


def check_completed_chapter(root: Path, readme: Path, row: dict[str, str], rows: list[dict[str, str]]) -> list[str]:
    errors: list[str] = []
    text = read_text(readme)
    location = rel_posix(readme, root)
    sections = heading_sections(text, 2)
    for required in REQUIRED_SECTIONS:
        if required not in sections:
            errors.append(f"{location}: 已完成章节缺少二级标题“{required}”")
        elif section_is_empty(sections[required]):
            errors.append(f"{location}: 章节“{required}”内容为空")
    for optional in OPTIONAL_SECTIONS:
        if optional in sections and section_is_empty(sections[optional]):
            errors.append(f"{location}: 章节“{optional}”内容为空")
    if not any(title.startswith(PROCEDURE_HEADINGS) for title in sections):
        errors.append(f"{location}: 已完成章节缺少“操作步骤”或“技术原理”章节")
    for title in sections:
        if title.startswith(PROCEDURE_HEADINGS) and section_is_empty(sections[title]):
            errors.append(f"{location}: 章节“{title}”内容为空")

    environment = sections.get("环境及版本说明")
    if environment:
        for label in ("适用 DSH 版本", "验证状态"):
            if label not in environment:
                errors.append(f"{location}: “环境及版本说明”缺少“{label}”记录")
    references = sections.get("参考资料", "")
    if references and not (
        "http://" in references
        or "https://" in references
        or "官方" in references
        or "commit" in references
    ):
        errors.append(f"{location}: 参考资料应包含可追溯的链接、官方资料或 commit")

    # Reject unresolved template markers in completed prose, ignoring code blocks.
    prose, _ = mask_code(text)
    prose = strip_html_comments(prose)
    placeholders = sorted({match.group(0) for match in PLACEHOLDER_RE.finditer(prose)})
    if placeholders:
        errors.append(f"{location}: 已完成章节仍含占位/未完成标记：{'、'.join(placeholders)}")

    # Navigation must point to real previous/next chapters and the project index.
    nav = sections.get("章节导航", "")
    index = next((i for i, item in enumerate(rows) if item["id"] == row["id"]), None)
    if index is not None:
        nav_links = extract_links(nav)
        prev_row = rows[index - 1] if index > 0 else None
        next_row = rows[index + 1] if index + 1 < len(rows) else None
        if prev_row:
            prev_readme = root / prev_row["path"] / "README.md"
            if not any(text_value and "上一篇" in text_value and matched for text_value, matched in find_link_to(nav, root, readme, prev_readme)):
                errors.append(f"{location}: 章节导航缺少指向上一篇 {prev_row['id']} 的链接")
        elif "上一篇" not in strip_html_comments(nav):
            errors.append(f"{location}: 首篇的章节导航需说明“上一篇”为空")
        if next_row:
            next_readme = root / next_row["path"] / "README.md"
            if not any(text_value and "下一篇" in text_value and matched for text_value, matched in find_link_to(nav, root, readme, next_readme)):
                errors.append(f"{location}: 章节导航缺少指向下一篇 {next_row['id']} 的链接")
        elif "下一篇" not in strip_html_comments(nav):
            errors.append(f"{location}: 末篇的章节导航需说明“下一篇”为空")
        if not any(text_value and "返回目录" in text_value and matched for text_value, matched in find_link_to(nav, root, readme, root / "README.md")):
            errors.append(f"{location}: 章节导航缺少指向项目目录（README.md）的“返回目录”链接")
        if not nav_links:
            errors.append(f"{location}: 章节导航没有可解析的 Markdown 链接")
    return errors


def run(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    rows, roadmap_errors = parse_roadmap(root)
    errors.extend(roadmap_errors)
    chapters_root = root / "chapters"
    if not chapters_root.is_dir():
        return errors + ["缺少 chapters/ 目录"]

    # Formal six-module structure and planned chapter completeness.
    actual_modules = {path.name for path in chapters_root.iterdir() if path.is_dir()}
    if actual_modules != set(MODULE_COUNTS):
        errors.append(f"chapters/ 模块目录应恰好为 {sorted(MODULE_COUNTS)}，实际 {sorted(actual_modules)}")
    for module, expected_count in MODULE_COUNTS.items():
        module_dir = chapters_root / module
        if not module_dir.is_dir():
            continue
        actual_chapter_dirs = sorted(path.name for path in module_dir.iterdir() if path.is_dir())
        expected_chapters = sorted(root.joinpath(row["path"]).name for row in rows if root.joinpath(row["path"]).parent == module_dir)
        if len(actual_chapter_dirs) != expected_count:
            errors.append(f"模块 {module} 应有 {expected_count} 个章节目录，实际 {len(actual_chapter_dirs)} 个")
        if actual_chapter_dirs != expected_chapters:
            errors.append(f"模块 {module} 章节目录与 ROADMAP 不一致")
        for path in module_dir.iterdir():
            if path.is_file() and path.name != ".gitkeep":
                errors.append(f"{rel_posix(path, root)}: 模块目录不应直接放置文件")

    planned_paths = {row["path"] for row in rows}
    actual_chapter_paths = {
        rel_posix(path, root)
        for path in chapters_root.glob("*/*")
        if path.is_dir()
    }
    for extra in sorted(actual_chapter_paths - planned_paths):
        errors.append(f"{extra}: 不在 ROADMAP 正式章节目录中")

    statuses: Counter[str] = Counter()
    for row in rows:
        chapter = root / row["path"]
        readme = chapter / "README.md"
        if not chapter.is_dir():
            errors.append(f"{row['id']}: 章节目录不存在（{row['path']}）")
            continue
        if not (chapter / "imges").is_dir():
            errors.append(f"{row['id']}: 缺少独立 imges/ 目录")
        if not readme.is_file():
            errors.append(f"{row['id']}: 缺少 README.md")
            continue
        try:
            text = read_text(readme)
        except UnicodeDecodeError:
            errors.append(f"{rel_posix(readme, root)}: 不是有效 UTF-8 文本")
            continue
        status = get_status(text)
        if status not in ALLOWED_STATUSES:
            errors.append(f"{rel_posix(readme, root)}: 文章状态缺失或不在允许值中（实际：{status or '未找到'}）")
            continue
        statuses[status] += 1
        if status != row["status"]:
            errors.append(f"{row['id']}: README 状态“{status}”与 ROADMAP 状态“{row['status']}”不一致")
        task_id = get_task_id(text)
        if task_id != row["id"]:
            errors.append(f"{rel_posix(readme, root)}: 任务编号应为 {row['id']}，实际 {task_id or '未找到'}")
        first_line = text.splitlines()[0] if text.splitlines() else ""
        if not first_line.startswith(f"# {row['id']} · "):
            errors.append(f"{rel_posix(readme, root)}: 首行应为“# {row['id']} · 标题”")

        has_examples = (chapter / "examples").is_dir()
        expected_examples = row["examples"] == "有"
        if has_examples != expected_examples:
            errors.append(f"{row['id']}: examples/ 目录与 ROADMAP（{row['examples']}）不一致")
        if status in DONE_STATUSES:
            errors.extend(check_completed_chapter(root, readme, row, rows))

    # Markdown basics on every active Markdown document (templates included).
    for markdown in iter_markdown(root):
        try:
            text = read_text(markdown)
        except UnicodeDecodeError:
            errors.append(f"{rel_posix(markdown, root)}: 不是有效 UTF-8 文本")
            continue
        problems = lint_markdown(text)
        for problem in problems:
            errors.append(f"{rel_posix(markdown, root)}: {problem}")
        if not is_template(markdown, root):
            prose, _ = mask_code(text)
            prose = strip_html_comments(prose)
            if "{{" in prose:
                errors.append(f"{rel_posix(markdown, root)}: 含未处理的模板标记 '{{{{...}}}}'")

    # Credentials must never be committed, including in templates/examples/scripts.
    errors.extend(find_secrets(root))

    run.counts = dict(statuses)  # type: ignore[attr-defined]
    run.total = len(rows)  # type: ignore[attr-defined]
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT, help="repository root")
    args = parser.parse_args()
    root = args.root.resolve()
    errors = run(root)
    if errors:
        print(f"[FAIL] check_chapters：发现 {len(errors)} 个章节、Markdown 或敏感信息问题")
        for error in errors:
            print(f"  - {error}")
        return 1
    counts = getattr(run, "counts", {})
    summary = "，".join(f"{key} {value}" for key, value in sorted(counts.items()))
    print(f"[PASS] check_chapters：{getattr(run, 'total', 0)} 篇文章状态与结构有效（{summary}）；Markdown 基础格式与敏感信息检查通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
