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

VALID_TASKS = [
    {"task_id": "safe-math", "prompt": "What is 2 + 2?"},
    {"task_id": "remote-task", "prompt": "Name the capital of Mongolia."},
]
HOOK_TASKS = [
    {"task_id": "force-failure", "prompt": "Force the evaluator-only failure."},
    {"task_id": "later-task", "prompt": "This task must still run."},
]


class SlowHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        time.sleep(300)

    def log_message(self, format: str, *args: object) -> None:
        return None


class ReusableServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run output-safe Docker failure matrix")
    parser.add_argument("--image", required=True)
    parser.add_argument("--credential-env-file", type=Path, default=None)
    parser.add_argument("--workdir", type=Path, default=Path("/tmp/tokentriage-output-matrix"))
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.workdir.resolve()
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    records: list[dict[str, Any]] = []

    records.append(run_case(args.image, root, "no_network", VALID_TASKS, network="none"))
    records.append(run_case(args.image, root, "missing_credentials", VALID_TASKS))
    records.append(
        run_case(
            args.image,
            root,
            "invalid_credentials",
            VALID_TASKS,
            env={
                "FIREWORKS_API_KEY": "invalid-test-key",
                "FIREWORKS_BASE_URL": "https://api.fireworks.ai/inference/v1",
                "ALLOWED_MODELS": "accounts/fireworks/models/kimi-k2p7-code",
                "FIREWORKS_MODEL": "accounts/fireworks/models/kimi-k2p7-code",
            },
        )
    )
    records.append(
        run_case(
            args.image,
            root,
            "missing_base_url",
            VALID_TASKS,
            env={
                "FIREWORKS_API_KEY": "invalid-test-key",
                "ALLOWED_MODELS": "accounts/fireworks/models/kimi-k2p7-code",
                "FIREWORKS_MODEL": "accounts/fireworks/models/kimi-k2p7-code",
            },
        )
    )
    records.append(
        run_case(
            args.image,
            root,
            "unreachable_endpoint",
            VALID_TASKS,
            env={
                "FIREWORKS_API_KEY": "invalid-test-key",
                "FIREWORKS_BASE_URL": "http://127.0.0.1:9",
                "ALLOWED_MODELS": "accounts/fireworks/models/kimi-k2p7-code",
                "FIREWORKS_MODEL": "accounts/fireworks/models/kimi-k2p7-code",
            },
        )
    )
    if args.credential_env_file is not None:
        records.append(
            run_case(
                args.image,
                root,
                "credentialed_minimal_env",
                VALID_TASKS,
                env_file=args.credential_env_file.resolve(),
                timeout_s=180,
            )
        )

    hook = Path(__file__).resolve().parents[1] / "tests" / "runtime_failure_hook.py"
    for hook_mode in ("task", "parser_error", "timeout"):
        records.append(
            run_case(
                args.image,
                root,
                f"forced_{hook_mode}",
                HOOK_TASKS,
                env={"FAILURE_HOOK": hook_mode},
                entrypoint="python",
                extra_mounts=[(hook, Path("/app/runtime_failure_hook.py"), True)],
                command=["/app/runtime_failure_hook.py"],
            )
        )

    records.extend(run_input_cases(args.image, root))
    records.append(run_case(args.image, root, "missing_output_parent", VALID_TASKS, create_output=False))
    records.append(run_case(args.image, root, "read_only_output", VALID_TASKS, output_read_only=True))
    records.append(run_case(args.image, root, "reduced_memory_48m", VALID_TASKS, memory="48m"))
    records.append(run_kill_case(args.image, root))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(records, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    failed = [record["name"] for record in records if not expected(record)]
    print(json.dumps({"cases": len(records), "failed_expectations": failed}, sort_keys=True))
    return 1 if failed else 0


def run_input_cases(image: str, root: Path) -> list[dict[str, Any]]:
    cases: list[tuple[str, Any]] = [
        ("empty_input", []),
        ("malformed_json", "{invalid"),
        ("top_level_object", {"tasks": VALID_TASKS}),
        ("missing_task_id", [{"prompt": "missing"}]),
        ("duplicate_task_id", [VALID_TASKS[0], VALID_TASKS[0]]),
        ("invalid_task_structure", [42]),
    ]
    return [run_case(image, root, name, payload) for name, payload in cases]


def run_case(
    image: str,
    root: Path,
    name: str,
    payload: Any,
    *,
    env: dict[str, str] | None = None,
    env_file: Path | None = None,
    network: str | None = None,
    memory: str = "4g",
    create_output: bool = True,
    output_read_only: bool = False,
    entrypoint: str | None = None,
    extra_mounts: list[tuple[Path, Path, bool]] | None = None,
    command: list[str] | None = None,
    timeout_s: int = 130,
) -> dict[str, Any]:
    case = root / name
    input_dir = case / "input"
    output_dir = case / "output"
    input_dir.mkdir(parents=True)
    if create_output:
        output_dir.mkdir(parents=True)
    task_path = input_dir / "tasks.json"
    if isinstance(payload, str):
        task_path.write_text(payload + "\n", encoding="utf-8")
    else:
        task_path.write_text(json.dumps(payload) + "\n", encoding="utf-8")

    container_name = f"tokentriage-matrix-{name}".replace("_", "-")
    subprocess.run(["docker", "rm", "-f", container_name], capture_output=True, check=False)
    cmd = [
        "docker",
        "run",
        "--name",
        container_name,
        "--platform",
        "linux/amd64",
        "--memory",
        memory,
        "--cpus",
        "2",
        "-v",
        f"{input_dir}:/input:ro",
        "-v",
        f"{output_dir}:/output{'/:ro' if output_read_only else ''}",
    ]
    if network:
        cmd.extend(["--network", network])
    if env_file:
        cmd.extend(["--env-file", str(env_file)])
    for key, value in (env or {}).items():
        cmd.extend(["-e", f"{key}={value}"])
    for source, target, read_only in extra_mounts or []:
        cmd.extend(["-v", f"{source}:{target}{':ro' if read_only else ''}"])
    if entrypoint:
        cmd.extend(["--entrypoint", entrypoint])
    cmd.append(image)
    cmd.extend(command or [])

    started_at = datetime.now(UTC)
    started = time.monotonic()
    timed_out = False
    try:
        completed = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s, check=False)
        exit_code = completed.returncode
        stdout = completed.stdout
        stderr = completed.stderr
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        exit_code = 124
        stdout = str(exc.stdout or "")
        stderr = str(exc.stderr or "")
        subprocess.run(["docker", "stop", "-t", "1", container_name], capture_output=True)
    wall = time.monotonic() - started
    state = inspect_state(container_name)
    subprocess.run(["docker", "rm", "-f", container_name], capture_output=True)
    record = build_record(name, cmd, started_at, wall, exit_code, output_dir, state)
    record.update({"timed_out": timed_out, "stdout": stdout[-2000:], "stderr": stderr[-2000:]})
    return record


