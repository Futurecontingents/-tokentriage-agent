from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.benchmark_model_strategies import load_benchmark_tasks, task_category, task_validator
from tokentriage.benchmark_validators import validate_answer
from tokentriage.config import Settings
from tokentriage.providers.fireworks import FireworksProvider, RemoteUnavailable, build_messages, parse_answer
from tokentriage.schemas import Task
from tokentriage.token_accounting import estimate_tokens, parse_remote_usage

DEFAULT_CATEGORIES: tuple[str, ...] = (
    "logic_puzzle",
    "code_generation",
    "summarization_constraints",
    "structured_ner",
    "unknown_mixed",
)
STRONG_MODEL_HINTS: tuple[str, ...] = ("kimi", "deepseek", "qwen", "llama", "mixtral", "minimax")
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


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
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
    models = select_models(settings.allowed_models)
    real_enabled = os.getenv("RUN_REAL_FIREWORKS_BENCH") == "1" and not args.dry_run

    if not real_enabled:
        payload = build_dry_run_payload(tasks, models, budget, args)
        write_json(args.output, payload)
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
        }
        write_json(args.output, payload)
        print(json.dumps(payload, indent=2, sort_keys=True), flush=True)
        return 2

    if args.require_confirmation and not confirmation_ok():
        print("Confirmation declined; no Fireworks calls made.", file=sys.stderr, flush=True)
        return 2

    provider = FireworksProvider(settings)
    payload, budget_stopped = run_real_benchmark(
        provider=provider,
        tasks=tasks,
        models=models,
        budget=budget,
        fail_on_budget_stop=args.fail_on_budget_stop,
    )
    write_json(args.output, payload)
    print(json.dumps(payload["summary"], indent=2, sort_keys=True), flush=True)
    return 3 if budget_stopped and args.fail_on_budget_stop else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Tiny budget-guarded Fireworks model benchmark")
    parser.add_argument("--tasks", type=Path, default=Path("benchmarks/hard_model_benchmark_tasks_16.json"))
    parser.add_argument("--output", type=Path, default=Path("output/fireworks_tiny_benchmark.json"))
    parser.add_argument("--dry-run", action="store_true", help="Plan calls and budgets without network access")
    parser.add_argument("--limit", type=positive_int, default=12)
    parser.add_argument("--category", action="append", default=[])
    parser.add_argument("--max-remote-calls", type=positive_int, default=24)
    parser.add_argument("--max-total-tokens", type=positive_int, default=5000)
    parser.add_argument("--max-estimated-cost-usd", type=positive_float, default=1.0)
    parser.add_argument("--require-confirmation", action="store_true")
    parser.add_argument("--fail-on-budget-stop", action="store_true")
    return parser


def select_tasks(
    tasks: list[dict[str, Any]],
    categories: tuple[str, ...],
    limit: int,
) -> list[dict[str, Any]]:
    allowed = set(categories)
    filtered = [task for task in tasks if task_category(task) in allowed]
    return filtered[:limit]


def select_models(allowed_models: tuple[str, ...]) -> list[str]:
    if not allowed_models:
        return []
    selected: list[str] = []
    gemma = first_matching(allowed_models, ("gemma",))
    strongest = first_matching(allowed_models, STRONG_MODEL_HINTS)
    first = allowed_models[0]
    for model in (gemma, strongest, first):
        if model and model not in selected:
            selected.append(model)
    return selected


def first_matching(models: tuple[str, ...], hints: tuple[str, ...]) -> str:
    for hint in hints:
        for model in models:
            if hint in model.lower():
                return model
    return ""


def build_dry_run_payload(
    tasks: list[dict[str, Any]],
    models: list[str],
    budget: Budget,
    args: argparse.Namespace,
) -> dict[str, Any]:
    calls = planned_calls(tasks, models, budget)
    return {
        "mode": "dry_run",
        "run_real_fireworks_bench": os.getenv("RUN_REAL_FIREWORKS_BENCH") == "1",
        "tasks_file": str(args.tasks),
        "categories": args.category or list(DEFAULT_CATEGORIES),
        "models_selected": models,
        "budget": budget_payload(budget),
        "summary": {
            "planned_remote_calls": len(calls),
            "planned_estimated_tokens": sum(call["estimated_tokens"] for call in calls),
            "planned_estimated_cost_usd": round(
                (sum(call["estimated_tokens"] for call in calls) / 1000.0) * ESTIMATED_USD_PER_1K_TOKENS,
                6,
            ),
            "network_calls_made": 0,
        },
        "planned_calls": calls,
    }


def planned_calls(tasks: list[dict[str, Any]], models: list[str], budget: Budget) -> list[dict[str, Any]]:
    calls: list[dict[str, Any]] = []
    usage = BudgetUsage()
    for model in models:
        for raw in tasks:
            estimated = estimate_call_tokens(raw)
            if budget_would_stop(usage, estimated, budget):
                return calls
            calls.append(
                {
                    "model": model,
                    "task_id": str(raw.get("task_id", "")),
                    "category": task_category(raw),
                    "estimated_tokens": estimated,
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
) -> tuple[dict[str, Any], bool]:
    usage = BudgetUsage()
    records: list[dict[str, Any]] = []
    budget_stopped = False
    for model in models:
        for raw in tasks:
            estimated = estimate_call_tokens(raw)
            if budget_would_stop(usage, estimated, budget):
                budget_stopped = True
                break
            task = Task(id=str(raw["task_id"]), prompt=str(raw["prompt"]), task_type=task_category(raw), raw=raw)
            started = perf_counter()
            record: dict[str, Any] = {
                "model": model,
                "task_id": task.id,
                "category": task.task_type,
                "estimated_tokens": estimated,
            }
            try:
                content, raw_usage = provider.chat_completion(
                    model=model,
                    messages=build_messages(task),
                    max_tokens=provider.max_tokens_for(task.task_type),
                    response_format=True,
                )
                answer = parse_answer(content)
                validation = validate_answer(answer, task_validator(raw))
                parsed_usage = parse_remote_usage(raw_usage)
                record.update(
                    {
                        "answer": answer,
                        "validator_passed": validation.passed,
                        "validator_reasons": validation.reasons,
                        "usage": parsed_usage,
                        "latency_seconds": round(perf_counter() - started, 4),
                        "error": "",
                    }
                )
                usage.provider_tokens += parsed_usage["total"]
            except RemoteUnavailable as exc:
                record.update({"answer": "", "validator_passed": False, "error": str(exc)})
            except Exception as exc:  # noqa: BLE001 - one benchmark call should not kill the whole budget run
                record.update({"answer": "", "validator_passed": False, "error": type(exc).__name__})
            records.append(record)
            usage.remote_calls += 1
            usage.estimated_tokens += estimated
        if budget_stopped:
            break

    summary = {
        "remote_calls": usage.remote_calls,
        "estimated_tokens": usage.estimated_tokens,
        "provider_tokens": usage.provider_tokens,
        "estimated_cost_usd": round(usage.estimated_cost_usd, 6),
        "budget_stopped": budget_stopped,
        "correct": sum(1 for record in records if record.get("validator_passed")),
        "total": len(records),
    }
    if budget_stopped and fail_on_budget_stop:
        summary["failure_reason"] = "budget_stop"
    return {"mode": "real", "budget": budget_payload(budget), "summary": summary, "records": records}, budget_stopped


def estimate_call_tokens(raw: dict[str, Any]) -> int:
    return estimate_tokens(raw.get("prompt", "")) + 256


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
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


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


if __name__ == "__main__":
    raise SystemExit(main())
