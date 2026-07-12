from __future__ import annotations

import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        delay = float(os.getenv("MOCK_DELAY_S", "0"))
        if delay > 0:
            time.sleep(delay)
        length = int(self.headers.get("Content-Length", "0"))
        request = json.loads(self.rfile.read(length))
        if self.path != "/v1/chat/completions" or request.get("model") != (
            "accounts/fireworks/models/kimi-k2p6"
        ):
            self.send_response(400)
            self.end_headers()
            return
        body = json.dumps(
            {
                "choices": [{"message": {"content": "February"}, "finish_reason": "stop"}],
                "usage": {"total_tokens": 7},
            }
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 18991), Handler).serve_forever()
