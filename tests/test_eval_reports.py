from __future__ import annotations

from tokentriage.decision_log import build_route_decision
from tokentriage.eval.reports import (
    build_calibration_report,
    build_failure_pool,
    build_failure_report,
)
from tokentriage.schemas import Result, Task


def sample_report_inputs():
    tasks = [
        Task(id="m1", prompt="What is 2 + 2?", task_type="math", raw={"expected": "4"}),
        Task(id="q1", prompt="Who wrote Emma?", task_type="factual_qa", raw={"expected": "Jane Austen"}),
    ]
    results = [
        Result(id="m1", answer="4", route="deterministic_math", confidence=0.98, metadata={"task_type": "math"}),
        Result(
            id="q1",
            answer="",
            route="remote_unavailable",
            confidence=0.0,
            metadata={"task_type": "factual_qa", "mode": "remote_all", "remote_unavailable": "missing key"},
        ),
    ]
    decisions = [build_route_decision(task, result, "router") for task, result in zip(tasks, results, strict=True)]
    return tasks, results, decisions


def test_failure_report_includes_incorrect_and_unavailable_task_ids():
    tasks, results, decisions = sample_report_inputs()

    report = build_failure_report(tasks, results, decisions)

    assert report["total_tasks"] == 2
    assert report["correct"] == 1
    assert report["incorrect_task_ids"] == ["q1"]
    assert report["unavailable_task_ids"] == ["q1"]
    assert report["candidates_for_remote_fallback"] == ["q1"]
    assert report["route_breakdown"]["remote_unavailable"]["incorrect"] == 1


def test_calibration_report_includes_route_and_task_type_summaries():
    tasks, results, decisions = sample_report_inputs()

    report = build_calibration_report(tasks, results, decisions)

    assert report["per_task_type_accuracy"]["math"]["accuracy"] == 1.0
    assert report["per_route_accuracy"]["remote_unavailable"]["accuracy"] == 0.0
    assert report["per_solver_accuracy"]["deterministic_math"]["accuracy"] == 1.0
    assert report["estimated_tokens_per_correct_answer"] is not None
    assert "factual_qa" in report["suggested_next_actions"]


def test_failure_pool_is_evaluator_only_and_records_candidate_metadata():
    task = Task(
        id="x",
        prompt="What is 2 + 2?",
        task_type="math",
        raw={"expected_answer": 4},
    )
    result = Result(
        id="x",
        answer=4,
        route="deterministic_safe_arithmetic",
        confidence=1.0,
        metadata={"proof_level": "proven", "attempts": [{"answer": "4"}]},
    )
    decision = build_route_decision(task, result, "local_only")

    records = build_failure_pool([task], [result], [decision])

    assert records[0]["expected_answer"] == 4
    assert records[0]["correct_candidates"] == [
        {"source": "unknown", "answer": "4", "correct": True}
    ]
    assert records[0]["candidate_answers"] == [{"answer": "4"}]
    assert records[0]["correct"] is True
    assert records[0]["proof_level"] == "proven"
