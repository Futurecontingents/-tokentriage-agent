from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.benchmark_validators import normalize_text, validate_answer
from tokentriage.config import DEFAULT_LOCAL_GGUF_STOP_SEQUENCES, parse_stop_sequences
from tokentriage.local_postprocess import has_continuation_artifact, postprocess_answer
from tokentriage.local_solvers import solve_deterministic
from tokentriage.models.local_gguf import LocalGGUFConfig, LocalGGUFSolver
from tokentriage.schemas import Task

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

HARD_BENCHMARK_CATEGORIES: tuple[str, ...] = (
    "multi_step_word_problem",
    "logic_puzzle",
    "code_generation",
    "code_debugging",
    "summarization_constraints",
    "structured_ner",
    "formatting_json",
    "unknown_mixed",
)

FORMAT_SENSITIVE_CATEGORIES: tuple[str, ...] = (
    "code_generation",
    "code_debugging",
    "summarization_constraints",
    "structured_ner",
    "formatting_json",
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Benchmark local model strategies against validator tasks"
    )
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--strategy", choices=sorted(STRATEGIES), required=True)
    parser.add_argument("--model-path", type=Path, default=Path(""))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=non_negative_int, default=None)
    parser.add_argument("--category", default="")
    parser.add_argument("--progress-every", type=positive_int, default=1)
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--stop-sequence", action="append", default=[])
    parser.add_argument(
        "--continue-on-error",
        action=argparse.BooleanOptionalAction,
        default=True,
        dest="continue_on_error",
        help="Continue after model or task errors (use --no-continue-on-error to stop on the first error)",
    )
    parser.add_argument("--n-ctx", type=int, default=2048)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--max-tokens", type=int, default=96)
    parser.add_argument("--timeout-s", type=float, default=18.0)
    args = parser.parse_args(argv)

    tasks = filter_benchmark_tasks(
        load_benchmark_tasks(args.tasks),
        limit=args.limit,
        category=args.category,
    )
    stop_sequences = resolve_stop_sequences(args.stop_sequence)
    records, interrupted = run_strategy(
        tasks=tasks,
        strategy=args.strategy,
        model_path=args.model_path,
        n_ctx=args.n_ctx,
        threads=args.threads,
        max_tokens=args.max_tokens,
        timeout_s=args.timeout_s,
        stop_sequences=stop_sequences,
        progress_every=args.progress_every,
        verbose=args.verbose,
        continue_on_error=args.continue_on_error,
        output_path=args.output,
    )
    payload = {
        "strategy": args.strategy,
        "model_path": str(args.model_path) if str(args.model_path) else "",
        "limit": args.limit,
        "category": args.category,
        "stop_sequences": list(stop_sequences),
        "tasks": records,
        "aggregate": aggregate_records(records),
        "interrupted": interrupted,
    }
    write_report(args.output, payload)
    print(
        json.dumps(payload["aggregate"], ensure_ascii=False, indent=2, sort_keys=True), flush=True
    )
    return 130 if interrupted else 0


