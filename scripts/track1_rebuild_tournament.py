from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.benchmark_validators import validate_answer  # noqa: E402
from tokentriage.config import Settings  # noqa: E402
from tokentriage.providers.fireworks import (  # noqa: E402
    FireworksProvider,
    RemoteFailure,
)
from tokentriage.response_parser import parse_response  # noqa: E402

POLICIES: dict[str, str] = {
    "P0": (
        "Solve the task exactly as requested. Return only the final answer in the "
        "requested format. Do not include explanations, reasoning, Markdown, or extra fields."
    ),
    "P1": (
        "Solve the task using the category hint below. Return only the exact requested final "
        "answer with no explanation or Markdown."
    ),
    "P2": (
        "Privately identify every explicit output, ordering, type, length, and formatting "
        "constraint before solving. Return only the compliant final answer."
    ),
    "P3": (
        "Solve the task, silently verify the answer against every explicit requirement, then "
        "return only the final answer with no reasoning or extra text."
    ),
    "P4": (
        "Solve carefully using the model's native private reasoning. Return only the requested "
        "final answer and no explanation."
    ),
    "P5": (
        "Solve the task and return only JSON matching exactly: {\"answer\": <final answer>}. "
        "Do not include extra keys, Markdown, or commentary."
    ),
}


def load_rows(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list) or not all(isinstance(row, dict) for row in payload):
        raise ValueError(f"expected a JSON array of objects: {path}")
    return payload


