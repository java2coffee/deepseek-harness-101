#!/usr/bin/env python3
"""Validate image references, raster/vector integrity and Archify source pairs."""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

from doccheck_common import (
    DONE_STATUSES,
    PROJECT_ROOT,
    classify_target,
    extract_links,
    get_status,
    is_template,
    iter_markdown,
    parse_roadmap,
    read_text,
    rel_posix,
    resolve_local,
)

IMAGE_SUFFIXES = {".png", ".svg", ".jpg", ".jpeg", ".webp", ".gif"}
ARCHIFY_TYPES = {
    "architecture",
    "workflow",
    "sequence",
    "dataflow",
    "lifecycle",
    "erd",
    "tree",
    "class",
    "timeline",
    "waterfall",
}
ARCHIFY_OUTPUT_PREFIXES = ("", "java2coffee-")


def validate_png(data: bytes) -> tuple[bool, str]:
    signature = b"\x89PNG\r\n\x1a\n"
    if not data.startswith(signature):
        return False, "PNG 签名缺失或不正确"
    pos = 8
    chunks: list[bytes] = []
    width = height = 0
    while pos < len(data):
        if pos + 8 > len(data):
            return False, "PNG 数据块头被截断"
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        chunk_type = data[pos + 4 : pos + 8]
        data_end = pos + 8 + length
        crc_end = data_end + 4
        if crc_end > len(data):
            return False, "PNG 数据块长度超出文件末尾"
        chunk = data[pos + 8 : data_end]
        expected_crc = struct.unpack(">I", data[data_end:crc_end])[0]
        actual_crc = zlib.crc32(chunk_type + chunk) & 0xFFFFFFFF
        if expected_crc != actual_crc:
            return False, f"PNG {chunk_type.decode('latin-1')} 数据块 CRC 校验失败"
        chunks.append(chunk_type)
        if len(chunks) == 1:
            if chunk_type != b"IHDR" or length != 13:
                return False, "PNG 首块必须是 13 字节的 IHDR"
            width, height = struct.unpack(">II", chunk[:8])
            if width == 0 or height == 0:
                return False, "PNG 尺寸为 0"
        if chunk_type == b"IEND":
            if length != 0:
                return False, "PNG IEND 块长度异常"
            if crc_end != len(data):
                return False, "PNG IEND 之后存在多余数据"
            pos = crc_end
            break
        pos = crc_end
    if not chunks or chunks[-1] != b"IEND":
        return False, "PNG 缺少 IEND 结束块（文件可能被截断）"
    if b"IDAT" not in chunks:
        return False, "PNG 缺少 IDAT 图像数据块"
    return True, f"{width}×{height}"


def validate_svg(data: bytes) -> tuple[bool, str]:
    try:
        root = ET.fromstring(data)
    except ET.ParseError as error:
        return False, f"SVG XML 解析失败：{error}"
    local = root.tag.rsplit("}", 1)[-1]
    if local != "svg":
        return False, "XML 根节点不是 <svg>"
    if not (root.attrib.get("viewBox") or (root.attrib.get("width") and root.attrib.get("height"))):
        return False, "SVG 缺少 viewBox 或 width/height"
    for element in root.iter():
        tag = element.tag.rsplit("}", 1)[-1].lower()
        if tag in {"script", "foreignobject"}:
            return False, f"SVG 包含不允许的 <{tag}> 元素"
        for name in element.attrib:
            if name.lower().startswith("on"):
                return False, f"SVG 包含事件处理属性 {name}"
    return True, "XML 有效"


def validate_image_file(path: Path) -> tuple[bool, str]:
    suffix = path.suffix.lower()
    if suffix not in IMAGE_SUFFIXES:
        return False, f"不支持的图片扩展名 {suffix}"
    try:
        data = path.read_bytes()
    except OSError as error:
        return False, f"无法读取：{error}"
    if not data:
        return False, "图片文件为空"
    if suffix == ".png":
        return validate_png(data)
    if suffix == ".svg":
        return validate_svg(data)
    if suffix in {".jpg", ".jpeg"}:
        if not data.startswith(b"\xff\xd8") or not data.rstrip().endswith(b"\xff\xd9"):
            return False, "JPEG 文件头/结束标记不完整"
        return True, "JPEG 有效"
    if suffix == ".gif":
        if data[:6] not in {b"GIF87a", b"GIF89a"}:
            return False, "GIF 文件头不正确"
        return True, "GIF 有效"
    if suffix == ".webp":
        if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
            return False, "WebP RIFF 文件头不正确"
        if len(data) < 12 or struct.unpack("<I", data[4:8])[0] + 8 > len(data):
            return False, "WebP RIFF 长度不完整"
        return True, "WebP 有效"
    return False, "未检查的图片类型"


def chapter_dir_for(markdown: Path, root: Path) -> Path | None:
    try:
        relative = markdown.relative_to(root)
    except ValueError:
        return None
    parts = relative.parts
    if len(parts) >= 4 and parts[0] == "chapters":
        return root.joinpath(*parts[:3])
    return None


