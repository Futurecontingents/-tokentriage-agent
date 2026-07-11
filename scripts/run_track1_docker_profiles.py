from __future__ import annotations

import argparse
import json
import shutil
import socketserver
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

MINIMAX = "accounts/fireworks/models/minimax-m3"
KIMI = "accounts/fireworks/models/kimi-k2p7-code"
GEMMA = "accounts/fireworks/models/gemma-4-31b-it"
OBSERVED_MODELS: list[str] = []


class Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length))
        model = str(payload.get("model", ""))
        OBSERVED_MODELS.append(model)
        if "gemma" in model:
            self.send_response(404)
            self.end_headers()
            return
        content = "ok"
        body = json.dumps(
            {
                "choices": [{"message": {"content": content}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 7, "completion_tokens": 1, "total_tokens": 8},
            }
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


class Server(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def run_case(
    image: str,
    root: Path,
    name: str,
    tasks: list[dict[str, Any]],
    allowlist: str | None,
    expected_models: list[str],
) -> dict[str, Any]:
    OBSERVED_MODELS.clear()
    case = root / name
    input_dir = case / "input"
    output_dir = case / "output"
    input_dir.mkdir(parents=True)
    output_dir.mkdir(parents=True)
    (input_dir / "tasks.json").write_text(json.dumps(tasks) + "\n", encoding="utf-8")
    command = [
        "docker",
        "run",
        "--rm",
        "--platform",
        "linux/amd64",
        "--memory",
        "4g",
        "--cpus",
        "2",
        "-v",
        f"{input_dir}:/input:ro",
        "-v",
        f"{output_dir}:/output",
        "-e",
        "FIREWORKS_API_KEY=profile-test-key",
        "-e",
        "FIREWORKS_BASE_URL=http://host.docker.internal:18992/v1",
    ]
    if allowlist is not None:
        command.extend(["-e", f"ALLOWED_MODELS={allowlist}"])
    command.append(image)
    completed = subprocess.run(command, capture_output=True, text=True, timeout=90, check=False)
    output_path = output_dir / "results.json"
    rows = json.loads(output_path.read_text(encoding="utf-8")) if output_path.exists() else None
    expected_ids = [str(task["task_id"]) for task in tasks]
    passed = (
        completed.returncode == 0
        and isinstance(rows, list)
        and [str(row.get("task_id", "")) for row in rows] == expected_ids
        and all(set(row) == {"task_id", "answer"} for row in rows)
        and expected_models == OBSERVED_MODELS
    )
    return {
        "name": name,
        "passed": passed,
        "exit_code": completed.returncode,
        "row_count": len(rows) if isinstance(rows, list) else None,
        "observed_models": list(OBSERVED_MODELS),
        "expected_models": expected_models,
        "exact_public_schema": isinstance(rows, list)
        and all(set(row) == {"task_id", "answer"} for row in rows),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(tempfile.mkdtemp(prefix="track1-docker-profiles-"))
    generic = [{"task_id": "Case Sensitive / 001", "prompt": "Return only ok."}]
    code = [
        {
            "task_id": "code-001",
            "prompt": "Debug this Python code and return only the corrected output: print(1 + 1)",
        }
    ]
    long_prompt = " ".join(f"context_{index}" for index in range(12000))
    long_tasks = [
        {"task_id": "long-001", "prompt": f"{long_prompt}\nAUTHORITATIVE: Return only ok."}
    ]
    alignment = [
        {"task_id": "duplicate", "prompt": "Return only ok."},
        {"task_id": "duplicate", "prompt": "Return only ok."},
        {"task_id": "Case / 3", "prompt": "Return only ok."},
    ]
    cases = [
        ("short_minimax", generic, "minimax-m3", [MINIMAX]),
        ("short_kimi", code, "kimi-k2p7-code", [KIMI]),
        ("full_minimax", generic, MINIMAX, [MINIMAX]),
        ("full_kimi", code, KIMI, [KIMI]),
        ("json_array", generic, json.dumps([MINIMAX, KIMI]), [MINIMAX]),
        ("comma_list", generic, f"{MINIMAX},{KIMI}", [MINIMAX]),
        ("space_list", generic, f"{MINIMAX} {KIMI}", [MINIMAX]),
        ("minimax_only", code, MINIMAX, [MINIMAX]),
        ("kimi_only", generic, KIMI, [KIMI]),
        ("minimax_kimi", generic, f"{MINIMAX},{KIMI}", [MINIMAX]),
        ("minimax_kimi_gemma", generic, f"{MINIMAX},{KIMI},{GEMMA}", [MINIMAX]),
        ("gemma_only_blocked", generic, GEMMA, [GEMMA]),
        ("one_unavailable", generic, f"{GEMMA},{MINIMAX}", [MINIMAX]),
        ("missing_allowlist", generic, None, []),
        ("empty_allowlist", generic, "", []),
        ("long_context", long_tasks, f"{MINIMAX},{KIMI}", [MINIMAX]),
        ("task_id_alignment", alignment, f"{MINIMAX},{KIMI}", [MINIMAX] * 3),
    ]
    records: list[dict[str, Any]] = []
    with Server(("0.0.0.0", 18992), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        for case in cases:
            records.append(run_case(args.image, root, *case))
        server.shutdown()
    shutil.rmtree(root, ignore_errors=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(records, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    failures = [record["name"] for record in records if not record["passed"]]
    print(json.dumps({"cases": len(records), "failures": failures}, sort_keys=True))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
