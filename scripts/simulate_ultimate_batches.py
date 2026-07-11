from __future__ import annotations

import argparse
import json
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path
from statistics import pstdev
from typing import Any


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def select_round_robin(records: list[dict[str, Any]], key_by_id: dict[str, dict[str, Any]], categories: set[str], limit: int) -> list[dict[str, Any]]:
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        category = str(key_by_id[record["task_id"]]["category"])
        if category in categories:
            buckets[category].append(record)
    selected: list[dict[str, Any]] = []
    while len(selected) < limit and any(buckets.values()):
        for category in sorted(buckets):
            if buckets[category] and len(selected) < limit:
                selected.append(buckets[category].pop(0))
    return selected


def summarize(name: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    tokens = sum(int(row["usage"].get("total_tokens", 0) or 0) for row in rows)
    correct = sum(int(row["grade"]["passed"]) for row in rows)
    return {
        "mixture": name,
        "tasks": len(rows),
        "correct": correct,
        "accuracy": correct / len(rows) if rows else 0.0,
        "fireworks_calls": len(rows),
        "prompt_tokens": sum(int(row["usage"].get("prompt_tokens", 0) or 0) for row in rows),
        "completion_tokens": sum(int(row["usage"].get("completion_tokens", 0) or 0) for row in rows),
        "total_tokens": tokens,
        "local_accepts": 0,
        "python_accepts": 0,
        "wall_time_seconds": round(sum(float(row["latency_ms"]) for row in rows) / 1000, 3),
        "task_ids": [row["task_id"] for row in rows],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--result", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = json.loads(args.result.read_text(encoding="utf-8"))
    keys = json.loads(args.key.read_text(encoding="utf-8"))
    records = result["records"]
    key_by_id = {row["task_id"]: row for row in keys}
    all_categories = {str(row["category"]) for row in keys}
    predicates: dict[str, Callable[[dict[str, Any]], bool]] = {
        "easy_heavy": lambda key: key.get("benchmark_meta", {}).get("difficulty") == "easy",
        "medium_heavy": lambda key: key.get("benchmark_meta", {}).get("difficulty") == "medium",
        "mixed_unknown": lambda key: key.get("benchmark_meta", {}).get("formulation")
        in {"nested_json", "irrelevant_background", "quoted_distractor", "double_negation"},
    }
    batches = [
        summarize("balanced_8_category", select_round_robin(records, key_by_id, all_categories, 19)),
        summarize("public_rubric_like", select_round_robin(records, key_by_id, {"factual", "math", "sentiment", "summarization", "ner"}, 19)),
    ]
    for name, predicate in predicates.items():
        rows = [row for row in records if predicate(key_by_id[row["task_id"]])][:19]
        batches.append(summarize(name, rows))
    batches.append(summarize("code_heavy", select_round_robin(records, key_by_id, {"code_debug", "code_generation"}, 19)))
    formulation: dict[str, list[int]] = defaultdict(list)
    for record in records:
        form = str(key_by_id[record["task_id"]].get("benchmark_meta", {}).get("formulation", "unknown"))
        formulation[form].append(int(record["grade"]["passed"]))
    formulation_accuracy = {name: sum(values) / len(values) for name, values in sorted(formulation.items())}
    payload = {
        "candidate": result["candidate"],
        "batches": batches,
        "formulation_accuracy": formulation_accuracy,
        "best_formulation_accuracy": max(formulation_accuracy.values()),
        "worst_formulation_accuracy": min(formulation_accuracy.values()),
        "formulation_accuracy_stddev": pstdev(formulation_accuracy.values()),
    }
    write_json(args.output, payload)
    print(json.dumps({"candidate": payload["candidate"], "batches": [{k: row[k] for k in ("mixture", "accuracy", "total_tokens")} for row in batches]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
