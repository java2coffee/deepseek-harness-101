"""Shared, dependency-free helpers for the project documentation checks."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

PROJECT_ROOT = Path(__file__).resolve().parents[1]

PLANNED = "规划完成，正文未编写"
WRITING = "正文编写中"
REVIEW = "待复核"
COMPLETE = "已完成"
READY = "READY"
DONE_STATUSES = {COMPLETE, READY}
ALLOWED_STATUSES = {PLANNED, WRITING, REVIEW, COMPLETE, READY}

MODULE_COUNTS = {
    "01-quick-start": 5,
    "02-core": 6,
    "03-extension": 5,
    "04-projects": 7,
    "05-architecture": 5,
    "06-best-practices": 3,
}

IGNORED_DIRS = {
    ".git",
    ".tmp",
    ".dsh",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "coverage",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".cache",
}

# Generated third-party HTML and evidence are not project-authored text.
SECRET_SCAN_SKIP_PREFIXES = (
    "management/research/archify-validation/html/",
    "management/research/archify-validation/evidence/",
    "management/research/archify-validation/logs/",
    "management/research/archify-validation/png/",
    "management/research/archify-validation/svg/",
)

SECRET_SCAN_SUFFIXES = {
    ".md",
    ".py",
    ".js",
    ".mjs",
    ".ts",
    ".sh",
    ".bash",
    ".zsh",
    ".yml",
    ".yaml",
    ".json",
    ".toml",
    ".ini",
    ".cfg",
    ".txt",
    ".env",
}

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$", re.MULTILINE)
STATUS_RE = re.compile(r"^>\s*\*\*文章状态：(.+?)\*\*\s*$", re.MULTILINE)
TASK_ID_RE = re.compile(r"^>\s*任务编号：`(DSH-\d{3})`", re.MULTILINE)
INLINE_LINK_RE = re.compile(r"(!?)\[([^\]\n]*)\]\(([^)\n]+)\)")
HTML_LINK_RE = re.compile(
    r"<(a|img)\b[^>]*?\b(href|src)\s*=\s*([\"'])(.*?)\3[^>]*>",
    re.IGNORECASE | re.DOTALL,
)
REFERENCE_DEF_RE = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*(\S+)(?:\s+[\"'(].*)?$", re.MULTILINE)


@dataclass(frozen=True)
class LinkRef:
    kind: str
    text: str
    target: str
    line: int


def iter_files(root: Path, *, suffix: str | None = None) -> list[Path]:
    """Return files under root, skipping tool caches, installed Skills and temp work."""
    files: list[Path] = []
    for base, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS)
        for name in sorted(names):
            if suffix is not None and not name.endswith(suffix):
                continue
            files.append(Path(base) / name)
    return files


def iter_markdown(root: Path) -> list[Path]:
    return iter_files(root, suffix=".md")


def rel_posix(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def is_template(path: Path, root: Path) -> bool:
    return rel_posix(path, root).startswith("management/templates/")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _blank_like(value: str) -> str:
    return "".join("\n" if char == "\n" else " " for char in value)


def strip_inline_code(text: str) -> str:
    """Blank inline code spans while preserving line breaks."""
    pattern = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.DOTALL)
    return pattern.sub(lambda m: _blank_like(m.group(0)), text)


def mask_code(text: str) -> tuple[str, list[str]]:
    """Blank fenced and inline code and report unclosed fenced blocks."""
    lines = text.splitlines(keepends=True)
    masked: list[str] = []
    fence: str | None = None
    fence_line = 0
    errors: list[str] = []
    for number, line in enumerate(lines, 1):
        without_newline = line.rstrip("\r\n")
        match = FENCE_RE.match(without_newline)
        if fence is None:
            if match:
                fence = match.group(1)
                fence_line = number
                masked.append(_blank_like(line))
            else:
                masked.append(line)
        else:
            masked.append(_blank_like(line))
            if (
                match
                and match.group(1)[0] == fence[0]
                and len(match.group(1)) >= len(fence)
                and not match.group(2).strip()
            ):
                fence = None
    if fence is not None:
        errors.append(f"代码围栏未闭合（开始于第 {fence_line} 行）")
    return strip_inline_code("".join(masked)), errors


def strip_html_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", lambda m: _blank_like(m.group(0)), text, flags=re.DOTALL)


def parse_headings(text: str) -> tuple[list[tuple[int, int, str]], list[str]]:
    masked, errors = mask_code(text)
    headings = [
        (text.count("\n", 0, match.start()) + 1, len(match.group(1)), match.group(2).strip())
        for match in HEADING_RE.finditer(masked)
    ]
    return headings, errors


def lint_markdown(text: str) -> list[str]:
    errors: list[str] = []
    if not text.strip():
        return ["文件为空"]
    headings, fence_errors = parse_headings(text)
    errors.extend(fence_errors)
    if not headings:
        errors.append("缺少一级标题")
        return errors
    h1_count = sum(1 for _, level, _ in headings if level == 1)
    if h1_count != 1:
        errors.append(f"一级标题应恰好 1 个，实际 {h1_count} 个")
    previous = 0
    for line, level, title in headings:
        if previous and level > previous + 1:
            errors.append(f"第 {line} 行标题层级跳跃：H{previous} → H{level}（{title}）")
        previous = level
    return errors


def get_status(text: str) -> str | None:
    match = STATUS_RE.search(text)
    return match.group(1).strip() if match else None


def get_task_id(text: str) -> str | None:
    match = TASK_ID_RE.search(text)
    return match.group(1) if match else None


def heading_level_map(text: str) -> list[tuple[int, str]]:
    headings, _ = parse_headings(text)
    return [(level, title.strip()) for _, level, title in headings]


def heading_sections(text: str, level: int = 2) -> dict[str, str]:
    """Return H<level> heading text mapped to its body, ignoring fenced code."""
    lines = text.splitlines()
    masked, _ = mask_code(text)
    mask_lines = masked.splitlines()
    headings: list[tuple[int, int, str]] = []
    for index, line in enumerate(mask_lines, 1):
        match = re.match(r"^ {0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$", line)
        if match:
            headings.append((index, len(match.group(1)), match.group(2).strip()))
    sections: dict[str, str] = {}
    for i, (line_no, lvl, title) in enumerate(headings):
        if lvl != level:
            continue
        end = len(lines) + 1
        for later_no, later_level, _ in headings[i + 1 :]:
            if later_level <= level:
                end = later_no
                break
        sections[title] = "\n".join(lines[line_no:end - 1]).strip()
    return sections


def parse_link_destination(raw: str) -> str:
    value = raw.strip()
    if value.startswith("<") and ">" in value:
        return value[1 : value.index(">")]
    if not value:
        return value
    # Drop an optional Markdown title after whitespace.
    return value.split()[0]


def extract_links(text: str) -> list[LinkRef]:
    """Extract inline Markdown/HTML links and images outside code and HTML comments."""
    cleaned, _ = mask_code(text)
    cleaned = strip_html_comments(cleaned)
    links: list[LinkRef] = []
    for match in INLINE_LINK_RE.finditer(cleaned):
        links.append(
            LinkRef(
                kind="image" if match.group(1) else "link",
                text=match.group(2),
                target=parse_link_destination(match.group(3)),
                line=cleaned.count("\n", 0, match.start()) + 1,
            )
        )
    for match in HTML_LINK_RE.finditer(cleaned):
        tag, attr = match.group(1).lower(), match.group(2).lower()
        kind = "image" if tag == "img" and attr == "src" else "link"
        links.append(
            LinkRef(
                kind=kind,
                text="",
                target=unquote(match.group(4)),
                line=cleaned.count("\n", 0, match.start()) + 1,
            )
        )
    for match in REFERENCE_DEF_RE.finditer(cleaned):
        links.append(
            LinkRef(
                kind="link",
                text=match.group(1),
                target=parse_link_destination(match.group(2)),
                line=cleaned.count("\n", 0, match.start()) + 1,
            )
        )
    return sorted(links, key=lambda item: item.line)


def classify_target(target: str) -> tuple[str, str]:
    """Return (kind, remainder): external, anchor, data or local."""
    value = target.strip()
    if value.startswith("#"):
        return "anchor", value[1:]
    if value.lower().startswith(("mailto:", "tel:", "javascript:")):
        return "external", value
    if value.lower().startswith("data:"):
        return "data", value
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc:
        return "external", value
    return "local", value


def resolve_local(root: Path, source: Path, target: str) -> tuple[Path | None, str, str | None]:
    """Resolve a local Markdown target and return (path, fragment, error)."""
    split = urlsplit(target)
    fragment = unquote(split.fragment)
    raw_path = unquote(split.path)
    if not raw_path:
        return source, fragment, None
    if raw_path.startswith("/"):
        return None, fragment, "内部链接必须是相对路径"
    candidate = (source.parent / raw_path).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError:
        return None, fragment, "链接目标位于项目目录之外"
    return candidate, fragment, None


def github_anchor(text: str) -> str:
    value = re.sub(r"`([^`]*)`", r"\1", text)
    value = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"<[^>]+>", "", value)
    value = value.strip().lower()
    value = re.sub(r"[^\w\s-]", "", value, flags=re.UNICODE)
    value = re.sub(r"\s+", "-", value)
    return value


def anchors_for(path: Path) -> set[str]:
    text = read_text(path)
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for _, _, title in parse_headings(text)[0]:
        slug = github_anchor(title)
        index = counts.get(slug, 0)
        anchors.add(slug if index == 0 else f"{slug}-{index}")
        counts[slug] = index + 1
    for match in re.finditer(r"<a\b[^>]*?\b(?:id|name)\s*=\s*[\"']([^\"']+)[\"']", text, re.IGNORECASE):
        anchors.add(match.group(1))
    for match in re.finditer(r"<h[1-6]\b[^>]*?\bid\s*=\s*[\"']([^\"']+)[\"']", text, re.IGNORECASE):
        anchors.add(match.group(1))
    return anchors


def is_ignored_secret_path(path: Path, root: Path) -> bool:
    rel = rel_posix(path, root)
    return any(rel.startswith(prefix) for prefix in SECRET_SCAN_SKIP_PREFIXES)


def looks_like_placeholder(value: str) -> bool:
    lowered = value.lower()
    markers = (
        "your",
        "example",
        "placeholder",
        "redacted",
        "changeme",
        "replace",
        "dummy",
        "xxxx",
        "{{",
        "}}",
        "$",
        "<",
        ">",
        "...",
    )
    return any(marker in lowered for marker in markers) or len(set(value)) < 4


SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("openai-like-key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("cookie-header", re.compile(r"(?im)^\s*(?:set-)?cookie\s*:\s*([^\n]{20,})$")),
    ("bearer-token", re.compile(r"(?i)\bAuthorization\s*:\s*Bearer\s+([A-Za-z0-9._~+/-]{20,}=*)")),
    (
        "credential-assignment",
        re.compile(
            r"(?im)\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|secret[_-]?key|password|cookie)\b"
            r"\s*[:=]\s*[\"']?([A-Za-z0-9._~+/-]{24,})[\"']?"
        ),
    ),
)


def find_secrets(root: Path) -> list[str]:
    """Find high-confidence credential patterns without ever echoing the value."""
    findings: list[str] = []
    for path in iter_files(root):
        if path.suffix.lower() not in SECRET_SCAN_SUFFIXES and not path.name.startswith(".env"):
            continue
        if is_ignored_secret_path(path, root):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for kind, pattern in SECRET_PATTERNS:
            for match in pattern.finditer(text):
                captured = match.group(1) if match.lastindex else match.group(0)
                if looks_like_placeholder(captured):
                    continue
                line = text.count("\n", 0, match.start()) + 1
                findings.append(f"{rel_posix(path, root)}:{line}: 疑似敏感信息（{kind}）")
    return findings


def parse_roadmap(root: Path) -> tuple[list[dict[str, str]], list[str]]:
    """Parse the formal planning table and validate its basic shape."""
    errors: list[str] = []
    roadmap = root / "ROADMAP.md"
    if not roadmap.is_file():
        return [], ["缺少 ROADMAP.md，无法核验正式章节目录"]
    text = read_text(roadmap)
    rows: list[dict[str, str]] = []
    for line in text.splitlines():
        if not line.startswith("| DSH-"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 8:
            errors.append(f"ROADMAP 章节行列数异常：{line[:80]}")
            continue
        row = dict(zip(("id", "module", "title", "path", "prerequisites", "images", "examples", "status"), cells))
        row["path"] = row["path"].strip("`")
        rows.append(row)
    expected_rows = sum(MODULE_COUNTS.values())
    if len(rows) != expected_rows:
        errors.append(f"ROADMAP 章节行应为 {expected_rows} 行，实际 {len(rows)} 行")
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        errors.append("ROADMAP 存在重复任务编号")
    if ids and ids != sorted(ids):
        errors.append("ROADMAP 章节需按 DSH 编号升序排列，以确定上一篇/下一篇")
    for row in rows:
        chapter = root / row["path"]
        try:
            rel = chapter.resolve().relative_to((root / "chapters").resolve())
        except ValueError:
            errors.append(f"{row['id']} 的目录不在 chapters/ 下：{row['path']}")
        else:
            if len(rel.parts) != 2:
                errors.append(f"{row['id']} 的章节目录层级应为 chapters/<模块>/<章节>：{row['path']}")
        if not re.fullmatch(r"DSH-\d{3}", row["id"]):
            errors.append(f"无效任务编号：{row['id']}")
        if row["status"] not in ALLOWED_STATUSES:
            errors.append(f"{row['id']} 的 ROADMAP 状态不在允许值中：{row['status']}")
    return rows, errors


def initial_error_prefix(path: Path, root: Path, message: str) -> str:
    return f"{rel_posix(path, root)}: {message}"


def verify_local_anchor(root: Path, target: Path, fragment: str) -> str | None:
    if not fragment:
        return None
    if not target.is_file():
        return "锚点目标文件不存在"
    if target.suffix.lower() == ".md":
        if fragment not in anchors_for(target):
            return f"锚点不存在：#{fragment}"
    return None
