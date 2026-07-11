from __future__ import annotations

import argparse
import json
import shutil
import socketserver
import subprocess
import threading
import time
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

KIMI = "accounts/fireworks/models/kimi-k2p6"
GLM = "accounts/fireworks/models/glm-5p1"
DEEPSEEK = "accounts/fireworks/models/deepseek-v4-pro"
REMOTE_TASK = [{"task_id": "remote-1", "prompt": "Name the capital of Mongolia."}]


class RecordingHandler(BaseHTTPRequestHandler):
    requests: list[dict[str, Any]] = []

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            payload = {}
        type(self).requests.append(payload if isinstance(payload, dict) else {})
        body = json.dumps(
            {
                "choices": [{"message": {"content": "Ulaanbaatar"}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
            }
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return None


class ReusableServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the seven M9 allowlist certification cases")
    parser.add_argument("--image", required=True)
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def _read_output(path: Path, expected_ids: list[str]) -> tuple[bool, bool, int | None]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False, False, None
    schema = isinstance(payload, list) and all(
        isinstance(row, dict) and set(row) == {"task_id", "answer"} for row in payload
    )
    ordered = schema and [row["task_id"] for row in payload] == expected_ids
    return schema, bool(ordered), len(payload) if isinstance(payload, list) else None


def _run_case(
    image: str,
    root: Path,
    name: str,
    *,
    allowed_models: str | None,
    explicit_model: str = "",
) -> dict[str, Any]:
    case = root / name
    input_dir = case / "input"
    output_dir = case / "output"
    input_dir.mkdir(parents=True)
    output_dir.mkdir()
    (input_dir / "tasks.json").write_text(json.dumps(REMOTE_TASK) + "\n", encoding="utf-8")

    env = {
        "FIREWORKS_API_KEY": "m9-mock-key",
        "FIREWORKS_BASE_URL": "http://host.docker.internal:18082/v1",
        "DIAGNOSTICS_PATH": "/output/diagnostics.jsonl",
    }
    if allowed_models is not None:
        env["ALLOWED_MODELS"] = allowed_models
    if explicit_model:
        env["FIREWORKS_MODEL"] = explicit_model

    container_name = f"tokentriage-m9-allowlist-{name}".replace("_", "-")
    subprocess.run(["docker", "rm", "-f", container_name], capture_output=True, check=False)
    command = [
        "docker",
        "run",
        "--name",
        container_name,
        "--platform",
        "linux/amd64",
        "--memory",
        "4g",
        "--cpus",
        "2",
        "--add-host",
        "host.docker.internal:host-gateway",
        "-v",
        f"{input_dir}:/input:ro",
        "-v",
        f"{output_dir}:/output",
    ]
    for key, value in env.items():
        command.extend(["-e", f"{key}={value}"])
    command.append(image)
    started = time.monotonic()
    started_at = datetime.now(UTC).isoformat()
    completed = subprocess.run(command, capture_output=True, text=True, timeout=60, check=False)
    wall_time_s = round(time.monotonic() - started, 3)
    state = subprocess.run(
        ["docker", "inspect", container_name, "--format", "{{json .State}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    subprocess.run(["docker", "rm", "-f", container_name], capture_output=True, check=False)
    try:
        container_state = json.loads(state.stdout)
    except json.JSONDecodeError:
        container_state = {}
    schema_valid, ordered_output, rows = _read_output(output_dir / "results.json", ["remote-1"])
    return {
        "case_name": name,
        "image": image,
        "allowed_models": [] if allowed_models is None else [item for item in allowed_models.split(",") if item],
        "remote_configuration": "local_mock_endpoint",
        "input_batch_size": 1,
        "failure_injection": "none" if allowed_models else "empty_or_missing_allowlist",
        "deadline_profile": "default 570s global / 30s reserve",
        "expected_exit": 0,
        "actual_exit": completed.returncode,
        "expected_output_rows": 1,
        "actual_output_rows": rows,
        "schema_valid": schema_valid,
        "ordered_output": ordered_output,
        "diagnostics_rows": 0,
        "route_counts": {},
        "selected_model_counts": {},
        "deadline_fallbacks": 0,
        "token_usage": {},
        "wall_time_s": wall_time_s,
        "peak_memory_mib": None,
        "peak_memory_note": "not sampled for this short mock case; container limited to 4 GiB and 2 CPUs",
        "oom_killed": bool(container_state.get("OOMKilled", False)),
        "checkpoint_valid": schema_valid,
        "artifact_path": str(case),
        "started_at": started_at,
        "stderr_tail": completed.stderr[-1000:],
    }


def main() -> int:
    args = parse_args()
    root = args.workdir.resolve()
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    variants = [
        ("allowlist_kimi_glm", f"{KIMI},{GLM}", ""),
        ("allowlist_kimi_deepseek", f"{KIMI},{DEEPSEEK}", ""),
        ("allowlist_glm_only", GLM, ""),
        ("allowlist_deepseek_only", DEEPSEEK, ""),
        ("allowlist_empty", "", ""),
        ("allowlist_missing", None, ""),
        ("explicit_model_outside_allowlist", KIMI, GLM),
    ]
    records: list[dict[str, Any]] = []
    with ReusableServer(("0.0.0.0", 18082), RecordingHandler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        for name, allowed, explicit in variants:
            before = len(RecordingHandler.requests)
            record = _run_case(args.image, root, name, allowed_models=allowed, explicit_model=explicit)
            requests = RecordingHandler.requests[before:]
            models = [str(request.get("model", "")) for request in requests]
            record["selected_model_counts"] = {
                model: models.count(model) for model in sorted(set(models)) if model
            }
            permitted = set(record["allowed_models"])
            expected_requests = 0 if name in {
                "allowlist_empty", "allowlist_missing", "explicit_model_outside_allowlist"
            } else 1
            record["pass"] = (
                record["actual_exit"] == 0
                and record["actual_output_rows"] == 1
                and record["schema_valid"]
                and record["ordered_output"]
                and len(models) == expected_requests
                and all(model in permitted for model in models)
                and not record["oom_killed"]
            )
            record["failure_reason"] = "" if record["pass"] else "unexpected exit, output, request count, model, or OOM state"
            records.append(record)
        server.shutdown()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(records, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"cases": len(records), "failed": [r["case_name"] for r in records if not r["pass"]]}))
    return 1 if any(not record["pass"] for record in records) else 0


if __name__ == "__main__":
    raise SystemExit(main())
