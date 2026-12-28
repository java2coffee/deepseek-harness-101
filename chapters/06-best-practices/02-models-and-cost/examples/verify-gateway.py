#!/usr/bin/env python3
"""Smoke-test the scripted gateway without starting DSH or using a credential."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="dsh602-gateway-") as tmp:
        log = Path(tmp) / "requests.jsonl"
        process = subprocess.Popen(
            [sys.executable, str(here / "local-test-gateway.py"),
             "--port", "0", "--log", str(log)],
            cwd=here, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        assert process.stdout is not None
        line = process.stdout.readline()
        match = re.search(r"http://\S+", line)
        if not match:
            process.kill()
            raise SystemExit(f"gateway did not start: {line!r}")
        base = match.group(0)
        try:
            with urllib.request.urlopen(f"{base}/models", timeout=5) as response:
                models = json.load(response)
            ids = [item["id"] for item in models["data"]]
            assert ids == ["primary-demo", "aux-demo"], ids

            def post(model: str, system: str, user: str) -> dict:
                payload = {
                    "model": model,
                    "stream": False,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                }
                request = urllib.request.Request(
                    f"{base}/chat/completions",
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(request, timeout=5) as response:
                    return json.load(response)

            title = post(
                "aux-demo",
                "Create a concise title for an AI coding-assistant session.",
                "Title this session.",
            )
            main = post("primary-demo", "You are a test fixture.", "Hello fixture.")
            assert title["model"] == "aux-demo"
            assert title["choices"][0]["message"]["content"] == "辅助模型路由验证"
            assert main["choices"][0]["message"]["content"].find("primary-demo") >= 0
            assert title["usage"]["total_tokens"] == 0 == main["usage"]["total_tokens"]
            deadline = time.time() + 3
            while time.time() < deadline and len(log.read_text().splitlines()) < 2:
                time.sleep(0.05)
            records = [json.loads(item) for item in log.read_text().splitlines()]
            assert [(r["requested_model"], r["is_title_request"]) for r in records] == [
                ("aux-demo", True), ("primary-demo", False),
            ], records
            print("models:", ",".join(ids))
            print("title route: aux-demo ->", title["choices"][0]["message"]["content"])
            print("main route: primary-demo ->", main["choices"][0]["message"]["content"])
            print("usage: 0 tok (scripted fixture, not real consumption)")
            print("OK: scripted gateway routes and zero usage verified.")
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
