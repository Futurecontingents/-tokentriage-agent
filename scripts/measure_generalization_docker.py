#!/usr/bin/env python3
"""Repeat constrained linux/amd64 measurements for the tournament runtime image."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import statistics
import subprocess
import tempfile
import threading
import time
from pathlib import Path

DEFAULT_BENCH = Path(
    "/Users/namem/Documents/tokentriage-agent-local-super-router/"
    "reports/redteam_v2/new_independent_benchmark.jsonl"
)


def percentile(values: list[float], quantile: float) -> float:
    ordered = sorted(values)
    index = (len(ordered) - 1) * quantile
    low, high = int(index), min(int(index) + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (index - low)


def parse_mib(value: str) -> float | None:
    left = value.split("/", 1)[0].strip()
    units = {"B": 1 / 1024**2, "KiB": 1 / 1024, "MiB": 1, "GiB": 1024}
    for unit, multiplier in units.items():
        if left.endswith(unit):
            try:
                return float(left[: -len(unit)]) * multiplier
            except ValueError:
                return None
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--benchmark", type=Path, default=DEFAULT_BENCH)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--runs", type=int, default=12)
    parser.add_argument("--batch", type=int, default=500)
    args = parser.parse_args()
    tasks: list[dict[str, str]] = []
    with args.benchmark.open(encoding="utf-8") as handle:
        for line in handle:
            item = json.loads(line)
            if not item.get("should_abstain", False):
                tasks.append({"task_id": str(item["task_id"]), "prompt": str(item["prompt"])})
            if len(tasks) == args.batch:
                break
    if len(tasks) != args.batch:
        raise ValueError(f"benchmark supplied only {len(tasks)} answerable tasks")

    measurements: list[dict[str, object]] = []
    with tempfile.TemporaryDirectory(prefix="tokentriage-tournament-docker-") as temp:
        root = Path(temp)
        input_dir, output_dir = root / "input", root / "output"
        input_dir.mkdir()
        output_dir.mkdir()
        (input_dir / "tasks.json").write_text(
            json.dumps(tasks, ensure_ascii=False), encoding="utf-8"
        )
        for index in range(args.runs):
            name = f"tokentriage-tournament-{index}-{time.time_ns()}"
            shutil.rmtree(output_dir)
            output_dir.mkdir()
            command = [
                "docker", "run", "-d", "--name", name, "--platform", "linux/amd64",
                "--network", "none", "--memory", "4g", "--cpus", "2",
                "-e", "ALLOW_REMOTE=false", "-e", "ACCURACY_MODE=true",
                "-v", f"{input_dir}:/input:ro", "-v", f"{output_dir}:/output",
                "--entrypoint", "sh", args.image, "-c",
                "python -m tokentriage.main & pid=$!; peak=0; "
                "while kill -0 $pid 2>/dev/null; do "
                "rss=$(awk '/VmRSS/{print $2}' /proc/$pid/status 2>/dev/null); "
                "[ -n \"$rss\" ] && [ \"$rss\" -gt \"$peak\" ] && peak=$rss; "
                "sleep 0.01; done; wait $pid; code=$?; "
                "echo $peak > /output/peak_rss_kib.txt; exit $code",
            ]
            started = time.perf_counter()
            container_id = subprocess.check_output(command, text=True).strip()
            memory_samples: list[float] = []
            stop = threading.Event()

            def sample(
                stop_event: threading.Event = stop,
                container_name: str = name,
                samples: list[float] = memory_samples,
            ) -> None:
                while not stop_event.is_set():
                    result = subprocess.run(
                        [
                            "docker",
                            "stats",
                            "--no-stream",
                            "--format",
                            "{{.MemUsage}}",
                            container_name,
                        ],
                        text=True,
                        capture_output=True,
                        check=False,
                    )
                    if result.returncode == 0 and result.stdout.strip():
                        value = parse_mib(result.stdout.strip())
                        if value is not None:
                            samples.append(value)
                    time.sleep(0.01)

            thread = threading.Thread(target=sample, daemon=True)
            thread.start()
            exit_code = int(
                subprocess.check_output(["docker", "wait", container_id], text=True).strip()
            )
            stop.set()
            thread.join(timeout=2)
            elapsed = time.perf_counter() - started
            inspect = json.loads(
                subprocess.check_output(["docker", "inspect", container_id], text=True)
            )[0]
            subprocess.run(
                ["docker", "rm", container_id], check=True, stdout=subprocess.DEVNULL
            )
            output_path = output_dir / "results.json"
            output = (
                json.loads(output_path.read_text(encoding="utf-8"))
                if output_path.is_file()
                else []
            )
            output_sha256 = (
                hashlib.sha256(output_path.read_bytes()).hexdigest()
                if output_path.is_file()
                else None
            )
            peak_path = output_dir / "peak_rss_kib.txt"
            internal_peak = (
                float(peak_path.read_text(encoding="utf-8").strip()) / 1024
                if peak_path.is_file()
                else None
            )
            measurements.append(
                {
                    "run": index + 1,
                    "elapsed_s": elapsed,
                    "exit_code": exit_code,
                    "peak_rss_mib_sampled": max(memory_samples) if memory_samples else None,
                    "peak_rss_mib_internal_proc": internal_peak,
                    "memory_samples": len(memory_samples),
                    "output_rows": len(output),
                    "output_sha256": output_sha256,
                    "schema_valid": len(output) == args.batch
                    and all(
                        set(item) == {"task_id", "answer"}
                        and isinstance(item["answer"], str)
                        for item in output
                    ),
                    "started_at": inspect["State"]["StartedAt"],
                    "finished_at": inspect["State"]["FinishedAt"],
                }
            )

    image = json.loads(
        subprocess.check_output(
            ["docker", "image", "inspect", args.image], text=True
        )
    )[0]
    elapsed_values = [float(row["elapsed_s"]) for row in measurements]
    rss_values = [
        float(row["peak_rss_mib_internal_proc"])
        for row in measurements
        if row["peak_rss_mib_internal_proc"] is not None
    ]
    summary = {
        "image": args.image,
        "image_id": image["Id"],
        "repo_digests": image.get("RepoDigests", []),
        "image_size_bytes": image["Size"],
        "platform": f"{image['Os']}/{image['Architecture']}",
        "limits": {"cpus": 2, "memory_gib": 4, "network": "none", "runtime_s": 600},
        "benchmark": str(args.benchmark),
        "batch_tasks": args.batch,
        "runs": args.runs,
        "first_run_cold_proxy_s": elapsed_values[0],
        "warm_run_p50_s": percentile(elapsed_values[1:], 0.50),
        "warm_run_p95_s": percentile(elapsed_values[1:], 0.95),
        "all_run_p50_s": percentile(elapsed_values, 0.50),
        "all_run_p95_s": percentile(elapsed_values, 0.95),
        "peak_rss_mib_internal_proc": max(rss_values) if rss_values else None,
        "all_exits_zero": all(int(row["exit_code"]) == 0 for row in measurements),
        "all_outputs_valid": all(bool(row["schema_valid"]) for row in measurements),
        "unique_output_hashes": sorted(
            {str(row["output_sha256"]) for row in measurements}
        ),
        "repeated_run_agreement": len(
            {str(row["output_sha256"]) for row in measurements}
        )
        == 1,
        "elapsed_mean_s": statistics.mean(elapsed_values),
        "candidate_scope": "frozen production/super-router runtime; A6 research parser is not packaged or promoted",
        "cold_proxy_limitation": "Host and VM page caches were not dropped.",
        "measurements": measurements,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                key: summary[key]
                for key in (
                    "runs",
                    "all_run_p95_s",
                    "peak_rss_mib_internal_proc",
                    "all_exits_zero",
                    "all_outputs_valid",
                    "repeated_run_agreement",
                )
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
