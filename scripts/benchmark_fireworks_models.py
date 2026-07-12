from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import Any

# ruff: noqa: E402

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.benchmark_model_strategies import (
    load_benchmark_tasks,
    task_category,
    task_validator,
)
from tokentriage.answer_contract import infer_answer_contract
from tokentriage.benchmark_validators import validate_answer as validate_benchmark_answer
from tokentriage.config import Settings
from tokentriage.features import normalize_type
from tokentriage.providers.fireworks import (
    FireworksProvider,
    RemoteUnavailable,
    build_messages,
)
from tokentriage.response_parser import parse_response
from tokentriage.schemas import Task
from tokentriage.token_accounting import estimate_tokens, parse_remote_usage
from tokentriage.validators import validate_answer as validate_contract_answer

DEFAULT_CATEGORIES: tuple[str, ...] = (
    "arithmetic",
    "code_debugging",
    "factual_qa",
    "formatting_json",
    "logic_puzzle",
    "multi_step_word_problem",
    "code_generation",
    "sentiment",
    "summarization_constraints",
    "structured_ner",
    "unknown_mixed",
)
ESTIMATED_USD_PER_1K_TOKENS = 0.001


@dataclass(frozen=True, slots=True)
class Budget:
    max_remote_calls: int
    max_total_tokens: int
    max_estimated_cost_usd: float


@dataclass(slots=True)
class BudgetUsage:
    remote_calls: int = 0
    estimated_tokens: int = 0
    provider_tokens: int = 0

    @property
    def estimated_cost_usd(self) -> float:
        return (self.estimated_tokens / 1000.0) * ESTIMATED_USD_PER_1K_TOKENS