def run_kill_case(image: str, root: Path) -> dict[str, Any]:
    with ReusableServer(("0.0.0.0", 18081), SlowHandler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        case = root / "kill_checkpoint"
        input_dir = case / "input"
        output_dir = case / "output"
        input_dir.mkdir(parents=True)
        output_dir.mkdir(parents=True)
        (input_dir / "tasks.json").write_text(json.dumps(VALID_TASKS) + "\n", encoding="utf-8")
        name = "tokentriage-matrix-kill-checkpoint"
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
        cmd = [
            "docker", "run", "-d", "--name", name, "--platform", "linux/amd64",
            "--memory", "4g", "--cpus", "2",
            "-v", f"{input_dir}:/input:ro", "-v", f"{output_dir}:/output",
            "-e", "FIREWORKS_API_KEY=invalid-test-key",
            "-e", "FIREWORKS_BASE_URL=http://host.docker.internal:18081",
            "-e", "ALLOWED_MODELS=accounts/fireworks/models/kimi-k2p7-code",
            "-e", "FIREWORKS_MODEL=accounts/fireworks/models/kimi-k2p7-code",
            image,
        ]
        started_at = datetime.now(UTC)
        started = time.monotonic()
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        results = output_dir / "results.json"
        for _ in range(50):
            if valid_json(results):
                break
            time.sleep(0.1)
        time.sleep(1)
        subprocess.run(["docker", "stop", "-t", "1", name], capture_output=True)
        wall = time.monotonic() - started
        state = inspect_state(name)
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
        server.shutdown()
        return build_record("kill_checkpoint", cmd, started_at, wall, state.get("exit_code", 0), output_dir, state)


def inspect_state(name: str) -> dict[str, Any]:
    completed = subprocess.run(
        ["docker", "inspect", name, "--format", "{{json .State}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        return {}
    state = json.loads(completed.stdout)
    return {
        "running": state.get("Running"),
        "exit_code": state.get("ExitCode"),
        "oom_killed": state.get("OOMKilled"),
        "error": state.get("Error"),
    }


def build_record(
    name: str,
    cmd: list[str],
    started_at: datetime,
    wall: float,
    exit_code: int,
    output_dir: Path,
    state: dict[str, Any],
) -> dict[str, Any]:
    results = output_dir / "results.json"
    payload: Any = None
    if valid_json(results):
        payload = json.loads(results.read_text(encoding="utf-8"))
    listing = []
    if output_dir.exists():
        listing = sorted(
            {"name": path.name, "size": path.stat().st_size, "mtime": path.stat().st_mtime}
            for path in output_dir.iterdir()
        )
    return {
        "name": name,
        "command": redact_command(cmd),
        "start_time": started_at.isoformat(),
        "end_time": datetime.now(UTC).isoformat(),
        "wall_time_s": round(wall, 3),
        "exit_code": exit_code,
        "container_state": state,
        "output_listing": listing,
        "results_exists": results.exists(),
        "results_valid_json": payload is not None,
        "row_count": len(payload) if isinstance(payload, list) else None,
        "exact_public_schema": isinstance(payload, list)
        and all(isinstance(row, dict) and set(row) == {"task_id", "answer"} for row in payload),
        "diagnostics_exists": (output_dir / "diagnostics.jsonl").exists(),
    }


def valid_json(path: Path) -> bool:
    try:
        json.loads(path.read_text(encoding="utf-8"))
        return True
    except (OSError, json.JSONDecodeError):
        return False


def redact_command(cmd: list[str]) -> list[str]:
    redacted: list[str] = []
    for value in cmd:
        if value.startswith("FIREWORKS_API_KEY="):
            redacted.append("FIREWORKS_API_KEY=<redacted>")
        else:
            redacted.append(value)
    return redacted


def expected(record: dict[str, Any]) -> bool:
    invalid_input = {
        "malformed_json", "top_level_object", "missing_task_id",
        "invalid_task_structure",
    }
    if record["name"] in invalid_input:
        return record["exit_code"] == 2 and not record["results_exists"]
    if record["name"] == "read_only_output":
        return record["exit_code"] == 3 and not record["results_exists"]
    if record["name"] == "kill_checkpoint":
        return record["results_valid_json"] and record["exact_public_schema"]
    expected_rows = 0 if record["name"] == "empty_input" else 2
    return (
        record["exit_code"] == 0
        and record["results_valid_json"]
        and record["exact_public_schema"]
        and record["row_count"] == expected_rows
    )


if __name__ == "__main__":
    raise SystemExit(main())
