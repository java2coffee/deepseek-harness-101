#!/usr/bin/env python3
"""Independently verify the disposable workspace produced by the SDK pipeline."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent / "workspace" / "ledger-demo"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checks(workspace: Path) -> dict:
    tests = subprocess.run(
        [sys.executable, "-m", "unittest", "-q"],
        cwd=workspace,
        capture_output=True,
        text=True,
    )
    test_file_unchanged = sha256(workspace / "test_ledger.py") == sha256(FIXTURE / "test_ledger.py")
    implementation_changed = sha256(workspace / "ledger.py") != sha256(FIXTURE / "ledger.py")
    ok = tests.returncode == 0 and test_file_unchanged and implementation_changed
    return {
        "ok": ok,
        "test_exit_code": tests.returncode,
        "test_output": (tests.stdout + tests.stderr).strip(),
        "test_file_unchanged": test_file_unchanged,
        "implementation_changed": implementation_changed,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()
    result = checks(args.workspace.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