@dataclass(frozen=True, slots=True)
class ExperimentConfig:
    variant: str
    max_tokens_simple: int
    max_tokens_default: int
    max_tokens_reasoning: int
    max_tokens_code: int
    max_tokens_structured: int
    max_tokens_summarization: int
    prompt_style: str
    response_mode: str
    reasoning_mode: str
    temperature: float

    def max_tokens_for(self, task_type: str) -> int:
        normalized = normalize_type(task_type)
        if normalized in {"sentiment", "math"}:
            return self.max_tokens_simple
        if normalized in {"ner", "formatting"}:
            return self.max_tokens_structured
        if normalized == "summarization":
            return self.max_tokens_summarization
        if normalized in {"code_debug", "code_generation"}:
            return self.max_tokens_code
        if normalized in {"logic", "unknown", "factual_qa"}:
            return self.max_tokens_reasoning
        return self.max_tokens_default

    def response_format_for(self, contract_kind: str) -> bool:
        return self.response_mode == "json_object" or (
            self.response_mode == "contract_native" and contract_kind == "json_object"
        )

    def reasoning_effort_for_request(self) -> str | None:
        return "none" if self.reasoning_mode == "none" else None

    def to_dict(self) -> dict[str, object]:
        return {
            "variant": self.variant,
            "max_tokens_simple": self.max_tokens_simple,
            "max_tokens_default": self.max_tokens_default,
            "max_tokens_reasoning": self.max_tokens_reasoning,
            "max_tokens_code": self.max_tokens_code,
            "max_tokens_structured": self.max_tokens_structured,
            "max_tokens_summarization": self.max_tokens_summarization,
            "prompt_style": self.prompt_style,
            "response_mode": self.response_mode,
            "reasoning_mode": self.reasoning_mode,
            "temperature": self.temperature,
        }


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    experiment = experiment_from_args(args)
    budget = Budget(
        max_remote_calls=args.max_remote_calls,
        max_total_tokens=args.max_total_tokens,
        max_estimated_cost_usd=args.max_estimated_cost_usd,
    )
    tasks = select_tasks(
        load_benchmark_tasks(args.tasks),
        categories=tuple(args.category) if args.category else DEFAULT_CATEGORIES,
        limit=args.limit,
    )
    settings = Settings()
    # This script is intentionally a direct-provider benchmark. It does not
    # instantiate the router, cache, deterministic solvers, or local models.
    models = list(settings.allowed_models)
    real_enabled = os.getenv("RUN_REAL_FIREWORKS_BENCH") == "1" and not args.dry_run

    if not real_enabled:
        payload = build_dry_run_payload(tasks, models, budget, args, experiment)
        write_json(args.output, payload)
        if args.artifact_dir is not None:
            write_experiment_artifacts(args.artifact_dir, payload)
        print(json.dumps(payload["summary"], indent=2, sort_keys=True), flush=True)
        return 0

    missing = missing_real_env(settings)
    if missing:
        payload = {
            "mode": "blocked",
            "reason": "missing_required_env",
            "missing": missing,
            "tasks_selected": len(tasks),
            "models_selected": models,
            "experiment": experiment.to_dict(),
            "summary": {"network_calls_made": 0, "total": 0},
            "records": [],
        }
        write_json(args.output, payload)
        if args.artifact_dir is not None:
            write_experiment_artifacts(args.artifact_dir, payload)
        print(json.dumps(payload, indent=2, sort_keys=True), flush=True)
        return 2

    if args.require_confirmation and not confirmation_ok():
        print("Confirmation declined; no Fireworks calls made.", file=sys.stderr, flush=True)
        return 2

    provider = FireworksProvider(settings)
    existing_records = load_resume_records(args.output, experiment, tasks) if args.resume else []
    existing_usage = usage_from_records(existing_records)
    run_attempt = 1 + int(bool(existing_records))

    last_records: list[dict[str, Any]] = []
    last_usage = BudgetUsage()

    def persist_partial(
        records: list[dict[str, Any]],
        usage: BudgetUsage,
        budget_stopped: bool,
        run_state: str = "in_progress",
    ) -> None:
        nonlocal last_records, last_usage
        last_records = list(records)
        last_usage = usage
        partial_payload = real_payload(
            experiment=experiment,
            budget=budget,
            usage=usage,
            records=records,
            budget_stopped=budget_stopped,
            fail_on_budget_stop=args.fail_on_budget_stop,
            run_state=run_state,
        )
        write_json(args.output, partial_payload)
        if args.artifact_dir is not None:
            write_experiment_artifacts(args.artifact_dir, partial_payload)

    persist_partial(existing_records, existing_usage, False)
    try:
        payload, budget_stopped = run_real_benchmark(
            provider=provider,
            tasks=tasks,
            models=models,
            budget=budget,
            fail_on_budget_stop=args.fail_on_budget_stop,
            experiment=experiment,
            on_record=persist_partial,
            existing_records=existing_records,
            run_attempt=run_attempt,
        )
    except BaseException:
        persist_partial(last_records, last_usage, False, run_state="interrupted")
        raise
    write_json(args.output, payload)
    if args.artifact_dir is not None:
        write_experiment_artifacts(args.artifact_dir, payload)
    print(json.dumps(payload["summary"], indent=2, sort_keys=True), flush=True)
    return 3 if budget_stopped and args.fail_on_budget_stop else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Tiny budget-guarded Fireworks model benchmark")
    parser.add_argument(
        "--tasks", type=Path, default=Path("benchmarks/hard_model_benchmark_tasks_16.json")
    )
    parser.add_argument("--output", type=Path, default=Path("output/fireworks_tiny_benchmark.json"))
    parser.add_argument(
        "--dry-run", action="store_true", help="Plan calls and budgets without network access"
    )
    parser.add_argument("--limit", type=positive_int, default=12)
    parser.add_argument("--category", action="append", default=[])
    parser.add_argument("--max-remote-calls", type=positive_int, default=24)
    parser.add_argument("--max-total-tokens", type=positive_int, default=5000)
    parser.add_argument("--max-estimated-cost-usd", type=positive_float, default=1.0)
    parser.add_argument("--require-confirmation", action="store_true")
    parser.add_argument("--fail-on-budget-stop", action="store_true")
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume an interrupted real run only when its configuration and completed task IDs match.",
    )
    parser.add_argument("--variant", default="A0", help="Experiment label recorded in artifacts")
    parser.add_argument(
        "--artifact-dir",
        type=Path,
        default=None,
        help="Directory for metrics, calls, failures, and summary",
    )
    parser.add_argument("--max-tokens-simple", type=positive_int, default=64)
    parser.add_argument("--max-tokens-default", type=positive_int, default=256)
    parser.add_argument("--max-tokens-reasoning", type=positive_int, default=256)
    parser.add_argument("--max-tokens-code", type=positive_int, default=512)
    parser.add_argument("--max-tokens-structured", type=positive_int, default=128)
    parser.add_argument("--max-tokens-summarization", type=positive_int, default=256)
    parser.add_argument("--prompt-style", choices=("baseline", "strict_final"), default="baseline")
    parser.add_argument(
        "--response-mode", choices=("json_object", "contract_native"), default="json_object"
    )
    parser.add_argument("--reasoning-mode", choices=("default", "none"), default="default")
    parser.add_argument("--temperature", type=temperature_value, default=0.0)
    return parser


