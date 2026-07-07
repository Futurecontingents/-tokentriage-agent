from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from tokentriage.schemas import CandidateAnswer, VerificationResult


@dataclass(frozen=True, slots=True)
class RoutePolicyEntry:
    min_confidence: float
    min_verifier_score: float
    allow_deterministic: bool = True
    allow_local_llm: bool = True
    allow_remote_fallback: bool = True
    max_estimated_remote_tokens: int | None = None


RoutePolicy = dict[str, RoutePolicyEntry]


DEFAULT_ROUTE_POLICY: RoutePolicy = {
    "math": RoutePolicyEntry(0.92, 0.92),
    "code": RoutePolicyEntry(0.92, 0.92),
    "code_debug": RoutePolicyEntry(0.92, 0.92),
    "code_generation": RoutePolicyEntry(0.92, 0.92),
    "factual_qa": RoutePolicyEntry(0.88, 0.88),
    "logic": RoutePolicyEntry(0.88, 0.88),
    "sentiment": RoutePolicyEntry(0.70, 0.70),
    "ner": RoutePolicyEntry(0.76, 0.76),
    "summarization": RoutePolicyEntry(0.80, 0.80),
    "formatting": RoutePolicyEntry(0.78, 0.78),
    "unknown": RoutePolicyEntry(0.90, 0.90),
}


def default_route_policy() -> RoutePolicy:
    return dict(DEFAULT_ROUTE_POLICY)


def route_policy_from_thresholds(thresholds: dict[str, float]) -> RoutePolicy:
    policy = default_route_policy()
    for task_type, threshold in thresholds.items():
        existing = policy_for(policy, task_type)
        policy[task_type] = replace(existing, min_confidence=threshold, min_verifier_score=threshold)
    return policy


def load_route_policy_file(path: Path, base_policy: RoutePolicy | None = None) -> RoutePolicy:
    policy = dict(base_policy or default_route_policy())
    with path.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    if not isinstance(raw, dict):
        raise ValueError("Route policy file must be a JSON object")

    entries = raw.get("task_types", raw)
    if not isinstance(entries, dict):
        raise ValueError("Route policy task_types must be a JSON object")

    for task_type, entry in entries.items():
        if not isinstance(task_type, str) or not isinstance(entry, dict):
            continue
        policy[task_type] = policy_entry_from_dict(entry, policy_for(policy, task_type))
    return policy


def policy_entry_from_dict(raw: dict[str, Any], base: RoutePolicyEntry) -> RoutePolicyEntry:
    values: dict[str, Any] = {}
    for field in (
        "min_confidence",
        "min_verifier_score",
        "allow_deterministic",
        "allow_local_llm",
        "allow_remote_fallback",
        "max_estimated_remote_tokens",
    ):
        if field in raw:
            values[field] = raw[field]
    return replace(base, **values)


def policy_for(policy: RoutePolicy, task_type: str) -> RoutePolicyEntry:
    return policy.get(task_type, policy.get("unknown", DEFAULT_ROUTE_POLICY["unknown"]))


def accepts_candidate(
    task_type: str,
    candidate: CandidateAnswer,
    verification: VerificationResult,
    policy: RoutePolicy,
) -> bool:
    entry = policy_for(policy, task_type)
    if not verification.is_valid:
        return False
    if candidate.confidence < entry.min_confidence:
        return False
    if verification.score < entry.min_verifier_score:
        return False
    if candidate.source.startswith("deterministic_") and not entry.allow_deterministic:
        return False
    if "local_llm" in candidate.source and not entry.allow_local_llm:
        return False
    return True
