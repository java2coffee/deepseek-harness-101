#!/usr/bin/env python3
"""Check relative links and Markdown heading anchors across the project."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from urllib.parse import unquote

from doccheck_common import (
    PROJECT_ROOT,
    classify_target,
    extract_links,
    is_template,
    iter_markdown,
    read_text,
    rel_posix,
    resolve_local,
    verify_local_anchor,
)


def run(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    checked = 0
    external = 0
    for markdown in iter_markdown(root):
        if is_template(markdown, root):
            # Templates intentionally contain {{PLACEHOLDER}} link destinations.
            continue
        for reference in extract_links(read_text(markdown)):
            kind, value = classify_target(reference.target)
            if kind in {"external", "data"}:
                external += 1
                continue
            checked += 1
            location = f"{rel_posix(markdown, root)}:{reference.line}"
            if kind == "anchor":
                fragment = unquote(reference.target[1:])
                problem = verify_local_anchor(root, markdown, fragment)
                if problem:
                    errors.append(f"{location}: {problem}（{reference.target}）")
                continue
            target, fragment, problem = resolve_local(root, markdown, reference.target)
            if problem:
                errors.append(f"{location}: {problem}（{reference.target}）")
                continue
            if target is None:
                continue
            if not target.exists():
                errors.append(f"{location}: 内部链接目标不存在（{reference.target}）")
                continue
            if fragment:
                if target.is_dir():
                    errors.append(f"{location}: 目录链接不能带 Markdown 标题锚点（{reference.target}）")
                else:
                    problem = verify_local_anchor(root, target, fragment)
                    if problem:
                        errors.append(f"{location}: {problem}（{reference.target}）")
    # The call above is retained for readable diagnostics; checked/external are for summary.
    run.checked = checked  # type: ignore[attr-defined]
    run.external = external  # type: ignore[attr-defined]
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT, help="repository root")
    args = parser.parse_args()
    root = args.root.resolve()
    errors = run(root)
    if errors:
        print(f"[FAIL] check_links：发现 {len(errors)} 个内部链接问题")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(f"[PASS] check_links：{getattr(run, 'checked', 0)} 条内部链接/图片引用有效，忽略 {getattr(run, 'external', 0)} 条外部/数据链接")
    return 0


if __name__ == "__main__":
    sys.exit(main())
