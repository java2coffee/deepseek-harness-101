"""Fixture-based tests for the docs quality tools (stdlib unittest only)."""

from __future__ import annotations

import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SCRIPTS_DIR.parent
sys.path.insert(0, str(SCRIPTS_DIR))

import check_all  # noqa: E402
import check_chapters  # noqa: E402
import check_images  # noqa: E402
import check_links  # noqa: E402
from doccheck_common import (  # noqa: E402
    COMPLETE,
    PLANNED,
    READY,
    find_secrets,
    parse_roadmap,
)

ROWS, ROADMAP_ERRORS = parse_roadmap(REPO_ROOT)


def make_png() -> bytes:
    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    raw = b"\x00\xff\x00\x00"  # one RGB pixel
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


PNG = make_png()
SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect width="10" height="10" fill="#2563EB"/></svg>\n'


def write_roadmap(
    root: Path,
    complete_ids: set[str] | None = None,
    ready_ids: set[str] | None = None,
) -> None:
    complete_ids = complete_ids or set()
    ready_ids = ready_ids or set()
    lines = [
        "# ROADMAP",
        "",
        "| 编号 | 模块 | 文章 | 英文目录 | 前置章节 | 图片计划 | examples | 状态 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in ROWS:
        if row["id"] in ready_ids:
            status = READY
        elif row["id"] in complete_ids:
            status = COMPLETE
        else:
            status = PLANNED
        lines.append(
            f"| {row['id']} | {row['module']} | 测试章节 | `{row['path']}` | 无 | 2 | {row['examples']} | {status} |"
        )
    (root / "ROADMAP.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_planned_readme(path: Path, task_id: str) -> None:
    path.write_text(
        f"# {task_id} · 计划章节\n\n"
        "> **文章状态：规划完成，正文未编写**  \n"
        f"> 任务编号：`{task_id}`｜所属模块：测试\n",
        encoding="utf-8",
    )


def make_fixture(root: Path) -> None:
    (root / "README.md").write_text("# 测试项目\n\n根目录。\n", encoding="utf-8")
    for row in ROWS:
        chapter = root / row["path"]
        (chapter / "images").mkdir(parents=True)
        (chapter / "images" / ".gitkeep").write_text("", encoding="utf-8")
        if row["examples"] == "有":
            (chapter / "examples").mkdir()
            (chapter / "examples" / ".gitkeep").write_text("", encoding="utf-8")
        write_planned_readme(chapter / "README.md", row["id"])
    write_roadmap(root)


def complete_chapter(
    root: Path,
    index: int = 0,
    *,
    second_image: bool = True,
    with_source: bool = True,
    status: str = COMPLETE,
) -> Path:
    if status not in {COMPLETE, READY}:
        raise ValueError(f"unsupported fixture status: {status}")
    row = ROWS[index]
    chapter = root / row["path"]
    images = chapter / "images"
    archify = images / "archify"
    archify.mkdir(exist_ok=True)
    (images / "diagram.svg").write_text(SVG, encoding="utf-8")
    (images / "shot.png").write_bytes(PNG)
    if with_source:
        source = {
            "schema_version": 1,
            "diagram_type": "architecture",
            "meta": {"title": "测试架构", "output": "images/archify/diagram.html"},
            "layout": {"mode": "grid"},
            "components": [],
        }
        (archify / "diagram.json").write_text(json.dumps(source, ensure_ascii=False), encoding="utf-8")
        (archify / "diagram.html").write_text(
            "<!doctype html><html><body>Archify test artifact</body></html>\n",
            encoding="utf-8",
        )
    prev_row = ROWS[index - 1] if index > 0 else None
    next_row = ROWS[index + 1] if index + 1 < len(ROWS) else None
    if prev_row:
        prev_rel = os.path.relpath(root / prev_row["path"] / "README.md", chapter).replace(os.sep, "/")
        prev_nav = f"[← 上一篇]({prev_rel})"
    else:
        prev_nav = "上一篇：无"
    if next_row:
        next_rel = os.path.relpath(root / next_row["path"] / "README.md", chapter).replace(os.sep, "/")
        next_nav = f"[下一篇 →]({next_rel})"
    else:
        next_nav = "下一篇：无"
    second = "![真实截图](images/shot.png)\n" if second_image else ""
    text = f"""# {row['id']} · 完整章节测试样例

> **文章状态：{status}**  
> 任务编号：`{row['id']}`｜所属模块：测试｜最后更新：2026-12-28  
> [项目首页](../../../README.md) · [完整路线图](../../../ROADMAP.md)

## 学习目标

- 验证完整章节可以通过文档检查。

## 环境及版本说明

| 项目 | 本文验证值 |
| --- | --- |
| 适用 DSH 版本 | 0.4.0-rc.1 |
| 验证环境 | 自动化测试夹具 |
| 验证状态 | 已验证（仅夹具） |
| 最后验证日期 | 2026-12-28 |

## 核心内容

这是用于自动化检查的隔离夹具，不代表真实教程结论。

## 操作步骤

1. 在一次性目录中执行夹具步骤。
2. 检查输出。

## 技术图表

![架构示意](images/diagram.svg)
{second}
## 实际案例

夹具输入与输出均位于临时目录。

## 本章小结

完整章节测试夹具。

## 参考资料

- [官方资料示例](https://example.test/reference)

## 章节导航

{prev_nav} ｜ [返回目录](../../../README.md) ｜ {next_nav}
"""
    (chapter / "README.md").write_text(text, encoding="utf-8")
    write_roadmap(
        root,
        complete_ids={row["id"]} if status == COMPLETE else set(),
        ready_ids={row["id"]} if status == READY else set(),
    )
    return chapter


def add_project_archify_assets(
    root: Path,
    *,
    with_html: bool = True,
    with_final_image: bool = True,
    output: str = "assets/archify/diagram.html",
) -> None:
    assets = root / "assets"
    archive = assets / "archify"
    archive.mkdir(parents=True, exist_ok=True)
    source = {
        "schema_version": 1,
        "diagram_type": "architecture",
        "meta": {"title": "测试项目级架构", "output": output},
        "layout": {"mode": "grid"},
        "components": [],
    }
    (archive / "diagram.json").write_text(json.dumps(source, ensure_ascii=False), encoding="utf-8")
    if with_html:
        (archive / "diagram.html").write_text(
            "<!doctype html><html><body>Archify test artifact</body></html>\n",
            encoding="utf-8",
        )
    if with_final_image:
        (assets / "diagram.svg").write_text(SVG, encoding="utf-8")
        readme = root / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8") + "\n![项目级图表](assets/diagram.svg)\n",
            encoding="utf-8",
        )


class CheckFixtureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        make_fixture(self.root)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_real_repository_passes(self) -> None:
        self.assertEqual(ROADMAP_ERRORS, [])
        self.assertEqual(check_chapters.run(REPO_ROOT), [])
        self.assertEqual(check_images.run(REPO_ROOT), [])
        self.assertEqual(check_links.run(REPO_ROOT), [])

    def test_planned_chapters_can_be_empty_and_pass(self) -> None:
        self.assertEqual(check_chapters.run(self.root), [])
        self.assertEqual(check_images.run(self.root), [])
        self.assertEqual(check_links.run(self.root), [])
        # No images or Archify sources exist yet; this must not be treated as a failure.
        self.assertEqual(list((self.root / ROWS[0]["path"] / "images").glob("*.png")), [])

    def test_completed_chapter_with_valid_images_sources_and_nav_passes(self) -> None:
        complete_chapter(self.root)
        self.assertEqual(check_chapters.run(self.root), [])
        self.assertEqual(check_images.run(self.root), [])
        self.assertEqual(check_links.run(self.root), [])

    def test_ready_chapter_passes_completion_gates(self) -> None:
        complete_chapter(self.root, status=READY)
        self.assertEqual(check_chapters.run(self.root), [])
        self.assertEqual(check_images.run(self.root), [])
        self.assertEqual(check_links.run(self.root), [])

    def test_ready_chapter_is_not_exempt_from_completion_gates(self) -> None:
        chapter = complete_chapter(self.root, second_image=False, status=READY)
        image_errors = check_images.run(self.root)
        self.assertTrue(any("至少需要 2 张有效图片" in error for error in image_errors))
        readme = chapter / "README.md"
        text = readme.read_text(encoding="utf-8")
        readme.write_text(
            text.replace("## 本章小结\n\n完整章节测试夹具。\n", ""),
            encoding="utf-8",
        )
        chapter_errors = check_chapters.run(self.root)
        self.assertTrue(any("本章小结" in error for error in chapter_errors))

    def test_completed_chapter_can_omit_optional_environment_section(self) -> None:
        chapter = complete_chapter(self.root)
        readme = chapter / "README.md"
        text = readme.read_text(encoding="utf-8")
        start = text.index("## 环境及版本说明")
        end = text.index("## 核心内容")
        updated = text[:start] + text[end:]
        self.assertNotEqual(updated, text)
        readme.write_text(updated, encoding="utf-8")
        self.assertEqual(check_chapters.run(self.root), [])

    def test_present_environment_section_requires_version_and_status(self) -> None:
        chapter = complete_chapter(self.root)
        readme = chapter / "README.md"
        text = readme.read_text(encoding="utf-8")
        updated = text.replace("| 适用 DSH 版本 | 0.4.0-rc.1 |\n", "").replace("| 验证状态 | 已验证（仅夹具） |\n", "")
        self.assertNotEqual(updated, text)
        readme.write_text(updated, encoding="utf-8")
        errors = check_chapters.run(self.root)
        self.assertTrue(any("适用 DSH 版本" in error for error in errors))
        self.assertTrue(any("验证状态" in error for error in errors))

    def test_completed_chapter_can_omit_optional_case_section(self) -> None:
        chapter = complete_chapter(self.root)
        readme = chapter / "README.md"
        text = readme.read_text(encoding="utf-8")
        updated = text.replace("## 实际案例\n\n夹具输入与输出均位于临时目录。\n\n", "")
        self.assertNotEqual(updated, text)
        readme.write_text(updated, encoding="utf-8")
        self.assertEqual(check_chapters.run(self.root), [])

    def test_completed_chapter_can_omit_optional_reference_section(self) -> None:
        chapter = complete_chapter(self.root)
        readme = chapter / "README.md"
        text = readme.read_text(encoding="utf-8")
        updated = text.replace(
            "## 参考资料\n\n- [官方资料示例](https://example.test/reference)\n\n",
            "",
        )
        self.assertNotEqual(updated, text)
        readme.write_text(updated, encoding="utf-8")
        self.assertEqual(check_chapters.run(self.root), [])

    def test_empty_optional_case_section_is_rejected(self) -> None:
        chapter = complete_chapter(self.root)
        readme = chapter / "README.md"
        text = readme.read_text(encoding="utf-8")
        updated = text.replace("夹具输入与输出均位于临时目录。", "")
        self.assertNotEqual(updated, text)
        readme.write_text(updated, encoding="utf-8")
        errors = check_chapters.run(self.root)
        self.assertTrue(any("实际案例" in error and "内容为空" in error for error in errors))

    def test_missing_chapter_directory_and_readme_are_reported(self) -> None:
        chapter = self.root / ROWS[0]["path"]
        (chapter / "README.md").unlink()
        errors = check_chapters.run(self.root)
        self.assertTrue(any("缺少 README.md" in error for error in errors))
        (chapter / "images").rename(chapter / "imges")
        (chapter / "README.md").write_text("# DSH-101 · 计划章节\n\n> **文章状态：规划完成，正文未编写**  \n> 任务编号：`DSH-101`｜所属模块：测试\n", encoding="utf-8")
        errors = check_chapters.run(self.root) + check_images.run(self.root)
        self.assertTrue(any("缺少独立 images" in error for error in errors))
        self.assertTrue(any("错误拼写目录 imges" in error for error in errors))

    def test_completed_chapter_requires_sections_and_no_placeholders(self) -> None:
        chapter = complete_chapter(self.root)
        readme = chapter / "README.md"
        original = readme.read_text(encoding="utf-8")
        readme.write_text(original.replace("## 本章小结\n\n完整章节测试夹具。\n", ""), encoding="utf-8")
        errors = check_chapters.run(self.root)
        self.assertTrue(any("本章小结" in error for error in errors))
        readme.write_text(original.replace("夹具输入与输出均位于临时目录。", "夹具输入与输出均位于临时目录。\n\n待补充"), encoding="utf-8")
        errors = check_chapters.run(self.root)
        self.assertTrue(any("占位" in error for error in errors))

    def test_completed_chapter_navigation_must_point_to_neighbors(self) -> None:
        chapter = complete_chapter(self.root)
        readme = chapter / "README.md"
        text = readme.read_text(encoding="utf-8")
        readme.write_text(text.replace("../02-install-and-launch/README.md", "%s" % os.path.relpath(self.root / "README.md", chapter).replace(os.sep, "/")), encoding="utf-8")
        errors = check_chapters.run(self.root)
        self.assertTrue(any("下一篇" in error for error in errors))

    def test_chapter_and_roadmap_status_must_match(self) -> None:
        complete_chapter(self.root)
        readme = self.root / ROWS[0]["path"] / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8").replace("**文章状态：已完成**", "**文章状态：待复核**"),
            encoding="utf-8",
        )
        errors = check_chapters.run(self.root)
        self.assertTrue(any("ROADMAP 状态" in error for error in errors))

    def test_completed_chapter_requires_two_valid_distinct_images(self) -> None:
        complete_chapter(self.root, second_image=False)
        errors = check_images.run(self.root)
        self.assertTrue(any("至少需要 2 张有效图片" in error for error in errors))
        (self.root / ROWS[0]["path"] / "images" / "shot.png").write_bytes(b"not a png")
        simple = '<svg xmlns="http://www.w3.org/2000/svg"><rect></svg>'
        (self.root / ROWS[0]["path"] / "images" / "diagram.svg").write_text(simple, encoding="utf-8")
        errors = check_images.run(self.root)
        self.assertTrue(any("PNG 签名" in error for error in errors))
        self.assertTrue(any("SVG XML 解析失败" in error for error in errors))

    def test_image_outside_chapter_images_is_rejected(self) -> None:
        chapter = complete_chapter(self.root)
        shot = chapter / "images" / "shot.png"
        moved = chapter / "shot.png"
        shot.rename(moved)
        readme = chapter / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8").replace("images/shot.png", "shot.png"), encoding="utf-8")
        self.assertTrue(any("不在本章 images" in error for error in check_images.run(self.root)))

    def test_archify_source_and_html_are_required(self) -> None:
        chapter = complete_chapter(self.root)
        (chapter / "images" / "archify" / "diagram.json").unlink()
        (chapter / "images" / "archify" / "diagram.html").unlink()
        errors = check_images.run(self.root)
        self.assertTrue(any("缺少 Archify 源文件" in error for error in errors))
        self.assertTrue(any("缺少 Archify HTML" in error for error in errors))

    def test_archify_source_requires_supported_type_and_output_target(self) -> None:
        chapter = complete_chapter(self.root)
        source_path = chapter / "images" / "archify" / "diagram.json"
        source = json.loads(source_path.read_text(encoding="utf-8"))
        source["meta"]["output"] = "elsewhere.html"
        source["diagram_type"] = "not-a-diagram"
        source_path.write_text(json.dumps(source, ensure_ascii=False), encoding="utf-8")
        errors = check_images.run(self.root)
        self.assertTrue(any("diagram_type" in error for error in errors))
        self.assertTrue(any("meta.output" in error for error in errors))

    def test_archify_accepts_branded_final_image(self) -> None:
        chapter = complete_chapter(self.root)
        (chapter / "images" / "diagram.svg").unlink()
        (chapter / "images" / "java2coffee-diagram.png").write_bytes(PNG)
        readme = chapter / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8").replace("images/diagram.svg", "images/java2coffee-diagram.png"),
            encoding="utf-8",
        )
        self.assertEqual(check_images.run(self.root), [])

    def test_archify_accepts_branded_final_svg(self) -> None:
        chapter = complete_chapter(self.root)
        (chapter / "images" / "diagram.svg").rename(chapter / "images" / "java2coffee-diagram.svg")
        readme = chapter / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8").replace("images/diagram.svg", "images/java2coffee-diagram.svg"),
            encoding="utf-8",
        )
        self.assertEqual(check_images.run(self.root), [])

    def test_archify_rejects_unrecognized_final_image_prefix(self) -> None:
        chapter = complete_chapter(self.root)
        (chapter / "images" / "diagram.svg").unlink()
        (chapter / "images" / "other-diagram.png").write_bytes(PNG)
        readme = chapter / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8").replace("images/diagram.svg", "images/other-diagram.png"),
            encoding="utf-8",
        )
        errors = check_images.run(self.root)
        self.assertTrue(any("缺少对应的最终图片" in error for error in errors))

    def test_project_archify_assets_are_paired(self) -> None:
        add_project_archify_assets(self.root)
        self.assertEqual(check_images.run(self.root), [])

    def test_project_archify_assets_require_html_and_final_image(self) -> None:
        add_project_archify_assets(self.root, with_html=False)
        (self.root / "assets" / "diagram.svg").unlink()
        errors = check_images.run(self.root)
        self.assertTrue(any("缺少对应的 Archify HTML" in error for error in errors))
        self.assertTrue(any("缺少对应的最终图片" in error for error in errors))

    def test_project_archify_source_requires_output_target(self) -> None:
        add_project_archify_assets(self.root, output="elsewhere.html")
        errors = check_images.run(self.root)
        self.assertTrue(any("meta.output" in error for error in errors))

    def test_broken_local_link_and_anchor_are_reported(self) -> None:
        good = self.root / "valid-links.md"
        good.write_text("# 链接测试\n\n## 中文标题\n\n[跳转](#中文标题)\n", encoding="utf-8")
        self.assertEqual(check_links.run(self.root), [])
        bad = self.root / "bad-links.md"
        bad.write_text("# 错误链接\n\n[x](missing.md)\n[y](#不存在)\n", encoding="utf-8")
        errors = check_links.run(self.root)
        self.assertTrue(any("内部链接目标不存在" in error for error in errors))
        self.assertTrue(any("锚点不存在" in error for error in errors))

    def test_templates_are_not_checked_as_finished_articles_or_links(self) -> None:
        (self.root / "management" / "templates").mkdir(parents=True)
        (self.root / "management" / "templates" / "chapter-template.md").write_text(
            "# DSH-XXX · 模板\n\n> **文章状态：正文编写中**\n\n"
            "[上一篇]({{PREVIOUS_CHAPTER_LINK}}) ｜ [返回目录](../../../README.md)\n\n"
            "![占位]({{IMAGE_PATH}})\n",
            encoding="utf-8",
        )
        self.assertEqual(check_links.run(self.root), [])
        self.assertEqual(check_images.run(self.root), [])
        self.assertEqual(check_chapters.run(self.root), [])

    def test_markdown_structure_errors_are_reported(self) -> None:
        bad = self.root / "bad-markdown.md"
        bad.write_text("# 一\n\n### 跳过层级\n\n```text\n未闭合\n", encoding="utf-8")
        errors = check_chapters.run(self.root)
        self.assertTrue(any("标题层级跳跃" in error for error in errors))
        self.assertTrue(any("代码围栏未闭合" in error for error in errors))

    def test_secret_patterns_are_detected_without_echoing_values(self) -> None:
        fake_key = "sk-" + "Ab3dEf7hIj9kMn2pQr5sTu8v"
        fake_cookie = "Cookie: session=" + "AbCdEf0123456789" * 2
        fake_bearer = "Authorization: Bearer " + "Zx9Yw8Vu7Ts6Rq5P" * 2
        (self.root / "leak.md").write_text(
            "# 敏感信息测试\n\n" + fake_key + "\n\n" + fake_cookie + "\n\n" + fake_bearer + "\n",
            encoding="utf-8",
        )
        findings = find_secrets(self.root)
        joined = "\n".join(findings)
        self.assertIn("openai-like-key", joined)
        self.assertIn("cookie-header", joined)
        self.assertIn("bearer-token", joined)
        self.assertNotIn(fake_key, joined)
        self.assertNotIn("AbCdEf0123456789", joined)
        self.assertTrue(any("敏感信息" in error for error in check_chapters.run(self.root)))

    def test_check_all_aggregates_and_cli_exit_codes(self) -> None:
        result = check_all.run(self.root)
        self.assertTrue(all(not errors for errors in result.values()))
        good = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "check_all.py"), "--root", str(self.root)],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        (self.root / "broken.md").write_text("# Broken\n\n[broken](missing.md)\n", encoding="utf-8")
        bad = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "check_all.py"), "--root", str(self.root)],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
        self.assertIn("RESULT: FAIL", bad.stdout)


if __name__ == "__main__":
    unittest.main()
