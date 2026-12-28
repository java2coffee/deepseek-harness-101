#!/usr/bin/env python3
"""Scripted loopback gateway for DSH model/auxiliary routing exercises.

THIS IS NOT A LANGUAGE MODEL. It performs no inference and calls no network
service. Its non-streaming path reports explicit zero usage; its streaming
chunks omit usage. It only helps observe which model DSH routes a main request
and a session-title request to.
"""
from __future__ import annotations

import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MODEL_IDS = ["primary-demo", "aux-demo"]


def text_of(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            str(item.get("text", ""))
            for item in content
            if isinstance(item, dict) and item.get("type") == "text"
        )
    return ""


def messages_of(request: dict) -> list[dict]:
    return [m for m in request.get("messages", []) if isinstance(m, dict)]


def is_title_request(messages: list[dict]) -> bool:
    system = text_of(messages[0].get("content")) if messages else ""
    return system.startswith("Create a concise title for an AI coding-assistant session")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0") or 0)
        return self.rfile.read(length) if length else b""

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _log(self, record: dict) -> None:
        log_path: Path = self.server.log_path  # type: ignore[attr-defined]
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    def do_GET(self) -> None:  # noqa: N802
        if self.path.rstrip("/") != "/v1/models":
            self._json(404, {"error": {"message": "only GET /v1/models is available"}})
            return
        self._json(200, {
            "object": "list",
            "data": [
                {"id": model, "object": "model", "created": 0,
                 "owned_by": "dsh-scripted-fixture"}
                for model in MODEL_IDS
            ],
        })

    def do_POST(self) -> None:  # noqa: N802
        if self.path.rstrip("/") != "/v1/chat/completions":
            self._json(404, {"error": {"message": "unsupported test endpoint"}})
            return
        request = json.loads(self._read_body() or b"{}")
        messages = messages_of(request)
        title = is_title_request(messages)
        model = request.get("model") or MODEL_IDS[0]
        reply = (
            "辅助模型路由验证"
            if title
            else f"本地脚本化测试网关的固定回复（不执行推理）：请求 model={model}。"
        )
        self._log({
            "method": "POST",
            "requested_model": model,
            "is_title_request": title,
            "reasoning_effort": request.get("reasoning_effort"),
            "stream": bool(request.get("stream")),
            "usage_reported": 0,
        })
        if request.get("stream"):
            self._stream(model, reply)
        else:
            self._json(200, {
                "id": "chatcmpl-scripted-fixture",
                "object": "chat.completion",
                "created": int(time.time()),
                "model": model,
                "choices": [{
                    "index": 0,
                    "message": {"role": "assistant", "content": reply},
                    "finish_reason": "stop",
                }],
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            })

    def _chunk(self, model: str, delta: dict, finish: str | None = None) -> dict:
        return {
            "id": "chatcmpl-scripted-fixture",
            "object": "chat.completion.chunk",
            "created": int(time.time()),
            "model": model,
            "choices": [{"index": 0, "delta": delta, "finish_reason": finish}],
        }

    def _stream(self, model: str, reply: str) -> None:
        chunks = [
            self._chunk(model, {"role": "assistant", "content": ""}),
            self._chunk(model, {"content": reply}),
            self._chunk(model, {}, "stop"),
        ]
        body = "".join(
            f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n" for chunk in chunks
        ) + "data: [DONE]\n\n"
        payload = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
        self.wfile.flush()

    def log_message(self, fmt: str, *args: object) -> None:
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8808)
    parser.add_argument("--log", default="./gateway-requests.jsonl")
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    server.log_path = Path(args.log).resolve()  # type: ignore[attr-defined]
    server.log_path.write_text("", encoding="utf-8")
    host, port = server.server_address[:2]
    print(f"scripted test gateway listening on http://{host}:{port}/v1", flush=True)
    print("NOT an LLM: no inference; streaming responses omit usage. Log:", server.log_path, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