def validate_archify_pair(chapter: Path, output: Path, root: Path) -> list[str]:
    errors: list[str] = []
    archive = chapter / "images" / "archify"
    stem = output.stem
    if stem.startswith("java2coffee-"):
        canonical_stem = stem.removeprefix("java2coffee-")
        if (archive / f"{canonical_stem}.json").is_file():
            stem = canonical_stem
    source = archive / f"{stem}.json"
    html = archive / f"{stem}.html"
    location = rel_posix(chapter, root)
    if not source.is_file():
        errors.append(f"{location}: 图表 {output.name} 缺少 Archify 源文件 images/archify/{stem}.json")
    if not html.is_file():
        errors.append(f"{location}: 图表 {output.name} 缺少 Archify HTML images/archify/{stem}.html")
    return errors


def final_image_candidates(directory: Path, stem: str) -> list[Path]:
    """Return canonical or java2coffee-prefixed exports for an Archify source."""
    return [
        directory / f"{prefix}{stem}{suffix}"
        for prefix in ARCHIFY_OUTPUT_PREFIXES
        for suffix in (".svg", ".png")
        if (directory / f"{prefix}{stem}{suffix}").is_file()
    ]


def validate_project_archify_assets(root: Path, errors: list[str]) -> None:
    """Validate project-level Archify sources under assets/archify."""
    assets = root / "assets"
    archive = assets / "archify"
    if not archive.is_dir():
        return
    for source in sorted(archive.glob("*.json")):
        try:
            data = json.loads(read_text(source))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{rel_posix(source, root)}: Archify 源文件 JSON 无效：{error}")
            continue
        if not isinstance(data, dict) or "diagram_type" not in data:
            continue
        stem = source.stem
        if data.get("diagram_type") not in ARCHIFY_TYPES:
            errors.append(f"{rel_posix(source, root)}: Archify 源文件缺少受支持的 diagram_type")
        meta = data.get("meta")
        if not isinstance(meta, dict) or not meta.get("title") or not meta.get("output"):
            errors.append(f"{rel_posix(source, root)}: Archify 源文件缺少 meta.title 或 meta.output")
        elif not str(meta["output"]).endswith(f"assets/archify/{stem}.html"):
            errors.append(
                f"{rel_posix(source, root)}: meta.output 未指向同 stem 的 assets/archify/{stem}.html"
            )
        html = archive / f"{stem}.html"
        if not html.is_file():
            errors.append(f"{rel_posix(source, root)}: 缺少对应的 Archify HTML（assets/archify/{stem}.html）")
        else:
            html_text = read_text(html).lower()
            if "<html" not in html_text or "</html>" not in html_text or "archify" not in html_text:
                errors.append(f"{rel_posix(html, root)}: 不是可识别的 Archify HTML 交付物")
        if not final_image_candidates(assets, stem):
            errors.append(
                f"{rel_posix(source, root)}: 缺少对应的最终图片 assets/{stem}.svg/.png "
                f"或同基名的 java2coffee-{stem}.svg/.png"
            )


