from __future__ import annotations

from tokentriage.model_registry import CRITIC, DIRECT_ANSWER, RuntimeModelRegistry
from tokentriage.research.runtime_architecture_selector import (
    RoleMeasurement,
    RuntimeArchitectureSelector,
)


def test_measurements_override_role_capability_prior() -> None:
    models = ("runtime/models/gemma-e4b", "runtime/models/kimi-reasoning-pro")
    registry = RuntimeModelRegistry.from_allowed_models(models)
    measurements = (
        RoleMeasurement(models[0], DIRECT_ANSWER, 15, 16, 1200, 100.0),
        RoleMeasurement(models[1], DIRECT_ANSWER, 14, 16, 800, 80.0),
    )

    selector = RuntimeArchitectureSelector(registry, measurements)

    assert selector.choose(DIRECT_ANSWER) == models[0]


def test_role_selector_keeps_unknown_future_models_eligible() -> None:
    future = "runtime/models/future-family-v9"
    registry = RuntimeModelRegistry.from_allowed_models((future,))

    assignment = RuntimeArchitectureSelector(registry).assignment()

    assert assignment
    assert set(assignment.values()) == {future}


def test_critic_prefers_independent_model_when_available() -> None:
    models = ("runtime/models/kimi-reasoning-pro", "runtime/models/minimax-large")
    registry = RuntimeModelRegistry.from_allowed_models(models)

    assignment = RuntimeArchitectureSelector(registry).assignment()

    assert assignment[CRITIC] != assignment["semantic_parser"]
