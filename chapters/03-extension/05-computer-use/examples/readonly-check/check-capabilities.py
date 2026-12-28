#!/usr/bin/env python3
"""Validate saved cua.getCapabilities() output without touching the desktop.

The two sample files are observations from one isolated macOS validation run.
They are examples, not expected values for every machine. This checker only
verifies the shape and the difference in systemInput, and prints a summary.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def check(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "platform": str,
        "methods": list,
        "permissions": dict,
        "appLevelAccessibility": bool,
        "systemInput": bool,
        "keyboard": list,
        "sessionLocked": (bool, type(None)),
        "browser": bool,
        "coordinateSpace": str,
    }
    for key, expected in required.items():
        if key not in data:
            raise SystemExit(f"{path}: missing field {key!r}")
        if not isinstance(data[key], expected):
            raise SystemExit(f"{path}: field {key!r} has wrong type")
    for key in ("accessibility", "screenRecording"):
        if not isinstance(data["permissions"].get(key), bool):
            raise SystemExit(f"{path}: permissions.{key} is not a boolean")
    for key in ("activate", "getCapabilities", "getApp", "screenshot"):
        if key not in data["methods"]:
            raise SystemExit(f"{path}: methods does not contain {key!r}")
    print(
        f"{path.name}: platform={data['platform']} "
        f"accessibility={data['permissions']['accessibility']} "
        f"screenRecording={data['permissions']['screenRecording']} "
        f"sessionLocked={data['sessionLocked']} systemInput={data['systemInput']} "
        f"methods={len(data['methods'])} keyboard={','.join(data['keyboard'])} "
        f"browser={data['browser']}"
    )
    return data


def main() -> int:
    here = Path(__file__).resolve().parent
    paths = [Path(arg) for arg in sys.argv[1:]] or [
        here / "capabilities.allowed.sample.json",
        here / "capabilities.blocked.sample.json",
    ]
    observed = [check(path) for path in paths]
    if len(observed) == 2:
        if observed[0]["platform"] != observed[1]["platform"]:
            raise SystemExit("samples came from different platforms")
        if observed[0]["systemInput"] == observed[1]["systemInput"]:
            raise SystemExit("samples do not show the systemInput preference change")
    print("OK: capability documents are well formed; this script did not operate the desktop.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