def experiment_from_args(args: argparse.Namespace) -> ExperimentConfig:
    return ExperimentConfig(
        variant=args.variant,
        max_tokens_simple=args.max_tokens_simple,
        max_tokens_default=args.max_tokens_default,
        max_tokens_reasoning=args.max_tokens_reasoning,
        max_tokens_code=args.max_tokens_code,
        max_tokens_structured=args.max_tokens_structured,
        max_tokens_summarization=args.max_tokens_summarization,
        prompt_style=args.prompt_style,
        response_mode=args.response_mode,
        reasoning_mode=args.reasoning_mode,
        temperature=args.temperature,
    )


def select_tasks(
    tasks: list[dict[str, Any]],
    categories: tuple[str, ...],
    limit: int,
) -> list[dict[str, Any]]:
    allowed = set(categories)
    filtered = [task for task in tasks if task_category(task) in allowed]
    return filtered[:limit]


def build_dry_run_payload(
    tasks: list[dict[str, Any]],
    models: list[str],
    budget: Budget,
    args: argparse.Namespace,
    experiment: ExperimentConfig,
) -> dict[str, Any]:
    calls = planned_calls(tasks, models, budget, experiment)
    return {
        "mode": "dry_run",
        "run_real_fireworks_bench": os.getenv("RUN_REAL_FIREWORKS_BENCH") == "1",
        "tasks_file": str(args.tasks),
        "categories": args.category or list(DEFAULT_CATEGORIES),
        "models_selected": models,
        "experiment": experiment.to_dict(),
        "budget": budget_payload(budget),
        "summary": {
            "planned_remote_calls": len(calls),
            "planned_estimated_tokens": sum(call["estimated_tokens"] for call in calls),
            "planned_estimated_cost_usd": round(
                (sum(call["estimated_tokens"] for call in calls) / 1000.0)
                * ESTIMATED_USD_PER_1K_TOKENS,
                6,
            ),
            "network_calls_made": 0,
        },
        "planned_calls": calls,
        "records": calls,
    }


def planned_calls(
    tasks: list[dict[str, Any]],
    models: list[str],
    budget: Budget,
    experiment: ExperimentConfig,
) -> list[dict[str, Any]]:
    calls: list[dict[str, Any]] = []
    usage = BudgetUsage()
    for model in models:
        for raw in tasks:
            category = task_category(raw)
            canonical_type = normalize_type(category)
            task = Task(
                id=str(raw.get("task_id", "")),
                prompt=str(raw.get("prompt", "")),
                task_type=canonical_type,
                raw=raw,
            )
            contract = infer_answer_contract(task)
            max_tokens = experiment.max_tokens_for(canonical_type)
            estimated = estimate_call_tokens(raw, max_tokens)
            if budget_would_stop(usage, estimated, budget):
                return calls
            calls.append(
                {
                    "model": model,
                    "task_id": task.id,
                    "category": category,
                    "answer_contract": contract_payload(contract),
                    "variant": experiment.variant,
                    "max_tokens": max_tokens,
                    "prompt_style": experiment.prompt_style,
                    "response_mode": experiment.response_mode,
                    "reasoning_mode": experiment.reasoning_mode,
                    "estimated_tokens": estimated,
                    "provider_called": False,
                    "retry_number": 0,
                    "retry_or_repair_status": "not_applicable_dry_run",
                    "status": "planned",
                }
            )
            usage.remote_calls += 1
            usage.estimated_tokens += estimated
    return calls


