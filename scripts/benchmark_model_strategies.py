from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.benchmark_validators import normalize_text, validate_answer
from tokentriage.local_solvers import solve_deterministic
from tokentriage.models.local_gguf import LocalGGUFConfig, LocalGGUFSolver
from tokentriage.schemas import CandidateAnswer, Task


STRATEGIES: dict[str, tuple[int, tuple[float, ...]]] = {
    "deterministic_only": (1, (0.0,)),
    "phi_one_shot": (1, (0.0,)),
    "phi_self_consistency_2": (2, (0.0, 0.4)),
    "qwen15_one_shot": (1, (0.0,)),
    "qwen15_majority_3": (3, (0.0, 0.4, 0.8)),
    "qwen3_one_shot": (1, (0.0,)),
    "qwen3_self_consistency_2": (2, (0.0, 0.4)),
    "generic_one_shot": (1, (0.0,)),
    "generic_majority_3": (3, (0.0, 0.4, 0.8)),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark local model strategies against validator tasks")
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--strategy", choices=sorted(STRATEGIES), required=True)
    parser.add_argument("--model-path", type=Path, default=Path(""))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--n-ctx", type=int, default=2048)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--max-tokens", type=int, default=96)
    parser.add_argument("--timeout-s", type=float, default=18.0)
    args = parser.parse_args(argv)

    tasks = load_benchmark_tasks(args.tasks)
    records = run_strategy(
        tasks=tasks,
        strategy=args.strategy,
        model_path=args.model_path,
        n_ctx=args.n_ctx,
        threads=args.threads,
        max_tokens=args.max_tokens,
        timeout_s=args.timeout_s,
    )
    payload = {
        "tasks": records,
        "aggregate": aggregate_records(records),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload["aggregate"], ensure_ascii=False, indent=2, sort_keys=True))
    return 0


