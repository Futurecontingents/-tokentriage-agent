from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tokentriage.decision_log import RouteDecision
from tokentriage.eval.metrics import answer_matches, expected_answer
from tokentriage.schemas import Result, Task


def build_failure_report(tasks: list[Task], results: list[Result], decisions: list[RouteDecision]) -> dict[str, Any]:
    by_id = {result.id: result for result in results}
    decision_by_id = {decision.task_id: decision for decision in decisions}
    task_type_breakdown: dict[str, dict[str, int]] = {}
    risk_breakdown: dict[str, dict[str, int]] = {}
    route_breakdown: dict[str, dict[str, int]] = {}
    solver_breakdown: dict[str, dict[str, int]] = {}
    incorrect_task_ids: list[str] = []
    unavailable_task_ids: list[str] = []
    candidates_for_remote_fallback: list[str] = []

    correct = 0
    for task in tasks:
        result = by_id.get(task.id)
        decision = decision_by_id.get(task.id)
        expected = expected_answer(task)
        is_correct = bool(result and expected is not None and answer_matches(result.answer, expected))
        if is_correct:
            correct += 1
        else:
            incorrect_task_ids.append(task.id)

        route = decision.route if decision else (result.route if result else "missing_result")
        solver = decision.solver if decision else route
        task_type = decision.task_type if decision else task.task_type
        risk_level = decision.risk_level if decision else str(result.metadata.get("risk_level") if result else "")
        unavailable = route in {"local_unavailable", "remote_unavailable", "remote_error"}
        if unavailable:
            unavailable_task_ids.append(task.id)
        if not is_correct and (not decision or not decision.used_remote):
            candidates_for_remote_fallback.append(task.id)

        update_breakdown(task_type_breakdown, task_type, is_correct, unavailable)
        if risk_level:
            update_breakdown(risk_breakdown, risk_level, is_correct, unavailable)
        update_breakdown(route_breakdown, route, is_correct, unavailable)
        update_breakdown(solver_breakdown, solver, is_correct, unavailable)

    return {
        "total_tasks": len(tasks),
        "correct": correct,
        "incorrect": len(tasks) - correct,
        "task_type_breakdown": task_type_breakdown,
        "risk_breakdown": risk_breakdown,
        "route_breakdown": route_breakdown,
        "solver_breakdown": solver_breakdown,
        "incorrect_task_ids": incorrect_task_ids,
        "unavailable_task_ids": unavailable_task_ids,
        "controlled_unavailable_count": len(unavailable_task_ids),
        "routes_breakdown": count_by(decision.route for decision in decisions),
        "candidates_for_remote_fallback": candidates_for_remote_fallback,
    }


def build_calibration_report(tasks: list[Task], results: list[Result], decisions: list[RouteDecision]) -> dict[str, Any]:
    failure_report = build_failure_report(tasks, results, decisions)
    correct = int(failure_report["correct"])
    estimated_total = sum(decision.input_tokens_estimated + decision.output_tokens_estimated for decision in decisions)
    unavailable_count = int(failure_report["controlled_unavailable_count"])
    per_type = accuracy_summary(failure_report["task_type_breakdown"])
    per_risk = accuracy_summary(failure_report["risk_breakdown"])
    per_route = accuracy_summary(failure_report["route_breakdown"])
    per_solver = accuracy_summary(failure_report["solver_breakdown"])
    mode = common_mode(decisions)

    return {
        "total_tasks": len(tasks),
        "mode": mode,
        "accuracy": correct / len(tasks) if tasks else None,
        "per_task_type_accuracy": per_type,
        "per_risk_accuracy": per_risk,
        "high_risk_task_success": per_risk.get("high", {"total": 0, "correct": 0, "accuracy": 0.0}),
        "per_route_accuracy": per_route,
        "per_solver_accuracy": per_solver,
        "estimated_tokens_per_correct_answer": estimated_total / correct if correct else None,
        "unavailable_rate": unavailable_count / len(tasks) if tasks else 0.0,
        "suggested_next_actions": suggest_actions(per_type, mode),
        "notes": [
            "No real remote quality is inferred from dry-run remote_unavailable tasks.",
            "Suggestions are heuristic and should be revisited after larger fixtures or credentialed remote_all eval.",
        ],
    }


