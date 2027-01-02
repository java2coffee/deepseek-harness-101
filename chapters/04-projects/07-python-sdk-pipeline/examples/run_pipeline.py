#!/usr/bin/env python3
"""Run a minimal DeepSeek Harness Python SDK pipeline on a disposable workspace.

The script copies the fixture project to a fresh temporary directory, asks the
DSH runtime to fix the failing implementation through its shell tool, then
independently re-runs the tests on the host and writes a JSON report.
"""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PROMPT = (
    "运行 python3 -m unittest -q 检查一次性工作区；如果测试失败，只修复 ledger.py 中的实现，"
    "使其通过，然后重新运行测试。最后用中文简要总结改动和测试结果。不要修改测试文件。"
)
FIXTURE = Path(__file__).resolve().parent / "workspace" / "ledger-demo"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dsh-home", type=Path, default=os.environ.get("DSH_HOME") and Path(os.environ["DSH_HOME"]))
    parser.add_argument("--session-id", default="sdk-pipeline-001")
    parser.add_argument("--provider", default="deepseek-official")
    parser.add_argument("--model", default=os.environ.get("DSH_MODEL", "deepseek-v4-flash"))
    parser.add_argument("--max-tokens", type=int, default=4096)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--cleanup", action="store_true", help="remove the disposable workspace after writing the report")
    args = parser.parse_args()
    if args.dsh_home is None:
        parser.error("--dsh-home or a non-empty DSH_HOME is required")
    dsh_home = args.dsh_home.expanduser().resolve()
    if dsh_home == (Path.home() / ".dsh").resolve():
        parser.error("refusing to use ~/.dsh; pass an isolated Harness home")
    if dsh_home.exists() and any(dsh_home.iterdir()):
        parser.error(f"{dsh_home} is not empty; use a fresh isolated Harness home for each run")

    from deepseek_harness import DeepSeekHarness

    disposable = Path(tempfile.mkdtemp(prefix="dsh-sdk-pipeline-"))
    workspace = disposable / "ledger-demo"
    shutil.copytree(FIXTURE, workspace)
    report_path = args.report.resolve() if args.report else disposable / "pipeline-report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    try:
        with DeepSeekHarness(
            provider=args.provider,
            model=args.model,
            max_tokens=args.max_tokens,
            cwd=str(workspace),
            dsh_home=str(dsh_home),
            profile="sdk-minimal",
        ) as harness:
            result = harness.run(PROMPT, session_id=args.session_id)
        elapsed = round(time.monotonic() - started, 3)
        tests = subprocess.run(
            [sys.executable, "-m", "unittest", "-q"],
            cwd=workspace,
            capture_output=True,
            text=True,
        )
        report = {
            "sdk_version": importlib.metadata.version("deepseek-harness-sdk"),
            "profile": "sdk-minimal",
            "provider": args.provider,
            "model": args.model,
            "session_id": result.session_id,
            "finish_reason": result.finish_reason,
            "final_response": result.final_response,
            "elapsed_seconds": elapsed,
            "workspace": str(workspace),
            "dsh_home": str(dsh_home),
            "host_test_exit_code": tests.returncode,
            "host_test_output": (tests.stdout + tests.stderr).strip(),
        }
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    finally:
        if args.cleanup:
            shutil.rmtree(disposable, ignore_errors=True)

    print(result.final_response)
    print(f"\nfinish_reason={result.finish_reason} session_id={result.session_id} elapsed={elapsed}s")
    print(f"host test exit code={tests.returncode}")
    print(f"report={report_path}")
    ok = result.finish_reason in (None, "completed") and tests.returncode == 0
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