def load_benchmark_tasks(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("Benchmark tasks file must be a JSON array")
    return [item for item in payload if isinstance(item, dict)]


def run_strategy(
    tasks: list[dict[str, Any]],
    strategy: str,
    model_path: Path,
    n_ctx: int,
    threads: int,
    max_tokens: int,
    timeout_s: float,
) -> list[dict[str, Any]]:
    samples, temperatures = STRATEGIES[strategy]
    solver = None
    if strategy != "deterministic_only":
        solver = LocalGGUFSolver(
            LocalGGUFConfig(
                enabled=True,
                model_path=str(model_path),
                n_ctx=n_ctx,
                threads=threads,
                max_tokens=max_tokens,
                timeout_s=timeout_s,
                temperature=0.0,
            )
        )

    records: list[dict[str, Any]] = []
    for raw in tasks:
        records.append(run_task(raw, strategy, model_path, samples, temperatures, solver))
    return records


def run_task(
    raw: dict[str, Any],
    strategy: str,
    model_path: Path,
    samples: int,
    temperatures: tuple[float, ...],
    solver: LocalGGUFSolver | None,
) -> dict[str, Any]:
    task = Task(
        id=str(raw["task_id"]),
        prompt=str(raw["prompt"]),
        task_type=str(raw.get("category", "unknown")),
        raw=raw,
    )
    started = perf_counter()
    raw_answers: list[str] = []
    error_flags: list[str] = []

    if strategy == "deterministic_only":
        candidate = solve_deterministic(task)
        if candidate is not None:
            raw_answers.append(str(candidate.answer))
        else:
            error_flags.append("deterministic_no_answer")
    elif solver is not None:
        original_temp = solver.config.temperature
        for temperature in temperatures[:samples]:
            solver.config.temperature = temperature
            candidate = solver.solve(task)
            if candidate is None:
                error_flags.append(solver.last_error or "local_gguf_no_answer")
                raw_answers.append("")
            else:
                raw_answers.append(str(candidate.answer))
        solver.config.temperature = original_temp

    selected = select_answer(raw_answers, raw.get("validator", {}))
    validation = validate_answer(selected, raw.get("validator", {}))
    latency = round(perf_counter() - started, 4)
    normalized_non_empty = [normalize_text(answer) for answer in raw_answers if str(answer).strip()]
    disagreement = len(set(normalized_non_empty)) > 1
    timeout = any("timeout" in flag for flag in error_flags)

    return {
        "task_id": task.id,
        "category": task.task_type,
        "strategy": strategy,
        "model_path_basename": model_path.name if str(model_path) else "",
        "prompt_length": len(task.prompt),
        "raw_candidate_answers": raw_answers,
        "selected_answer": selected,
        "validator_passed": validation.passed,
        "validator_reasons": validation.reasons,
        "latency_seconds": latency,
        "timeout": timeout,
        "error_flags": error_flags,
        "disagreement": disagreement,
    }


def select_answer(raw_answers: list[str], validator: dict[str, Any]) -> str:
    non_empty = [answer.strip() for answer in raw_answers if answer.strip()]
    if not non_empty:
        return ""

    counts: dict[str, int] = {}
    normalized_to_answer: dict[str, str] = {}
    for answer in non_empty:
        normalized = normalize_text(answer)
        counts[normalized] = counts.get(normalized, 0) + 1
        normalized_to_answer.setdefault(normalized, answer)
    majority, count = max(counts.items(), key=lambda item: item[1])
    if count > len(non_empty) / 2:
        return normalized_to_answer[majority]

    for answer in non_empty:
        if validate_answer(answer, validator).passed:
            return answer
    return min(non_empty, key=len)


def aggregate_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(records)
    passed = sum(1 for record in records if record["validator_passed"])
    valid_outputs = sum(1 for record in records if str(record["selected_answer"]).strip())
    latencies = [float(record["latency_seconds"]) for record in records]
    by_category: dict[str, dict[str, int]] = {}
    failures_by_category: dict[str, int] = {}
    timeouts = sum(1 for record in records if record["timeout"])

    for record in records:
        category = str(record["category"])
        stats = by_category.setdefault(category, {"total": 0, "correct": 0})
        stats["total"] += 1
        if record["validator_passed"]:
            stats["correct"] += 1
        else:
            failures_by_category[category] = failures_by_category.get(category, 0) + 1

    accuracy_by_category = {
        category: {
            **stats,
            "accuracy": stats["correct"] / stats["total"] if stats["total"] else 0.0,
        }
        for category, stats in by_category.items()
    }
    avg_latency = sum(latencies) / total if total else 0.0
    p50_latency = percentile(latencies, 50)
    p95_latency = percentile(latencies, 95)
    accuracy = passed / total if total else 0.0
    timeout_rate = timeouts / total if total else 0.0
    estimated_max_tasks = int(600 / avg_latency) if avg_latency > 0 else 0
    return {
        "total_tasks": total,
        "total_accuracy": accuracy,
        "accuracy_by_category": accuracy_by_category,
        "valid_output_rate": valid_outputs / total if total else 0.0,
        "avg_latency": avg_latency,
        "p50_latency": p50_latency,
        "p95_latency": p95_latency,
        "timeout_rate": timeout_rate,
        "failures_by_category": failures_by_category,
        "estimated_max_tasks_in_10_minutes": estimated_max_tasks,
        "accuracy_per_second": accuracy / avg_latency if avg_latency > 0 else 0.0,
        "recommendation": recommendation(accuracy, timeout_rate, p95_latency),
    }


def percentile(values: list[float], pct: int) -> float:
    if not values:
        return 0.0
    if len(values) == 1:
        return values[0]
    sorted_values = sorted(values)
    index = (len(sorted_values) - 1) * (pct / 100)
    lower = int(index)
    upper = min(lower + 1, len(sorted_values) - 1)
    weight = index - lower
    return sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight


def recommendation(accuracy: float, timeout_rate: float, p95_latency: float) -> str:
    if timeout_rate > 0.10 or p95_latency > 18:
        return "too_slow"
    if accuracy >= 0.85:
        return "viable"
    if accuracy >= 0.65:
        return "risky"
    return "too_inaccurate"


if __name__ == "__main__":
    raise SystemExit(main())
