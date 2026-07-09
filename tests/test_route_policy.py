from __future__ import annotations

import json
from dataclasses import replace

from tokentriage.config import Settings
from tokentriage.route_policy import (
    DEFAULT_ROUTE_POLICY,
    RoutePolicyEntry,
    load_route_policy_file,
    policy_for,
)
from tokentriage.router import TokenEfficientRouter
from tokentriage.schemas import CandidateAnswer, Task


class FailingRemoteProvider:
    def solve(self, task: Task) -> CandidateAnswer:  # pragma: no cover - assertion failure path
        raise AssertionError(f"remote provider should not be called for {task.id}")


def test_route_policy_defaults_cover_known_task_types():
    for task_type in (
        "math",
        "code",
        "code_debug",
        "code_generation",
        "factual_qa",
        "logic",
        "sentiment",
        "ner",
        "summarization",
        "formatting",
        "unknown",
    ):
        entry = policy_for(DEFAULT_ROUTE_POLICY, task_type)
        assert isinstance(entry, RoutePolicyEntry)
        assert 0.0 <= entry.min_confidence <= 1.0
        assert 0.0 <= entry.min_verifier_score <= 1.0


def test_route_policy_json_override(tmp_path):
    path = tmp_path / "route_policy.json"
    path.write_text(
        json.dumps({"task_types": {"math": {"min_confidence": 0.99, "allow_remote_fallback": False}}}),
        encoding="utf-8",
    )

    policy = load_route_policy_file(path)

    assert policy["math"].min_confidence == 0.99
    assert policy["math"].allow_remote_fallback is False
    assert policy["math"].min_verifier_score == DEFAULT_ROUTE_POLICY["math"].min_verifier_score


def test_router_uses_route_policy_thresholds_for_local_acceptance():
    settings = Settings()
    settings.allow_remote = False
    settings.route_policy["math"] = replace(
        settings.route_policy["math"],
        min_confidence=0.99,
        min_verifier_score=0.99,
    )
    router = TokenEfficientRouter(settings)

    result = router.solve_task(Task(id="m", prompt="What is 2 + 2?", task_type="math"), mode="local_only")

    assert result.answer == "4"
    assert result.route == "fallback_best_local:deterministic_math"


def test_route_policy_can_disable_remote_fallback():
    settings = Settings()
    settings.route_policy["factual_qa"] = replace(
        settings.route_policy["factual_qa"],
        allow_remote_fallback=False,
    )
    router = TokenEfficientRouter(settings, remote_provider=FailingRemoteProvider())

    result = router.solve_task(Task(id="qa", prompt="Who wrote Emma?", task_type="factual_qa"), mode="router")

    assert result.route == "no_answer"
    assert result.metadata["remote_skipped"] == "route_policy_disallowed"
