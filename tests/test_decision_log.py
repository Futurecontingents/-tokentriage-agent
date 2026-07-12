from __future__ import annotations

import json

from tokentriage.decision_log import build_route_decision, write_decision_log
from tokentriage.schemas import Result, Task


def test_remote_all_dry_run_has_zero_remote_tokens_and_estimated_input_tokens():
    task = Task(id="qa", prompt="Who wrote Pride and Prejudice?", task_type="factual_qa")
    result = Result(
        id="qa",
        answer="",
        route="remote_unavailable",
        confidence=0.0,
        metadata={
            "task_type": "factual_qa",
            "mode": "remote_all",
            "remote_unavailable": "missing key",
        },
    )

    decision = build_route_decision(task, result, "remote_all")

    assert decision.route == "remote_unavailable"
    assert decision.used_remote is False
    assert decision.remote_total_tokens == 0
    assert decision.input_tokens_estimated > 0


def test_mocked_fireworks_usage_is_parsed_into_remote_token_counts():
    task = Task(id="qa", prompt="Question?", task_type="factual_qa")
    result = Result(
        id="qa",
        answer="Answer.",
        route="remote_fireworks",
        confidence=0.96,
        metadata={
            "task_type": "factual_qa",
            "mode": "remote_all",
            "model": "test-model",
            "remote_usage": {"prompt_tokens": 8, "completion_tokens": 3, "total_tokens": 11},
        },
    )

    decision = build_route_decision(task, result, "remote_all")

    assert decision.used_remote is True
    assert decision.remote_model == "test-model"
    assert decision.remote_input_tokens == 8
    assert decision.remote_output_tokens == 3
    assert decision.remote_total_tokens == 11


def test_decision_log_writes_jsonl(tmp_path):
    task = Task(id="math", prompt="What is 2 + 2?", task_type="math")
    result = Result(
        id="math",
        answer="4",
        route="deterministic_math",
        confidence=0.98,
        metadata={
            "task_type": "math",
            "verification_reasons": ["deterministic_math", "numeric_answer"],
        },
    )
    decision = build_route_decision(task, result, "local_only")
    path = tmp_path / "decisions.jsonl"

    write_decision_log(path, [decision])

    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["task_id"] == "math"
    assert payload["route"] == "deterministic"
    assert payload["solver"] == "deterministic_math"
    assert "deterministic_math" in payload["reason"]