def run_real_benchmark(
    provider: FireworksProvider,
    tasks: list[dict[str, Any]],
    models: list[str],
    budget: Budget,
    fail_on_budget_stop: bool,
    experiment: ExperimentConfig,
    on_record: Callable[[list[dict[str, Any]], BudgetUsage, bool], None] | None = None,
    existing_records: list[dict[str, Any]] | None = None,
    run_attempt: int = 1,
) -> tuple[dict[str, Any], bool]:
    records = list(existing_records or [])
    usage = usage_from_records(records)
    completed_calls = {
        (str(record.get("model", "")), str(record.get("task_id", ""))) for record in records
    }
    budget_stopped = False
    for model in models:
        for raw in tasks:
            call_key = (model, str(raw.get("task_id", "")))
            if call_key in completed_calls:
                continue
            category = task_category(raw)
            canonical_type = normalize_type(category)
            max_tokens = experiment.max_tokens_for(canonical_type)
            estimated = estimate_call_tokens(raw, max_tokens)
            if budget_would_stop(usage, estimated, budget):
                budget_stopped = True
                break
            task = Task(
                id=str(raw["task_id"]),
                prompt=str(raw["prompt"]),
                task_type=canonical_type,
                raw=raw,
            )
            contract = infer_answer_contract(task)
            started = perf_counter()
            record: dict[str, Any] = {
                "model": model,
                "task_id": task.id,
                "category": category,
                "answer_contract": contract_payload(contract),
                "variant": experiment.variant,
                "max_tokens": max_tokens,
                "prompt_style": experiment.prompt_style,
                "response_mode": experiment.response_mode,
                "reasoning_mode": experiment.reasoning_mode,
                "estimated_tokens": estimated,
                "retry_number": 0,
                "retry_or_repair_status": "not_applicable_direct_benchmark",
                "run_completion_state": "completed_call",
                "run_attempt": run_attempt,
            }
            try:
                content, raw_usage, diagnostics = provider.chat_completion(
                    model=model,
                    messages=build_messages(
                        task,
                        contract,
                        prompt_style=experiment.prompt_style,
                        response_mode=experiment.response_mode,
                    ),
                    max_tokens=max_tokens,
                    response_format=experiment.response_format_for(contract.kind),
                    reasoning_effort=experiment.reasoning_effort_for_request(),
                    temperature=experiment.temperature,
                )
                parsed = parse_response(content)
                answer = parsed.answer
                strict_validation = validate_benchmark_answer(answer, task_validator(raw))
                contract_validation = validate_contract_answer(task, answer, contract)
                parsed_usage = parse_remote_usage(raw_usage)
                record.update(
                    {
                        "answer": answer,
                        "strict_correct": strict_validation.passed,
                        "strict_validation": {
                            "passed": strict_validation.passed,
                            "reasons": strict_validation.reasons,
                        },
                        "contract_valid": contract_validation.is_valid,
                        "contract_validation": {
                            "is_valid": contract_validation.is_valid,
                            "score": contract_validation.score,
                            "reasons": contract_validation.reasons,
                        },
                        "usage": parsed_usage,
                        "prompt_tokens": parsed_usage["input"],
                        "completion_tokens": parsed_usage["output"],
                        "total_tokens": parsed_usage["total"],
                        "latency_seconds": round(perf_counter() - started, 4),
                        "provider_called": True,
                        "parse_method": parsed.parse_method,
                        "parse_error": parsed.parse_error,
                        "parse_success": not bool(parsed.parse_error),
                        "nonempty": answer is not None
                        and (not isinstance(answer, str) or bool(answer.strip())),
                        "finish_reason": diagnostics.get("finish_reason", ""),
                        "http_status": diagnostics.get("http_status"),
                        "http_status_class": diagnostics.get("attempt_http_status_class", ""),
                        "reasoning_content_present": bool(
                            diagnostics.get("reasoning_content_present")
                        ),
                        "reasoning_content_length": int(
                            diagnostics.get("reasoning_content_length", 0)
                        ),
                        "raw_content_length": int(
                            diagnostics.get("raw_content_length", len(content))
                        ),
                        "error": "",
                        "error_category": "",
                    }
                )
                usage.provider_tokens += parsed_usage["total"]
            except RemoteUnavailable as exc:
                record.update(failure_record("remote_unavailable", str(exc)))
            except Exception as exc:  # noqa: BLE001 - one benchmark call should not kill the whole budget run
                record.update(failure_record(type(exc).__name__, type(exc).__name__))
            records.append(record)
            completed_calls.add(call_key)
            usage.remote_calls += 1
            usage.estimated_tokens += estimated
            if on_record is not None:
                on_record(records, usage, budget_stopped)
        if budget_stopped:
            break

    return (
        real_payload(
            experiment=experiment,
            budget=budget,
            usage=usage,
            records=records,
            budget_stopped=budget_stopped,
            fail_on_budget_stop=fail_on_budget_stop,
            run_state="complete",
        ),
        budget_stopped,
    )


