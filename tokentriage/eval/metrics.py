from __future__ import annotations

import json
from typing import Any

from tokentriage.schemas import Result, Task


def normalize_answer(value: Any) -> str:
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return " ".join(str(value).strip().lower().split())


def answer_matches(actual: Any, expected: Any) -> bool:
    return normalize_answer(actual) == normalize_answer(expected)


def summarize_results(tasks: list[Task], results: list[Result]) -> dict[str, Any]:
    by_id = {result.id: result for result in results}
    scored = 0
    correct = 0
    remote_calls = 0
    by_type: dict[str, dict[str, int]] = {}

    for task in tasks:
        expected = task.raw.get("expected") or task.raw.get("answer")
        result = by_id.get(task.id)
        if result is None:
            continue
        if result.route.startswith("remote"):
            remote_calls += 1
        stats = by_type.setdefault(task.task_type, {"total": 0, "correct": 0, "remote": 0})
        stats["total"] += 1
        if result.route.startswith("remote"):
            stats["remote"] += 1
        if expected is not None:
            scored += 1
            if answer_matches(result.answer, expected):
                correct += 1
                stats["correct"] += 1

    return {
        "total": len(tasks),
        "scored": scored,
        "correct": correct,
        "accuracy": correct / scored if scored else None,
        "remote_calls": remote_calls,
        "remote_call_rate": remote_calls / len(tasks) if tasks else 0.0,
        "by_type": by_type,
    }
