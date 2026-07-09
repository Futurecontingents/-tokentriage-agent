from __future__ import annotations

import json
from typing import Any

from tokentriage.decision_log import RouteDecision
from tokentriage.schemas import Result, Task


EXPECTED_KEYS = ("expected_answer", "expected", "answer")


def normalize_answer(value: Any) -> str:
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return " ".join(str(value).strip().lower().split())


def expected_answer(task: Task) -> Any:
    for key in EXPECTED_KEYS:
        if key in task.raw:
            return task.raw[key]
    return None


def answer_matches(actual: Any, expected: Any) -> bool:
    return normalize_answer(actual) == normalize_answer(expected)


def summarize_results(
    tasks: list[Task],
    results: list[Result],
    decisions: list[RouteDecision] | None = None,
) -> dict[str, Any]:
    by_id = {result.id: result for result in results}
    scored = 0
    correct = 0
    remote_calls = 0
    by_type: dict[str, dict[str, int]] = {}
    by_risk: dict[str, dict[str, int]] = {}
    routes_breakdown: dict[str, int] = {}
    decision_by_id = {decision.task_id: decision for decision in decisions or []}

    for task in tasks:
        expected = expected_answer(task)
        result = by_id.get(task.id)
        if result is None:
            continue
        decision = decision_by_id.get(task.id)
        if is_remote_call(result.route):
            remote_calls += 1
        routes_breakdown[result.route] = routes_breakdown.get(result.route, 0) + 1
        stats = by_type.setdefault(task.task_type, {"total": 0, "correct": 0, "remote": 0})
        stats["total"] += 1
        if is_remote_call(result.route):
            stats["remote"] += 1
        risk_level = decision.risk_level if decision and decision.risk_level else str(result.metadata.get("risk_level") or "")
        risk_stats = by_risk.setdefault(risk_level, {"total": 0, "correct": 0, "remote": 0}) if risk_level else None
        if risk_stats is not None:
            risk_stats["total"] += 1
            if is_remote_call(result.route):
                risk_stats["remote"] += 1
        if expected is not None:
            scored += 1
            if answer_matches(result.answer, expected):
                correct += 1
                stats["correct"] += 1
                if risk_stats is not None:
                    risk_stats["correct"] += 1

    token_metrics = summarize_decision_tokens(decisions or [])
    high_risk = by_risk.get("high", {"total": 0, "correct": 0, "remote": 0})
    return {
        "total_tasks": len(tasks),
        "total": len(tasks),
        "scored": scored,
        "correct": correct,
        "accuracy": correct / scored if scored else None,
        "remote_calls": remote_calls,
        "remote_call_rate": remote_calls / len(tasks) if tasks else 0.0,
        "controlled_unavailable_count": count_controlled_unavailable(results, decisions or []),
        "routes_breakdown": route_breakdown_from_decisions(decisions) if decisions else routes_breakdown,
        "task_type_breakdown": by_type,
        "by_type": by_type,
        "risk_breakdown": by_risk,
        "high_risk_success": high_risk,
        **token_metrics,
    }


def is_remote_call(route: str) -> bool:
    return route in {"remote_fireworks", "gemma_judge"}


def summarize_decision_tokens(decisions: list[RouteDecision]) -> dict[str, int]:
    estimated_input = sum(decision.input_tokens_estimated for decision in decisions)
    estimated_output = sum(decision.output_tokens_estimated for decision in decisions)
    remote_input = sum(decision.remote_input_tokens for decision in decisions)
    remote_output = sum(decision.remote_output_tokens for decision in decisions)
    remote_total = sum(decision.remote_total_tokens for decision in decisions)
    return {
        "estimated_input_tokens": estimated_input,
        "estimated_output_tokens": estimated_output,
        "estimated_total_tokens": estimated_input + estimated_output,
        "remote_input_tokens": remote_input,
        "remote_output_tokens": remote_output,
        "remote_total_tokens": remote_total,
    }


def route_breakdown_from_decisions(decisions: list[RouteDecision] | None) -> dict[str, int]:
    breakdown: dict[str, int] = {}
    for decision in decisions or []:
        breakdown[decision.route] = breakdown.get(decision.route, 0) + 1
    return breakdown


def count_controlled_unavailable(results: list[Result], decisions: list[RouteDecision]) -> int:
    if decisions:
        return sum(1 for decision in decisions if decision.route == "remote_unavailable")
    return sum(1 for result in results if result.route == "remote_unavailable")
