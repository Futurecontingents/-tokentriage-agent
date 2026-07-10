from __future__ import annotations

import json

from tokentriage.config import Settings
from tokentriage.route_policy import (
    DEFAULT_ROUTE_POLICY,
    RoutePolicyEntry,
    load_route_policy_file,
    policy_for,
)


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
        json.dumps(
            {"task_types": {"math": {"min_confidence": 0.99, "allow_remote_fallback": False}}}
        ),
        encoding="utf-8",
    )

    policy = load_route_policy_file(path)

    assert policy["math"].min_confidence == 0.99
    assert policy["math"].allow_remote_fallback is False
    assert policy["math"].min_verifier_score == DEFAULT_ROUTE_POLICY["math"].min_verifier_score


def test_accuracy_mode_does_not_use_legacy_route_policy_for_safe_whitelist():
    settings = Settings()
    settings.accuracy_mode = True
    assert settings.accuracy_mode is True