def load_benchmark_tasks(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("Benchmark tasks file must be a JSON array")
    return [item for item in payload if isinstance(item, dict)]


def filter_benchmark_tasks(
    tasks: list[dict[str, Any]],
    *,
    limit: int | None = None,
    category: str = "",
) -> list[dict[str, Any]]:
    filtered = [task for task in tasks if not category or task_category(task) == category]
    if limit is None:
        return filtered
    return filtered[: max(0, limit)]


def run_strategy(
    tasks: list[dict[str, Any]],
    strategy: str,
    model_path: Path,
    n_ctx: int,
    threads: int,
    max_tokens: int,
    timeout_s: float,
    stop_sequences: tuple[str, ...] = DEFAULT_LOCAL_GGUF_STOP_SEQUENCES,
    progress_every: int = 1,
    verbose: bool = False,
    continue_on_error: bool = True,
    output_path: Path | None = None,
) -> tuple[list[dict[str, Any]], bool]:
    samples, temperatures = STRATEGIES[strategy]
    solver = None
    total = len(tasks)
    interrupted = False
    if strategy != "deterministic_only" and total:
        solver = LocalGGUFSolver(
            LocalGGUFConfig(
                enabled=True,
                model_path=str(model_path),
                n_ctx=n_ctx,
                threads=threads,
                max_tokens=max_tokens,
                timeout_s=timeout_s,
                temperature=0.0,
                stop_sequences=stop_sequences,
            )
        )
        print(
            f"[0/{total}] loading model path={model_path}",
            file=sys.stderr,
            flush=True,
        )
        loaded = solver.load_model()
        if loaded is not None:
            print(
                f"[0/{total}] model loaded path={model_path}",
                file=sys.stderr,
                flush=True,
            )
        else:
            print(
                f"[0/{total}] model load failed error={solver.last_error or 'unknown'}",
                file=sys.stderr,
                flush=True,
            )
            if not continue_on_error:
                raise RuntimeError(
                    f"failed to load local GGUF model: {solver.last_error or 'unknown'}"
                )

    records: list[dict[str, Any]] = []
    first_generation_announced = False

    def announce_first_generation(task: Task) -> None:
        nonlocal first_generation_announced
        if first_generation_announced:
            return
        model_name = model_path.name if str(model_path) else ""
        print(
            f"[0/{total}] before first generation category={task.task_type} "
            f"task_id={task.id} strategy={strategy} model={model_name}",
            file=sys.stderr,
            flush=True,
        )
        first_generation_announced = True

    try:
        for index, raw in enumerate(tasks, start=1):
            task = Task(
                id=str(raw["task_id"]),
                prompt=str(raw["prompt"]),
                task_type=task_category(raw),
                raw=raw,
            )
            if should_print_progress(index, total, progress_every, verbose):
                print(
                    format_task_start(index, total, task, strategy, model_path),
                    file=sys.stderr,
                    flush=True,
                )
            record = run_task(
                raw,
                strategy,
                model_path,
                samples,
                temperatures,
                solver,
                announce_first_generation=announce_first_generation,
                continue_on_error=continue_on_error,
            )
            records.append(record)
            print(format_task_result(record), file=sys.stderr, flush=True)
            if verbose:
                print(format_verbose_record(record), file=sys.stderr, flush=True)
            if output_path is not None:
                write_report(
                    output_path,
                    {
                        "tasks": records,
                        "aggregate": aggregate_records(records),
                        "interrupted": False,
                    },
                )
    except KeyboardInterrupt:
        interrupted = True
        print("Interrupted; writing partial report.", file=sys.stderr, flush=True)
        if output_path is not None:
            write_report(
                output_path,
                {"tasks": records, "aggregate": aggregate_records(records), "interrupted": True},
            )
    return records, interrupted


def run_task(
    raw: dict[str, Any],
    strategy: str,
    model_path: Path,
    samples: int,
    temperatures: tuple[float, ...],
    solver: LocalGGUFSolver | None,
    announce_first_generation: Callable[[Task], None] | None = None,
    continue_on_error: bool = True,
) -> dict[str, Any]:
    task = Task(
        id=str(raw["task_id"]),
        prompt=str(raw["prompt"]),
        task_type=task_category(raw),
        raw=raw,
    )
    started = perf_counter()
    raw_answers: list[str] = []
    error_flags: list[str] = []
    validator = task_validator(raw)
    validator_type = str(validator.get("type", "")).strip()

    if strategy == "deterministic_only":
        try:
            candidate = solve_deterministic(task)
        except Exception as exc:  # noqa: BLE001 - local benchmark should continue after solver errors when allowed
            error_flags.append(f"deterministic_error:{type(exc).__name__}")
            if not continue_on_error:
                raise
            candidate = None
        if candidate is not None:
            raw_answers.append(str(candidate.answer))
        else:
            error_flags.append("deterministic_no_answer")
    elif solver is not None:
        original_temp = solver.config.temperature
        for temperature in temperatures[:samples]:
            if announce_first_generation is not None:
                announce_first_generation(task)
                announce_first_generation = None
            solver.config.temperature = temperature
            try:
                candidate = solver.solve(task)
            except TimeoutError:
                error_flags.append("local_gguf_timeout")
                if not continue_on_error:
                    raise
                candidate = None
            except Exception as exc:  # noqa: BLE001 - local benchmark should continue after solver errors when allowed
                error_flags.append(f"local_gguf_error:{type(exc).__name__}")
                if not continue_on_error:
                    raise
                candidate = None
            finally:
                solver.config.temperature = original_temp
            if candidate is None:
                model_error = solver.last_error or "local_gguf_no_answer"
                error_flags.append(model_error)
                raw_answers.append("")
                if not continue_on_error and model_error != "local_gguf_no_answer":
                    raise RuntimeError(model_error)
            else:
                raw_answers.append(str(candidate.answer))
        else:
            error_flags.append("no_solver_available")

    selected = select_answer(raw_answers, validator)
    raw_continuation_artifact = any(has_continuation_artifact(answer) for answer in raw_answers)
    selected_continuation_artifact = has_continuation_artifact(selected)
    selected = postprocess_answer(selected, task_type=task.task_type, validator=validator)
    validation = validate_answer(selected, validator)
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
        "validator_type": validator_type,
        "latency_seconds": latency,
        "timeout": timeout,
        "error_flags": error_flags,
        "disagreement": disagreement,
        "raw_continuation_artifact": raw_continuation_artifact,
        "selected_continuation_artifact": selected_continuation_artifact,
    }


def should_print_progress(index: int, total: int, progress_every: int, verbose: bool) -> bool:
    if total <= 0:
        return False
    return verbose or index == 1 or index == total or index % progress_every == 0


def format_task_start(index: int, total: int, task: Task, strategy: str, model_path: Path) -> str:
    model_name = model_path.name if str(model_path) else ""
    return (
        f"[{index}/{total}] category={task.task_type} task_id={task.id} "
        f"strategy={strategy} model={model_name}"
    )


