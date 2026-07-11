from __future__ import annotations

import json
from pathlib import Path

import pytest

from tokentriage.config import Settings
from tokentriage.model_registry import (
    load_model_registry,
    production_intersection,
    select_registry_model,
)
from tokentriage.providers.fireworks import FireworksProvider, RemoteUnavailable

M9_KIMI = "accounts/fireworks/models/kimi-k2p6"
M9_GLM = "accounts/fireworks/models/glm-5p1"
M9_DEEPSEEK = "accounts/fireworks/models/deepseek-v4-pro"


def test_m9_registry_allows_only_the_three_frozen_production_models() -> None:
    records = load_model_registry(Path("configs/fireworks_model_registry.json"))

    production_ids = {
        record.model_id
        for record in records
        if record.endpoint_confirmed and record.allowed_for_production
    }

    assert production_ids == {M9_KIMI, M9_GLM, M9_DEEPSEEK}


@pytest.mark.parametrize(
    ("runtime_allowed", "expected"),
    [
        ((M9_KIMI,), (M9_KIMI,)),
        ((M9_KIMI, M9_GLM), (M9_KIMI, M9_GLM)),
        ((M9_KIMI, M9_DEEPSEEK), (M9_KIMI, M9_DEEPSEEK)),
        ((M9_GLM,), (M9_GLM,)),
        ((M9_DEEPSEEK,), (M9_DEEPSEEK,)),
        (("accounts/fireworks/models/glm-5p2",), ()),
        (("accounts/fireworks/models/gpt-oss-120b",), ()),
        ((), ()),
    ],
)
def test_m9_registry_intersection_never_promotes_endpoint_only_models(
    runtime_allowed: tuple[str, ...], expected: tuple[str, ...]
) -> None:
    records = load_model_registry(Path("configs/fireworks_model_registry.json"))

    assert production_intersection(runtime_allowed, records) == expected


@pytest.mark.parametrize(
    ("runtime_allowed", "task_type", "expected"),
    [
        ((M9_KIMI,), "logic", M9_KIMI),
        ((M9_KIMI, M9_GLM, M9_DEEPSEEK), "logic", M9_GLM),
        ((M9_KIMI, M9_GLM), "summarization", M9_KIMI),
        ((M9_KIMI, M9_DEEPSEEK), "logic", M9_KIMI),
        ((M9_GLM,), "summarization", M9_GLM),
        ((M9_DEEPSEEK,), "logic", M9_DEEPSEEK),
    ],
)
def test_m9_fallback_priority_uses_only_runtime_intersection(
    runtime_allowed: tuple[str, ...], task_type: str, expected: str
) -> None:
    records = load_model_registry(Path("configs/fireworks_model_registry.json"))
    allowed = production_intersection(runtime_allowed, records)

    assert select_registry_model(task_type, allowed, records) == expected


def test_registry_intersects_runtime_allowlist_and_selects_role(tmp_path):
    path = tmp_path / "registry.json"
    path.write_text(
        json.dumps(
            {
                "models": [
                    {
                        "model_id": "model-math",
                        "endpoint_confirmed": True,
                        "allowed_for_research": True,
                        "allowed_for_production": True,
                        "roles": ["math"],
                        "reasoning_support": "optional",
                        "structured_output_support": True,
                        "prompt_profile": "strict_final",
                        "token_caps": {},
                        "fallback_priority": 1,
                    },
                    {
                        "model_id": "model-fallback",
                        "endpoint_confirmed": True,
                        "allowed_for_research": True,
                        "allowed_for_production": True,
                        "roles": ["all"],
                        "reasoning_support": "none",
                        "structured_output_support": True,
                        "prompt_profile": "strict_final",
                        "token_caps": {},
                        "fallback_priority": 20,
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    records = load_model_registry(path)
    allowed = production_intersection(("unverified", "model-fallback", "model-math"), records)

    assert allowed == ("model-fallback", "model-math")
    assert select_registry_model("math", allowed, records) == "model-math"
    assert select_registry_model("factual_qa", allowed, records) == "model-fallback"


def test_provider_fails_closed_when_registry_has_no_runtime_intersection(tmp_path):
    path = tmp_path / "registry.json"
    path.write_text(
        json.dumps(
            {
                "models": [
                    {
                        "model_id": "verified",
                        "endpoint_confirmed": True,
                        "allowed_for_research": True,
                        "allowed_for_production": True,
                        "roles": ["all"],
                        "reasoning_support": "none",
                        "structured_output_support": True,
                        "prompt_profile": "strict_final",
                        "token_caps": {},
                        "fallback_priority": 1,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    settings = Settings()
    settings.allow_remote = True
    settings.fireworks_api_key = "secret"
    settings.fireworks_base_url = "https://example.invalid/v1"
    settings.allowed_models = ("runtime-only",)
    settings.model_registry_path = path
    provider = FireworksProvider(settings)

    with pytest.raises(RemoteUnavailable, match="intersects"):
        provider.select_model_for("math")
