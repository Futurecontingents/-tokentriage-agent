from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# ruff: noqa: E402

from scripts.benchmark_model_strategies import (
    load_benchmark_tasks,
    task_category,
    task_validator,
)
from tokentriage.benchmark_validators import validate_answer as validate_benchmark_answer
from tokentriage.config import Settings
from tokentriage.router import TokenEfficientRouter
from tokentriage.schemas import Task

ARCHITECTURES = ("h1", "h2", "h3", "h6", "h7", "h8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Truth-isolated hybrid architecture benchmark")
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--architecture", choices=ARCHITECTURES, required=True)
    parser.add_argument("--model-path", default="")
    parser.add_argument("--local-policy", default="qwen15_fast")
    parser.add_argument("--allow-remote", action="store_true")
    parser.add_argument("--accept-checked-local", action="store_true")
    parser.add_argument("--local-samples", type=positive_int, choices=range(1, 6), default=None)
    parser.add_argument("--limit", type=positive_int, default=None)
    args = parser.parse_args(argv)

    settings = settings_for(args)
    raw_tasks = load_benchmark_tasks(args.tasks)
    if args.limit is not None:
        raw_tasks = raw_tasks[: args.limit]
    router = TokenEfficientRouter(settings)
    records: list[dict[str, Any]] = []
    for raw in raw_tasks:
        task = Task(
            id=str(raw["task_id"]),
            prompt=str(raw["prompt"]),
            # Deliberately withhold evaluator-only category labels: production
            # classifies from the task text before applying a local policy.
            task_type="unknown",
            raw={},
        )
        started = perf_counter()
        result = router.solve_task(task, mode="router")
        strict = validate_benchmark_answer(result.answer, task_validator(raw))
        records.append(
            {
                "task_id": task.id,
                "category": task_category(raw),
                "answer": result.answer,
                "route": result.route,
                "strict_correct": strict.passed,
                "strict_reasons": strict.reasons,
                "contract_valid": bool(result.metadata.get("proof_level") != "rejected"),
                "proof_level": result.metadata.get("proof_level", "unknown"),
                "attempts": result.metadata.get("attempts", []),
                "remote_attempts": result.metadata.get("remote_attempts", []),
                "latency_seconds": round(perf_counter() - started, 4),
            }
        )
    payload = {
        "architecture": args.architecture,
        "settings": {
            "hybrid_mode": settings.hybrid_mode,
            "local_samples": settings.hybrid_local_samples,
            "local_repair": settings.hybrid_enable_local_repair,
            "accept_checked_local": settings.hybrid_accept_checked_local,
            "allow_remote": settings.allow_remote,
            "model_path": settings.local_model_path,
        },
        "aggregate": aggregate(records),
        "records": records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["aggregate"], ensure_ascii=False, sort_keys=True))
    return 0


def settings_for(args: argparse.Namespace) -> Settings:
    settings = Settings()
    settings.accuracy_mode = True
    settings.enable_local_gguf = bool(args.model_path)
    settings.local_model_path = str(args.model_path)
    settings.local_model_policy = str(args.local_policy)
    settings.allow_remote = bool(args.allow_remote)
    settings.hybrid_accept_checked_local = bool(args.accept_checked_local)
    if args.architecture == "h1":
        settings.hybrid_mode = "local_first"
    elif args.architecture == "h2":
        settings.hybrid_mode = "multi_role"
        settings.hybrid_enable_local_repair = True
    elif args.architecture == "h3":
        settings.hybrid_mode = "self_consistency"
        settings.hybrid_local_samples = args.local_samples or 3
    elif args.architecture == "h6":
        settings.hybrid_mode = "verifier_gate"
    elif args.architecture == "h7":
        settings.hybrid_mode = "adaptive"
        settings.hybrid_enable_remote_review = True
    else:
        settings.hybrid_mode = "adaptive"
        settings.hybrid_enable_local_repair = True
        settings.hybrid_local_samples = 3
    return settings


def aggregate(records: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(records)
    routes = Counter(str(record["route"]) for record in records)
    proofs = Counter(str(record["proof_level"]) for record in records)
    strict = sum(bool(record["strict_correct"]) for record in records)
    return {
        "total": total,
        "strict_correct": strict,
        "strict_accuracy": strict / total if total else 0.0,
        "routes": dict(routes),
        "proof_levels": dict(proofs),
        "remote_calls": sum(record["route"] == "remote_fireworks" for record in records),
        "local_verified": sum(record["route"] == "local_gguf_verified" for record in records),
        "p95_latency_seconds": percentile([float(record["latency_seconds"]) for record in records], 0.95),
    }


def percentile(values: list[float], quantile: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, int((len(ordered) - 1) * quantile))
    return round(ordered[index], 4)


def positive_int(raw: str) -> int:
    value = int(raw)
    if value <= 0:
        raise argparse.ArgumentTypeError("value must be > 0")
    return value


if __name__ == "__main__":
    raise SystemExit(main())