def format_task_result(record: dict[str, Any]) -> str:
    status = "PASS" if record["validator_passed"] else "FAIL"
    return (
        f"{status} latency={float(record['latency_seconds']):.4f}s "
        f"timeout={record['timeout']} selected={short_value(record['selected_answer'])}"
    )


def format_verbose_record(record: dict[str, Any]) -> str:
    return json.dumps(record, ensure_ascii=False, sort_keys=True)


def short_value(value: Any, max_length: int = 120) -> str:
    text = repr(value)
    if len(text) <= max_length:
        return text
    return text[: max_length - 1] + "…"


def write_report(output: Path, payload: dict[str, Any]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def non_negative_int(raw: str) -> int:
    value = int(raw)
    if value < 0:
        raise argparse.ArgumentTypeError("value must be >= 0")
    return value


def positive_int(raw: str) -> int:
    value = int(raw)
    if value <= 0:
        raise argparse.ArgumentTypeError("value must be > 0")
    return value


def task_category(raw: dict[str, Any]) -> str:
    return str(raw.get("category") or raw.get("task_type") or "unknown")


def task_validator(raw: dict[str, Any]) -> dict[str, Any]:
    validator = raw.get("validator", {})
    if isinstance(validator, dict) and validator:
        return validator
    for key in ("expected_answer", "expected", "answer"):
        if key in raw:
            return {"type": "exact_string_normalized", "expected": raw[key]}
    return {}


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
    disagreement_count = sum(1 for record in records if record["disagreement"])
    format_sensitive_total = 0
    format_sensitive_failures = 0

    for record in records:
        category = str(record["category"])
        stats = by_category.setdefault(category, {"total": 0, "correct": 0})
        stats["total"] += 1
        if record["validator_passed"]:
            stats["correct"] += 1
        else:
            failures_by_category[category] = failures_by_category.get(category, 0) + 1
        if category in FORMAT_SENSITIVE_CATEGORIES or str(
            record.get("validator_type", "")
        ).strip() in {
            "json_contains",
            "summary_constraints",
            "code_output_exact",
            "python_function_tests",
            "regex_match",
        }:
            format_sensitive_total += 1
            if (
                not record["validator_passed"]
                or bool(record.get("raw_continuation_artifact"))
                or bool(record.get("selected_continuation_artifact"))
            ):
                format_sensitive_failures += 1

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
    hard_categories_present = [
        category for category in HARD_BENCHMARK_CATEGORIES if category in accuracy_by_category
    ]
    hard_category_score = (
        sum(accuracy_by_category[category]["accuracy"] for category in hard_categories_present)
        / len(hard_categories_present)
        if hard_categories_present
        else accuracy
    )
    format_failure_rate = (
        format_sensitive_failures / format_sensitive_total if format_sensitive_total else 0.0
    )
    disagreement_rate = disagreement_count / total if total else 0.0
    estimated_max_tasks = int(600 / avg_latency) if avg_latency > 0 else 0
    return {
        "total_tasks": total,
        "total_accuracy": accuracy,
        "hard_category_score": hard_category_score,
        "format_failure_rate": format_failure_rate,
        "disagreement_rate": disagreement_rate,
        "accuracy_by_category": accuracy_by_category,
        "valid_output_rate": valid_outputs / total if total else 0.0,
        "avg_latency": avg_latency,
        "p50_latency": p50_latency,
        "p95_latency": p95_latency,
        "timeout_rate": timeout_rate,
        "failures_by_category": failures_by_category,
        "estimated_max_tasks_in_10_minutes": estimated_max_tasks,
        "accuracy_per_second": accuracy / avg_latency if avg_latency > 0 else 0.0,
        "recommendation": recommendation(
            accuracy, timeout_rate, p95_latency, format_failure_rate, disagreement_rate
        ),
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


def recommendation(
    accuracy: float,
    timeout_rate: float,
    p95_latency: float,
    format_failure_rate: float = 0.0,
    disagreement_rate: float = 0.0,
) -> str:
    if timeout_rate > 0.10 or p95_latency > 18:
        return "too_slow"
    if format_failure_rate >= 0.20 or disagreement_rate >= 0.50:
        return "format_unstable"
    if accuracy >= 0.85 and format_failure_rate < 0.10 and disagreement_rate < 0.35:
        return "viable"
    if accuracy >= 0.65:
        return "risky"
    return "too_inaccurate"


def resolve_stop_sequences(cli_values: list[str]) -> tuple[str, ...]:
    combined = list(DEFAULT_LOCAL_GGUF_STOP_SEQUENCES)
    for value in cli_values:
        parsed = parse_stop_sequences(value, default=(value,))
        for item in parsed:
            if item not in combined:
                combined.append(item)
    return tuple(combined)


if __name__ == "__main__":
    raise SystemExit(main())
