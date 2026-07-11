from __future__ import annotations

import json
from pathlib import Path

import pytest

from tokentriage.answer_contract import infer_answer_contract
from tokentriage.features import classify_task
from tokentriage.local_solvers.deterministic import solve_safe_deterministic
from tokentriage.schemas import Task


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        ("Return only integer 7.", "7"),
        ("Return only 3.50 as a number.", "3.50"),
        ("Return only 1e-6.", "1e-6"),
        ("Return exactly true.", "true"),
    ],
)
def test_explicit_literal_solver_requires_complete_directive(prompt, expected):
    task = Task("literal", prompt)
    contract = infer_answer_contract(task)
    candidate = solve_safe_deterministic(task, contract)

    assert candidate is not None
    assert candidate.answer == expected
    assert candidate.metadata["safe_proof"] is True
    assert candidate.metadata["entire_input_consumed"] is True


@pytest.mark.parametrize(
    "prompt",
    [
        "Compute 2 + 5. Return only integer 7.",
        "Return only 1e-6 and explain why.",
        "The desired value might be 7. Return only the answer.",
    ],
)
def test_explicit_literal_solver_abstains_on_mixed_or_incomplete_prompts(prompt):
    task = Task("literal-negative", prompt)

    assert solve_safe_deterministic(task, infer_answer_contract(task)) is None


@pytest.mark.parametrize(
    "fixture",
    [
        "exact_tools_development.json",
        "exact_tools_validation.json",
        "explicit_json_development.json",
        "explicit_json_validation.json",
    ],
)
def test_emergency_exact_tool_family_acceptance_is_exact(fixture: str) -> None:
    path = Path("benchmarks/emergency_accuracy") / fixture
    rows = json.loads(path.read_text(encoding="utf-8"))
    assert len(rows) in {8, 16}
    for family in {str(row.get("family", "explicit_json")) for row in rows}:
        templates = {
            str(row["template"])
            for row in rows
            if row.get("family", "explicit_json") == family
        }
        assert len(templates) >= 8 if len(rows) == 16 else len(templates) >= 4

    for raw in rows:
        task = Task(str(raw["task_id"]), str(raw["prompt"]))
        task.task_type = classify_task(task)
        candidate = solve_safe_deterministic(task, infer_answer_contract(task))
        if raw["expected_supported"]:
            assert candidate is not None, raw["task_id"]
            assert candidate.answer == raw["expected_answer"], raw["task_id"]
        else:
            assert candidate is None, raw["task_id"]