def run(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    rows, roadmap_errors = parse_roadmap(root)
    errors.extend(roadmap_errors)
    chapters = {row["id"]: root / row["path"] for row in rows}

    # 1. Validate Markdown image references.
    referenced_by_chapter: dict[str, set[Path]] = {}
    for markdown in iter_markdown(root):
        if is_template(markdown, root):
            continue
        chapter = chapter_dir_for(markdown, root)
        for reference in extract_links(read_text(markdown)):
            if reference.kind != "image":
                continue
            kind, _ = classify_target(reference.target)
            location = f"{rel_posix(markdown, root)}:{reference.line}"
            if kind in {"external", "data", "anchor"}:
                if chapter is not None or markdown.name.lower() == "readme.md":
                    errors.append(f"{location}: 图片必须使用仓库内相对路径（{reference.target}）")
                continue
            target, _, problem = resolve_local(root, markdown, reference.target)
            if problem or target is None:
                errors.append(f"{location}: {problem or '无法解析图片路径'}（{reference.target}）")
                continue
            if not target.exists():
                errors.append(f"{location}: 图片不存在（{reference.target}）")
                continue
            if not target.is_file():
                errors.append(f"{location}: 图片引用指向目录（{reference.target}）")
                continue
            if chapter is not None:
                allowed_root = (chapter / "images").resolve()
                try:
                    target.resolve().relative_to(allowed_root)
                except ValueError:
                    errors.append(f"{location}: 章节图片不在本章 images/ 目录（{reference.target}）")
                    continue
                if "imges" in target.parts:
                    errors.append(f"{location}: 禁止使用 imges 目录，必须严格使用 images（{reference.target}）")
            ok, detail = validate_image_file(target)
            if not ok:
                errors.append(f"{location}: 图片无效（{rel_posix(target, root)}：{detail}）")
                continue
            if chapter is not None and markdown.name == "README.md":
                rows_match = [row for row in rows if (root / row["path"]).resolve() == chapter.resolve()]
                if rows_match:
                    referenced_by_chapter.setdefault(rows_match[0]["id"], set()).add(target.resolve())

    # 2. Validate all chapter image files, even unreferenced ones.
    for chapter_id, chapter in chapters.items():
        images = chapter / "images"
        if not images.is_dir():
            # Directory completeness belongs to check_chapters.py; avoid duplicate noise here.
            continue
        for path in sorted(images.rglob("*")):
            if not path.is_file() or path.name == ".gitkeep":
                continue
            if path.suffix.lower() in IMAGE_SUFFIXES:
                ok, detail = validate_image_file(path)
                if not ok:
                    errors.append(f"{rel_posix(path, root)}: 图片文件无效（{detail}）")

    # 3. Validate Archify source/HTML/output pairs inside each chapter images.
    for chapter_id, chapter in chapters.items():
        images = chapter / "images"
        archive = images / "archify"
        if not images.is_dir():
            continue
        for svg in sorted(images.rglob("*.svg")):
            if archive in svg.parents:
                continue
            errors.extend(validate_archify_pair(chapter, svg, root))
            source = archive / f"{svg.stem}.json"
            if source.is_file():
                try:
                    data = json.loads(read_text(source))
                except (OSError, json.JSONDecodeError) as error:
                    errors.append(f"{rel_posix(source, root)}: Archify 源文件 JSON 无效：{error}")
                else:
                    if not isinstance(data, dict) or data.get("diagram_type") not in ARCHIFY_TYPES:
                        errors.append(f"{rel_posix(source, root)}: Archify 源文件缺少受支持的 diagram_type")
                    if not isinstance(data.get("meta"), dict) or not data["meta"].get("title") or not data["meta"].get("output"):
                        errors.append(f"{rel_posix(source, root)}: Archify 源文件缺少 meta.title 或 meta.output")
                    elif data["meta"].get("output") and not str(data["meta"]["output"]).endswith(f"images/archify/{svg.stem}.html"):
                        errors.append(f"{rel_posix(source, root)}: meta.output 未指向同 stem 的 images/archify HTML")
        archive_sources = sorted(archive.glob("*.json")) if archive.is_dir() else []
        for source in archive_sources:
            try:
                data = json.loads(read_text(source))
            except (OSError, json.JSONDecodeError):
                continue  # Reported above when a matching SVG exists; receipts are not sources.
            if not isinstance(data, dict) or "diagram_type" not in data:
                continue
            stem = source.stem
            html = archive / f"{stem}.html"
            if not html.is_file():
                errors.append(f"{rel_posix(source, root)}: 缺少对应的 Archify HTML（images/archify/{stem}.html）")
            else:
                html_text = read_text(html).lower()
                if "<html" not in html_text or "</html>" not in html_text or "archify" not in html_text:
                    errors.append(f"{rel_posix(html, root)}: 不是可识别的 Archify HTML 交付物")
            if isinstance(data.get("meta"), dict) and data["meta"].get("output"):
                if not str(data["meta"]["output"]).endswith(f"images/archify/{stem}.html"):
                    errors.append(f"{rel_posix(source, root)}: meta.output 未指向同 stem 的 images/archify HTML")
            if not final_image_candidates(images, stem):
                errors.append(
                    f"{rel_posix(source, root)}: 缺少对应的最终图片 images/{stem}.svg/.png "
                    f"或 images/java2coffee-{stem}.svg/.png"
                )

    # 3b. Validate project-level Archify source/HTML/output pairs under assets/.
    validate_project_archify_assets(root, errors)

    # 4. Completed chapters need at least two valid, distinct images.
    for row in rows:
        chapter = root / row["path"]
        readme = chapter / "README.md"
        if not readme.is_file():
            continue
        if get_status(read_text(readme)) not in DONE_STATUSES:
            continue
        count = len(referenced_by_chapter.get(row["id"], set()))
        if count < 2:
            errors.append(f"{rel_posix(readme, root)}: 已完成章节至少需要 2 张有效图片，当前 {count} 张")

    # 5. Reject a wrongly spelled imges/ directory under chapters.
    for directory in (root / "chapters").rglob("*") if (root / "chapters").is_dir() else []:
        if directory.is_dir() and directory.name == "imges":
            errors.append(f"{rel_posix(directory, root)}: 发现错误拼写目录 imges/，必须使用 images/")

    run.stats = {  # type: ignore[attr-defined]
        "completed": sum(1 for row in rows if (root / row["path"] / "README.md").is_file() and get_status(read_text(root / row["path"] / "README.md")) in DONE_STATUSES),
        "images": len([p for p in (root / "chapters").rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES]) if (root / "chapters").is_dir() else 0,
        "archify": len(list((root / "chapters").rglob("archify/*.json"))) if (root / "chapters").is_dir() else 0,
    }
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT, help="repository root")
    args = parser.parse_args()
    root = args.root.resolve()
    errors = run(root)
    stats = getattr(run, "stats", {})
    if errors:
        print(f"[FAIL] check_images：发现 {len(errors)} 个图片或图表源问题")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(
        "[PASS] check_images：图片引用、文件完整性、路径与 Archify 源文件检查通过"
        f"（已完成/READY 章节 {stats.get('completed', 0)}，章节图片 {stats.get('images', 0)}，Archify 源 {stats.get('archify', 0)}）"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