def real_payload(
    *,
    experiment: ExperimentConfig,
    budget: Budget,
    usage: BudgetUsage,
    records: list[dict[str, Any]],
    budget_stopped: bool,
    fail_on_budget_stop: bool,
    run_state: str,
) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "remote_calls": usage.remote_calls,
        "estimated_tokens": usage.estimated_tokens,
        "provider_tokens": usage.provider_tokens,
        "estimated_cost_usd": round(usage.estimated_cost_usd, 6),
        "budget_stopped": budget_stopped,
        "run_state": run_state,
        "strict_correct": sum(1 for record in records if record.get("strict_correct")),
        "contract_valid": sum(1 for record in records if record.get("contract_valid")),
        "truncated": sum(
            1
            for record in records
            if str(record.get("finish_reason", "")).lower() in {"length", "max_tokens"}
        ),
        "total": len(records),
        "provider_calls_confirmed": sum(1 for record in records if record.get("provider_called")),
        "per_model": per_model_summary(records),
    }
    if budget_stopped and fail_on_budget_stop:
        summary["failure_reason"] = "budget_stop"
    return {
        "mode": "real",
        "experiment": experiment.to_dict(),
        "budget": budget_payload(budget),
        "summary": summary,
        "records": records,
    }


def load_resume_records(
    output_path: Path, experiment: ExperimentConfig, tasks: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    if not output_path.exists():
        raise ValueError("cannot resume: run.json does not exist")
    payload = json.loads(output_path.read_text(encoding="utf-8"))
    if payload.get("mode") != "real" or payload.get("experiment") != experiment.to_dict():
        raise ValueError("cannot resume: existing run configuration does not match")
    summary = payload.get("summary", {})
    if isinstance(summary, dict) and summary.get("run_state") == "complete":
        raise ValueError("cannot resume: existing run is already complete")
    records = payload.get("records", [])
    if not isinstance(records, list) or not all(isinstance(record, dict) for record in records):
        raise ValueError("cannot resume: existing records are invalid")
    task_ids = [str(raw.get("task_id", "")) for raw in tasks]
    record_ids = [str(record.get("task_id", "")) for record in records]
    record_keys = [
        (str(record.get("model", "")), str(record.get("task_id", ""))) for record in records
    ]
    if len(record_keys) != len(set(record_keys)) or any(
        task_id not in task_ids for task_id in record_ids
    ):
        raise ValueError("cannot resume: existing task IDs do not match the frozen benchmark")
    return records


def usage_from_records(records: list[dict[str, Any]]) -> BudgetUsage:
    return BudgetUsage(
        remote_calls=len(records),
        estimated_tokens=sum(int(record.get("estimated_tokens", 0) or 0) for record in records),
        provider_tokens=sum(int(record.get("total_tokens", 0) or 0) for record in records),
    )


def per_model_summary(records: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    summary: dict[str, dict[str, Any]] = {}
    for record in records:
        model = str(record.get("model", ""))
        bucket = summary.setdefault(
            model,
            {
                "total": 0,
                "successful_calls": 0,
                "strict_correct": 0,
                "contract_valid": 0,
                "nonempty": 0,
                "parse_failures": 0,
                "failures": 0,
                "truncated": 0,
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
                "finish_reasons": {},
                "error_categories": {},
                "latencies": [],
                "per_category": {},
            },
        )
        bucket["total"] += 1
        bucket["successful_calls"] += int(
            bool(record.get("provider_called")) and not bool(record.get("error"))
        )
        bucket["strict_correct"] += int(bool(record.get("strict_correct")))
        bucket["contract_valid"] += int(bool(record.get("contract_valid")))
        bucket["nonempty"] += int(bool(record.get("nonempty")))
        bucket["parse_failures"] += int(bool(record.get("parse_error")))
        bucket["failures"] += int(bool(record.get("error")))
        bucket["truncated"] += int(
            str(record.get("finish_reason", "")).lower() in {"length", "max_tokens"}
        )
        usage = record.get("usage", {})
        if isinstance(usage, dict):
            bucket["prompt_tokens"] += int(usage.get("input", 0) or 0)
            bucket["completion_tokens"] += int(usage.get("output", 0) or 0)
            bucket["total_tokens"] += int(usage.get("total", 0) or 0)
        finish_reason = str(record.get("finish_reason", "") or "missing")
        bucket["finish_reasons"][finish_reason] = bucket["finish_reasons"].get(finish_reason, 0) + 1
        error_category = str(record.get("error", "") or "none")
        bucket["error_categories"][error_category] = (
            bucket["error_categories"].get(error_category, 0) + 1
        )
        if isinstance(record.get("latency_seconds"), (int, float)):
            bucket["latencies"].append(float(record["latency_seconds"]))
        category = str(record.get("category", "unknown"))
        category_bucket = bucket["per_category"].setdefault(
            category,
            {
                "total": 0,
                "strict_correct": 0,
                "contract_valid": 0,
                "nonempty": 0,
                "parse_failures": 0,
            },
        )
        category_bucket["total"] += 1
        category_bucket["strict_correct"] += int(bool(record.get("strict_correct")))
        category_bucket["contract_valid"] += int(bool(record.get("contract_valid")))
        category_bucket["nonempty"] += int(bool(record.get("nonempty")))
        category_bucket["parse_failures"] += int(bool(record.get("parse_error")))
    for bucket in summary.values():
        total = bucket["total"]
        latencies = sorted(bucket.pop("latencies"))
        bucket["strict_exact_match_accuracy"] = bucket["strict_correct"] / total if total else 0.0
        bucket["contract_validity_rate"] = bucket["contract_valid"] / total if total else 0.0
        bucket["nonempty_rate"] = bucket["nonempty"] / total if total else 0.0
        bucket["parse_failure_rate"] = bucket["parse_failures"] / total if total else 0.0
        bucket["failure_rate"] = bucket["failures"] / total if total else 0.0
        bucket["truncation_rate"] = bucket["truncated"] / total if total else 0.0
        bucket["p50_latency_seconds"] = percentile(latencies, 0.5)
        bucket["p95_latency_seconds"] = percentile(latencies, 0.95)
        for category_bucket in bucket["per_category"].values():
            category_total = category_bucket["total"]
            category_bucket["strict_exact_match_accuracy"] = (
                category_bucket["strict_correct"] / category_total
            )
            category_bucket["contract_validity_rate"] = (
                category_bucket["contract_valid"] / category_total
            )
            category_bucket["nonempty_rate"] = category_bucket["nonempty"] / category_total
            category_bucket["parse_failure_rate"] = (
                category_bucket["parse_failures"] / category_total
            )
    return summary


def percentile(values: list[float], quantile: float) -> float | None:
    if not values:
        return None
    return values[min(len(values) - 1, int((len(values) - 1) * quantile))]


def estimate_call_tokens(raw: dict[str, Any], max_tokens: int = 256) -> int:
    return estimate_tokens(raw.get("prompt", "")) + max_tokens


def contract_payload(contract: Any) -> dict[str, Any]:
    return {
        "kind": contract.kind,
        "source": contract.source,
        "confidence": contract.confidence,
        "allowed_labels": list(contract.allowed_labels),
        "max_words": contract.max_words,
        "max_sentences": contract.max_sentences,
    }


def failure_record(category: str, error: str) -> dict[str, Any]:
    return {
        "answer": "",
        "strict_correct": False,
        "strict_validation": {"passed": False, "reasons": [category]},
        "contract_valid": False,
        "contract_validation": {"is_valid": False, "score": 0.0, "reasons": [category]},
        "provider_called": False,
        "http_status": None,
        "http_status_class": "",
        "latency_seconds": None,
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
        "parse_method": "",
        "parse_error": "",
        "parse_success": False,
        "nonempty": False,
        "finish_reason": "",
        "reasoning_content_present": False,
        "reasoning_content_length": 0,
        "raw_content_length": 0,
        "error": error,
        "error_category": category,
    }


def budget_would_stop(usage: BudgetUsage, next_tokens: int, budget: Budget) -> bool:
    if usage.remote_calls + 1 > budget.max_remote_calls:
        return True
    if usage.estimated_tokens + next_tokens > budget.max_total_tokens:
        return True
    next_cost = ((usage.estimated_tokens + next_tokens) / 1000.0) * ESTIMATED_USD_PER_1K_TOKENS
    return next_cost > budget.max_estimated_cost_usd


def missing_real_env(settings: Settings) -> list[str]:
    missing: list[str] = []
    if not settings.fireworks_api_key:
        missing.append("FIREWORKS_API_KEY")
    if not settings.fireworks_base_url:
        missing.append("FIREWORKS_BASE_URL")
    if not settings.allowed_models:
        missing.append("ALLOWED_MODELS")
    return missing


def confirmation_ok() -> bool:
    print("Type RUN to execute real Fireworks benchmark calls:", file=sys.stderr, flush=True)
    return input().strip() == "RUN"


def budget_payload(budget: Budget) -> dict[str, Any]:
    return {
        "max_remote_calls": budget.max_remote_calls,
        "max_total_tokens": budget.max_total_tokens,
        "max_estimated_cost_usd": budget.max_estimated_cost_usd,
        "estimated_usd_per_1k_tokens": ESTIMATED_USD_PER_1K_TOKENS,
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def write_experiment_artifacts(artifact_dir: Path, payload: dict[str, Any]) -> None:
    """Write sanitized, per-variant artifacts without request headers or credentials."""
    artifact_dir.mkdir(parents=True, exist_ok=True)
    records = payload.get("records", [])
    if not isinstance(records, list):
        records = []
    metrics = {
        "mode": payload.get("mode", ""),
        "experiment": payload.get("experiment", {}),
        "budget": payload.get("budget", {}),
        "summary": payload.get("summary", {}),
        "record_count": len(records),
    }
    write_json(artifact_dir / "metrics.json", metrics)
    write_jsonl(artifact_dir / "calls.jsonl", records)
    failures = [
        record
        for record in records
        if bool(record.get("error")) or record.get("strict_correct") is False
    ]
    write_json(artifact_dir / "failures.json", {"failures": failures})
    (artifact_dir / "summary.md").write_text(
        experiment_summary_markdown(metrics, failures), encoding="utf-8"
    )


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.write_text(
        "".join(
            json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n" for record in records
        ),
        encoding="utf-8",
    )


def experiment_summary_markdown(metrics: dict[str, Any], failures: list[dict[str, Any]]) -> str:
    experiment = metrics.get("experiment", {})
    summary = metrics.get("summary", {})
    if not isinstance(experiment, dict):
        experiment = {}
    if not isinstance(summary, dict):
        summary = {}
    total = int(summary.get("total", metrics.get("record_count", 0)) or 0)
    strict = int(summary.get("strict_correct", 0) or 0)
    valid = int(summary.get("contract_valid", 0) or 0)
    truncated = int(summary.get("truncated", 0) or 0)
    return "\n".join(
        (
            f"# Kimi experiment {experiment.get('variant', 'unknown')}",
            "",
            f"Mode: `{metrics.get('mode', 'unknown')}`",
            f"Records: {metrics.get('record_count', 0)}",
            f"Strict correctness: {strict}/{total}"
            if total
            else "Strict correctness: not measured",
            f"Contract validity: {valid}/{total}" if total else "Contract validity: not measured",
            f"Truncation: {truncated}/{total}" if total else "Truncation: not measured",
            f"Failure records: {len(failures)}",
            "",
            "Artifacts are sanitized: no authorization headers, API keys, or raw request payloads are stored.",
            "",
        )
    )


def positive_int(raw: str) -> int:
    value = int(raw)
    if value <= 0:
        raise argparse.ArgumentTypeError("value must be > 0")
    return value


def positive_float(raw: str) -> float:
    value = float(raw)
    if value <= 0:
        raise argparse.ArgumentTypeError("value must be > 0")
    return value


def temperature_value(raw: str) -> float:
    value = float(raw)
    if not 0.0 <= value <= 2.0:
        raise argparse.ArgumentTypeError("value must be between 0.0 and 2.0")
    return value


if __name__ == "__main__":
    raise SystemExit(main())
