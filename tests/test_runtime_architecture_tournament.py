from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from tokentriage.model_registry import RuntimeModelRegistry

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "run_runtime_architecture_tournament.py"
SPEC = importlib.util.spec_from_file_location("runtime_tournament", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def test_pilot_matrix_covers_every_runtime_model() -> None:
    models = (
        "runtime/models/gemma-e4b",
        "runtime/models/kimi-reasoning-pro",
        "runtime/models/minimax-large",
        "runtime/models/future-family-v1",
    )
    matrix = MODULE.candidate_matrix(RuntimeModelRegistry.from_allowed_models(models), "pilot")

    for model in models:
        assert any(row.architecture == "direct" and model in row.roles.values() for row in matrix)
        assert any(row.architecture == "semantic_parser" and model in row.roles.values() for row in matrix)
        assert any(row.architecture == "hybrid" and model in row.roles.values() for row in matrix)


def test_role_screen_places_every_model_in_every_role() -> None:
    models = ("runtime/models/gemma-e4b", "runtime/models/kimi-pro")
    matrix = MODULE.candidate_matrix(RuntimeModelRegistry.from_allowed_models(models), "role_screen")

    role_rows = [row for row in matrix if row.architecture == "role_probe"]
    for model in models:
        for role in MODULE.RUNTIME_ROLES:
            assert any(row.roles.get(role) == model for row in role_rows)


def test_empty_runtime_registry_produces_no_candidates() -> None:
    assert MODULE.candidate_matrix(RuntimeModelRegistry.from_allowed_models(()), "pilot") == []
