from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from tokentriage.benchmark_validators import validate_answer

FINALISTS: tuple[str, ...] = ("A", "B", "D", "E", "F")


def load(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list) or not all(isinstance(row, dict) for row in payload):
        raise ValueError(f"expected JSON object array: {path}")
    return payload


def grade(args: argparse.Namespace) -> dict[str, Any]:
    key = load(args.key)
    expected_ids = [str(row["task_id"]) for row in key]
    verdicts: dict[str, dict[str, bool]] = {}
    payload: dict[str, Any] = {"total": len(key), "finalists": {}}
    for name in FINALISTS:
        results = load(args.results_dir / f"{name}.json")
        result_ids = [str(row.get("task_id", "")) for row in results]
        if result_ids != expected_ids or any(set(row) != {"task_id", "answer"} for row in results):
            raise ValueError(f"{name} result order/schema mismatch")
        by_category: dict[str, Counter[str]] = defaultdict(Counter)
        candidate_verdicts: dict[str, bool] = {}
        for result, oracle in zip(results, key, strict=True):
            correct = validate_answer(result["answer"], oracle["validator"]).passed
            task_id = str(result["task_id"])
            candidate_verdicts[task_id] = correct
            category = str(oracle["category"])
            by_category[category]["total"] += 1
            by_category[category]["correct"] += int(correct)
        verdicts[name] = candidate_verdicts
        correct = sum(candidate_verdicts.values())
        payload["finalists"][name] = {
            "correct": correct,
            "total": len(key),
            "strict_accuracy": correct / len(key),
            "per_category": {
                category: {
                    "correct": values["correct"],
                    "total": values["total"],
                    "accuracy": values["correct"] / values["total"],
                }
                for category, values in sorted(by_category.items())
            },
            "incorrect_task_ids": [
                task_id for task_id, passed in candidate_verdicts.items() if not passed
            ],
        }
    baseline = verdicts["A"]
    for name in FINALISTS:
        current = verdicts[name]
        payload["finalists"][name]["wrong_to_correct"] = sum(
            current[task_id] and not baseline[task_id] for task_id in expected_ids
        )
        payload["finalists"][name]["correct_to_wrong"] = sum(
            not current[task_id] and baseline[task_id] for task_id in expected_ids
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = grade(args)
    print(
        json.dumps(
            {
                name: {
                    key: details[key]
                    for key in (
                        "correct",
                        "total",
                        "strict_accuracy",
                        "wrong_to_correct",
                        "correct_to_wrong",
                    )
                }
                for name, details in payload["finalists"].items()
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