def build_failure_pool(
    tasks: list[Task], results: list[Result], decisions: list[RouteDecision]
) -> list[dict[str, Any]]:
    """Evaluator-only research records; production never imports fixture truth."""
    by_id = {result.id: result for result in results}
    decision_by_id = {decision.task_id: decision for decision in decisions}
    records: list[dict[str, Any]] = []
    for task in tasks:
        result = by_id.get(task.id)
        decision = decision_by_id.get(task.id)
        expected = expected_answer(task)
        metadata = result.metadata if result else {}
        attempts = metadata.get("attempts", metadata.get("remote_attempts", []))
        candidates = attempts if isinstance(attempts, list) else []
        final_answer = result.answer if result else None
        correct = expected is not None and result is not None and answer_matches(final_answer, expected)
        candidate_outcomes = candidate_outcome_records(candidates, expected)
        records.append(
            {
                "task_id": task.id,
                "category": task.task_type,
                "answer_contract": metadata.get("answer_contract"),
                "expected_answer": expected,
                "candidate_answers": candidates,
                "candidate_sources": [item["source"] for item in candidate_outcomes],
                "correct_candidates": [item for item in candidate_outcomes if item["correct"]],
                "wrong_candidates": [item for item in candidate_outcomes if not item["correct"]],
                "final_answer": final_answer,
                "final_route": result.route if result else "missing_result",
                "model_hash": metadata.get("model_hash", ""),
                "prompt_version": metadata.get("prompt_version", ""),
                "seed": metadata.get("seed", ""),
                "validator_result": metadata.get("verification_reasons", []),
                "proof_level": metadata.get("proof_level", "unknown"),
                "selection_reason": metadata.get("local_rejection_reason", ""),
                "correct": correct,
                "failure_class": failure_class(
                    task, result, expected, correct, candidate_outcomes
                ),
                "latency_ms": metadata.get("latency_ms"),
                "peak_rss": metadata.get("peak_rss", ""),
                "fireworks_calls": int(bool(result and result.route == "remote_fireworks")),
                "fireworks_tokens": metadata.get("remote_usage", {}),
                "risk_level": decision.risk_level if decision else metadata.get("risk_level", ""),
            }
        )
    return records


def candidate_outcome_records(candidates: list[object], expected: Any) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for candidate in candidates:
        if not isinstance(candidate, dict) or "answer" not in candidate:
            continue
        answer = candidate.get("answer")
        records.append(
            {
                "source": str(candidate.get("source", "unknown")),
                "answer": answer,
                "correct": expected is not None and answer_matches(answer, expected),
            }
        )
    return records


def failure_class(
    task: Task,
    result: Result | None,
    expected: Any,
    correct: bool,
    candidate_outcomes: list[dict[str, Any]],
) -> str:
    if result is None:
        return "missing_result"
    if correct:
        return "correct"
    local = [item for item in candidate_outcomes if str(item["source"]).startswith("local")]
    remote = [item for item in candidate_outcomes if "fireworks" in str(item["source"])]
    if local and all(not bool(item["correct"]) for item in local):
        if remote and any(bool(item["correct"]) for item in remote):
            return "fireworks_correct_local_wrong"
        return "all_local_candidates_wrong"
    if local and any(bool(item["correct"]) for item in local):
        if remote and all(not bool(item["correct"]) for item in remote):
            return "local_correct_fireworks_wrong"
        return "local_correct_selector_missed"
    reasons = " ".join(str(item) for item in result.metadata.get("verification_reasons", []))
    if "truncated" in reasons:
        return "truncation"
    if "timeout" in reasons:
        return "timeout"
    if result.route == "remote_unavailable":
        return "remote_unavailable"
    if task.task_type == "ner":
        return "ner_coverage_failure"
    if task.task_type == "summarization":
        return "summary_constraint_failure"
    if task.task_type == "logic":
        return "logic_failure"
    if task.task_type == "math":
        return "math_translation_failure"
    if task.task_type in {"code_debug", "code_generation"}:
        return "code_execution_failure"
    return "incorrect_unclassified"


def update_breakdown(container: dict[str, dict[str, int]], key: str, is_correct: bool, unavailable: bool) -> None:
    item = container.setdefault(key, {"total": 0, "correct": 0, "incorrect": 0, "unavailable": 0})
    item["total"] += 1
    if is_correct:
        item["correct"] += 1
    else:
        item["incorrect"] += 1
    if unavailable:
        item["unavailable"] += 1


def accuracy_summary(raw: dict[str, dict[str, int]]) -> dict[str, dict[str, float | int]]:
    summary: dict[str, dict[str, float | int]] = {}
    for key, item in raw.items():
        total = item["total"]
        summary[key] = {
            **item,
            "accuracy": item["correct"] / total if total else 0.0,
            "unavailable_rate": item["unavailable"] / total if total else 0.0,
        }
    return summary


def suggest_actions(per_type: dict[str, dict[str, float | int]], mode: str) -> dict[str, str]:
    actions: dict[str, str] = {}
    for task_type, stats in per_type.items():
        total = int(stats["total"])
        accuracy = float(stats["accuracy"])
        unavailable_rate = float(stats["unavailable_rate"])
        if mode == "remote_all" and unavailable_rate > 0:
            action = "configure Fireworks credentials"
        elif unavailable_rate > 0:
            action = "force remote fallback"
        elif accuracy >= 0.99:
            action = "keep deterministic"
        elif accuracy >= 0.75:
            action = "add verifier"
        else:
            action = "needs local LLM"
        if total < 3:
            action = f"{action}; needs more fixtures"
        actions[task_type] = action
    return actions


def common_mode(decisions: list[RouteDecision]) -> str:
    modes = {decision.mode for decision in decisions}
    if len(modes) == 1:
        return next(iter(modes))
    return "mixed"


def count_by(values: Any) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        key = str(value)
        counts[key] = counts.get(key, 0) + 1
    return counts


def write_json_report(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
