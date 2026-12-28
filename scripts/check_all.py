#!/usr/bin/env python3
"""Run all documentation checks and return one aggregate status."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import check_chapters
import check_images
import check_links
from doccheck_common import PROJECT_ROOT


def run(root: Path) -> dict[str, list[str]]:
    return {
        "chapters": check_chapters.run(root),
        "images": check_images.run(root),
        "links": check_links.run(root),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT, help="repository root")
    args = parser.parse_args()
    root = args.root.resolve()
    print(f"检查根目录：{root}")
    print("- check_chapters.py")
    chapters_errors = check_chapters.run(root)
    if chapters_errors:
        for error in chapters_errors:
            print(f"  - {error}")
    else:
        counts = getattr(check_chapters.run, "counts", {})
        print(f"  通过（{getattr(check_chapters.run, 'total', 0)} 篇；{counts}）")
    print("- check_images.py")
    image_errors = check_images.run(root)
    if image_errors:
        for error in image_errors:
            print(f"  - {error}")
    else:
        print("  通过")
    print("- check_links.py")
    link_errors = check_links.run(root)
    if link_errors:
        for error in link_errors:
            print(f"  - {error}")
    else:
        print("  通过")
    failed = sum(bool(errors) for errors in (chapters_errors, image_errors, link_errors))
    print("-" * 60)
    if failed:
        print(f"RESULT: FAIL（{failed}/3 项检查失败）")
        return 1
    print("RESULT: PASS（3/3 项检查全部通过）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
