from __future__ import annotations

import json
from pathlib import Path

import pytest

from tokentriage.config import Settings
from tokentriage.model_registry import (
    classify_runtime_model,
    compatibility_partner,
    filter_chat_models,
    load_model_registry,
    production_intersection,
    provider_request_model,
    select_capability_model,
    select_registry_model,
)
from tokentriage.providers.fireworks import FireworksProvider

MINIMAX = "accounts/fireworks/models/minimax-m3"
KIMI = "accounts/fireworks/models/kimi-k2p7-code"


def test_current_registry_contains_only_actual_documented_model_families() -> None:
    records = load_model_registry(Path("configs/fireworks_model_registry.json"))

    production_ids = {
        record.model_id
        for record in records
        if record.endpoint_confirmed and record.allowed_for_production
    }

    assert production_ids == {
        "accounts/fireworks/models/minimax-m3",
        "accounts/fireworks/models/kimi-k2p7-code",
    }


@pytest.mark.parametrize(
    "runtime_allowed",
    [
        (MINIMAX,),
        (KIMI,),
        (MINIMAX, KIMI),
        ("minimax-m3", "kimi-k2p7-code"),
        ("runtime-chat-model",),
        (),
    ],
)
def test_runtime_allowlist_is_authoritative_even_for_models_absent_from_registry(
    runtime_allowed: tuple[str, ...],
) -> None:
    records = load_model_registry(Path("configs/fireworks_model_registry.json"))

    assert production_intersection(runtime_allowed, records) == runtime_allowed


@pytest.mark.parametrize(
    ("runtime_allowed", "task_type", "expected"),
    [
        ((MINIMAX, KIMI), "logic", MINIMAX),
        ((MINIMAX, KIMI), "code_debug", KIMI),
        ((MINIMAX, KIMI), "code_generation", KIMI),
        ((MINIMAX,), "code_generation", MINIMAX),
        ((KIMI,), "summarization", KIMI),
    ],
)
def test_current_registry_roles_use_only_runtime_authorized_models(
    runtime_allowed: tuple[str, ...], task_type: str, expected: str
) -> None:
    records = load_model_registry(Path("configs/fireworks_model_registry.json"))
    allowed = production_intersection(runtime_allowed, records)

    assert select_registry_model(task_type, allowed, records) == expected


def test_registry_roles_select_only_from_authoritative_runtime_allowlist(tmp_path):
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

    assert allowed == ("unverified", "model-fallback", "model-math")
    assert select_registry_model("math", allowed, records) == "model-math"
    assert select_registry_model("factual_qa", allowed, records) == "model-fallback"


def test_provider_accepts_runtime_model_absent_from_historical_registry(tmp_path):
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

    assert provider.select_model_for("math") == "runtime-only"


@pytest.mark.parametrize(
    ("model_id", "family"),
    [
        ("minimax-m3", "minimax"),
        ("accounts/fireworks/models/minimax-m3", "minimax"),
        ("kimi-k2p7-code", "kimi"),
        ("accounts/fireworks/models/kimi-k2p7-code", "kimi"),
        ("gemma-4-31b-it", "gemma"),
        ("accounts/fireworks/models/gemma-4-26b-a4b-it", "gemma"),
    ],
)
def test_runtime_capability_classifier_preserves_exact_ids(model_id, family):
    capability = classify_runtime_model(model_id)

    assert capability.model_id == model_id
    assert capability.family == family
    assert capability.chat_eligible is True


def test_dynamic_roles_choose_exact_supplied_ids() -> None:
    allowed = (
        "minimax-m3",
        "accounts/fireworks/models/kimi-k2p7-code",
        "gemma-4-31b-it",
    )

    assert select_capability_model("code_generation", allowed) == allowed[1]
    assert select_capability_model("logic", allowed) == allowed[1]
    assert select_capability_model("factual_qa", allowed) == allowed[0]
    assert select_capability_model("formatting", allowed) == allowed[2]


def test_filter_removes_only_clearly_non_chat_models() -> None:
    allowed = (
        "gemma-4-31b-it",
        "accounts/fireworks/models/text-embedding-3",
        "accounts/fireworks/models/flux-1-dev",
        "custom-vision-language-chat",
    )

    assert filter_chat_models(allowed) == (allowed[0], allowed[3])


@pytest.mark.parametrize(
    ("short_id", "full_id"),
    [
        ("minimax-m3", "accounts/fireworks/models/minimax-m3"),
        ("kimi-k2p7-code", "accounts/fireworks/models/kimi-k2p7-code"),
    ],
)
def test_proven_compatibility_map_is_bijective(short_id, full_id):
    assert compatibility_partner(short_id) == full_id
    assert compatibility_partner(full_id) == short_id
    assert provider_request_model(short_id) == full_id
    assert provider_request_model(full_id) == full_id


def test_unproven_model_id_is_never_rewritten() -> None:
    model_id = "gemma-4-31b-it"

    assert compatibility_partner(model_id) == ""
    assert provider_request_model(model_id) == model_id
