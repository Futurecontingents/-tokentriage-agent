from __future__ import annotations

import pytest

from tokentriage.answer_contract import infer_answer_contract
from tokentriage.local_solvers.deterministic import solve_safe_deterministic
from tokentriage.schemas import Task


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        (
            "Return JSON with keys record.id, record.state, and record.score. "
            "id=R-22, state=ready, score=97. Return JSON only.",
            {"record": {"id": "R-22", "state": "ready", "score": 97}},
        ),
        (
            "Return JSON with keys ticket, owner, priority, and tags. "
            "ticket=TK-104, owner=Ana, priority=high, tags should include benchmark and router. "
            "Return JSON only.",
            {
                "ticket": "TK-104",
                "owner": "Ana",
                "priority": "high",
                "tags": ["benchmark", "router"],
            },
        ),
        (
            "Return JSON with keys summary.words, summary.sentences, and summary.notes. "
            "words=12, sentences=1, notes should mention hard benchmark. Return JSON only.",
            {"summary": {"words": 12, "sentences": 1, "notes": "hard benchmark"}},
        ),
        (
            "Return JSON with keys config.policy, config.mode, and config.enabled. "
            "policy=auto, mode=gguf, enabled=false. Return JSON only.",
            {"config": {"policy": "auto", "mode": "gguf", "enabled": False}},
        ),
    ],
)
def test_fully_explicit_json_fields_are_proof_backed(prompt: str, expected: object) -> None:
    task = Task("json", prompt, "formatting")
    candidate = solve_safe_deterministic(task, infer_answer_contract(task))

    assert candidate is not None
    assert candidate.answer == expected
    assert candidate.source == "deterministic_explicit_json_v1"


@pytest.mark.parametrize(
    "prompt",
    [
        "Return JSON with keys record.id and record.score. id=R-22. Return JSON only.",
        "Return JSON with keys record.id. id might be R-22. Return JSON only.",
        "Return JSON with keys value and nested.value. value=1, value=2. Return JSON only.",
        "Return JSON with keys total. total=1. Add an explanation.",
    ],
)
def test_ambiguous_or_incomplete_json_fields_abstain(prompt: str) -> None:
    task = Task("json", prompt, "formatting")
    assert solve_safe_deterministic(task, infer_answer_contract(task)) is None