def select_balanced(
    runtime: list[dict[str, Any]],
    keys: list[dict[str, Any]],
    limit: int,
    balance_field: str = "category",
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    key_by_id = {str(row["task_id"]): row for row in keys}
    buckets: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    for task in runtime:
        key = key_by_id.get(str(task.get("task_id", "")))
        if key is not None:
            if balance_field == "category":
                bucket = str(key.get("category", "unknown"))
            else:
                metadata = key.get("benchmark_meta", {})
                bucket = str(metadata.get(balance_field, "unknown"))
            buckets[bucket].append((task, key))
    selected: list[tuple[dict[str, Any], dict[str, Any]]] = []
    target = limit or sum(len(rows) for rows in buckets.values())
    while len(selected) < target and any(buckets.values()):
        for category in sorted(buckets):
            if buckets[category] and len(selected) < target:
                selected.append(buckets[category].pop(0))
    return selected


def percentile(values: list[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(len(ordered) * fraction))]


def prompt_for(policy: str, prompt: str, category: str) -> list[dict[str, str]]:
    instruction = POLICIES[policy]
    if policy == "P1":
        instruction += f" Category hint: {category}."
    return [
        {"role": "system", "content": instruction},
        {"role": "user", "content": prompt},
    ]


def provider_for(model: str) -> FireworksProvider:
    settings = Settings()
    settings.allowed_models = (model,)
    settings.fireworks_model = model
    settings.model_registry_path = None
    return FireworksProvider(settings)


def summarize(records: list[dict[str, Any]], args: argparse.Namespace) -> dict[str, Any]:
    domains: dict[str, Counter[str]] = defaultdict(Counter)
    calls_by_model: Counter[str] = Counter()
    tokens_by_model: Counter[str] = Counter()
    for record in records:
        domain = str(record["category"])
        domains[domain]["total"] += 1
        domains[domain]["correct"] += int(record["correct"])
        model = str(record["model"])
        calls_by_model[model] += 1
        tokens_by_model[model] += int(record.get("usage", {}).get("total_tokens", 0) or 0)
    total = len(records)
    correct = sum(int(record["correct"]) for record in records)
    latencies = [float(record["latency_ms"]) for record in records]
    return {
        "candidate": args.candidate,
        "dataset": args.dataset,
        "policy": args.policy,
        "models": list(dict.fromkeys(record["model"] for record in records)),
        "total": total,
        "correct": correct,
        "strict_accuracy": correct / total if total else 0.0,
        "calls": total,
        "calls_by_model": dict(calls_by_model),
        "provider_tokens": sum(tokens_by_model.values()),
        "tokens_by_model": dict(tokens_by_model),
        "errors": sum(bool(record["error_category"]) for record in records),
        "truncations": sum(
            str(record["finish_reason"]).lower() in {"length", "max_tokens"}
            for record in records
        ),
        "contract_valid": sum(bool(record["contract_valid"]) for record in records),
        "p50_latency_ms": median(latencies) if latencies else 0.0,
        "p95_latency_ms": percentile(latencies, 0.95),
        "per_domain": {
            name: {
                "correct": values["correct"],
                "total": values["total"],
                "accuracy": values["correct"] / values["total"],
            }
            for name, values in sorted(domains.items())
        },
        "records": records,
    }


def checkpoint(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def append_ledger(summary: dict[str, Any], args: argparse.Namespace) -> None:
    ledger = Path(os.environ.get("TRACK1_REBUILD_LEDGER", "output/track1_rebuild/experiment_ledger.jsonl"))
    ledger.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "hypothesis": args.hypothesis,
        "candidate": args.candidate,
        "dataset": args.dataset,
        "models": summary["models"],
        "prompt": args.policy,
        "temperature": 0,
        "reasoning": "native" if args.policy == "P4" else "none",
        "call_budget": args.call_budget,
        "promotion_rule": args.promotion_rule,
        "result": {key: summary[key] for key in ("correct", "total", "strict_accuracy", "provider_tokens", "errors", "truncations")},
        "wrong_to_correct": None,
        "correct_to_wrong": None,
        "decision": args.decision,
    }
    with ledger.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")


def run(args: argparse.Namespace) -> dict[str, Any]:
    runtime = load_rows(args.runtime)
    keys = load_rows(args.key)
    pairs = select_balanced(runtime, keys, args.limit, args.balance_field)
    model_map = json.loads(args.model_map) if args.model_map else {}
    providers: dict[str, FireworksProvider] = {}
    records: list[dict[str, Any]] = []
    for task, key in pairs:
        if len(records) >= args.call_budget:
            break
        category = str(key.get("category", "unknown"))
        model = str(model_map.get(category, args.model))
        provider = providers.setdefault(model, provider_for(model))
        started = perf_counter()
        answer: Any = ""
        usage: dict[str, Any] = {}
        diagnostics: dict[str, Any] = {}
        error_category = ""
        try:
            content, usage, diagnostics = provider.chat_completion(
                model=model,
                messages=prompt_for(args.policy, str(task["prompt"]), category),
                max_tokens=args.max_tokens,
                response_format=args.policy == "P5",
                reasoning_effort=None if args.policy == "P4" else "none",
                temperature=0,
            )
            answer = parse_response(content).answer
        except RemoteFailure as exc:
            error_category = exc.category
        verdict = validate_answer(answer, key["validator"])
        contract_valid = answer not in ("", None) and not error_category
        records.append(
            {
                "task_id": task["task_id"],
                "category": category,
                "model": model,
                "correct": verdict.passed,
                "contract_valid": contract_valid,
                "answer": answer,
                "error_category": error_category,
                "latency_ms": round((perf_counter() - started) * 1000, 3),
                "usage": usage,
                "finish_reason": str(diagnostics.get("finish_reason", "")),
            }
        )
        checkpoint(args.output, summarize(records, args))
        if sum(int(row.get("usage", {}).get("total_tokens", 0) or 0) for row in records) >= args.token_budget:
            break
    payload = summarize(records, args)
    checkpoint(args.output, payload)
    append_ledger(payload, args)
    return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--model-map", default="")
    parser.add_argument("--policy", choices=tuple(POLICIES), default="P0")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--balance-field", default="category")
    parser.add_argument("--max-tokens", type=int, default=512)
    parser.add_argument("--call-budget", type=int, default=2000)
    parser.add_argument("--token-budget", type=int, default=5_000_000)
    parser.add_argument("--hypothesis", default="matched model and prompt screen")
    parser.add_argument("--promotion-rule", default="reject dominated configurations")
    parser.add_argument("--decision", default="measured")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = run(args)
    print(
        json.dumps(
            {
                key: payload[key]
                for key in (
                    "candidate",
                    "correct",
                    "total",
                    "strict_accuracy",
                    "provider_tokens",
                    "errors",
                    "truncations",
                )
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
