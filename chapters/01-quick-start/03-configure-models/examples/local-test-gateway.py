#!/usr/bin/env python3
"""Small local test fixture: serves an OpenAI-compatible /models list only.

This is NOT a model service and does not implement inference. It lets you test
custom-provider form discovery without sending data to a real vendor.
"""
from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODELS = {
    "object": "list",
    "data": [
        {"id": "local-test-model", "object": "model", "created": 0, "owned_by": "dsh-example"},
        {"id": "local-test-vision", "object": "model", "created": 0, "owned_by": "dsh-example"},
    ],
}


class Handler(BaseHTTPRequestHandler):
    server_version = "DSHLocalTestGateway/1.0"

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler API
        if self.path.rstrip("/") != "/v1/models":
            self._json(404, {"error": {"message": "test fixture only serves GET /v1/models"}})
            return
        has_bearer = self.headers.get("Authorization", "").startswith("Bearer ")
        print(f"GET /v1/models authorization_header={'Bearer' if has_bearer else 'missing'}", flush=True)
        self._json(200, MODELS)

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args: object) -> None:
        # Keep request logging useful but never print request headers or bodies.
        print("fixture:", fmt % args, flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    host, port = server.server_address[:2]
    print(f"DSH local test gateway listening on http://{host}:{port}/v1", flush=True)
    print("This fixture serves only GET /v1/models; it is not an LLM.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
