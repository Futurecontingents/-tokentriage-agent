from __future__ import annotations

from tokentriage.config import Settings, parse_allowed_models
from tokentriage.model_registry import (
    CHEAP,
    CODE,
    CRITIC,
    DIRECT_ANSWER,
    FALLBACK,
    GENERAL,
    REASONING,
    SEMANTIC_PARSER,
    STRONG,
    RuntimeModelRegistry,
    classify_runtime_model,
    production_intersection,
    select_capability_model,
)
from tokentriage.providers.fireworks import FireworksProvider


def test_one_runtime_model_is_used_for_every_task_type() -> None:
    only_model = "runtime/models/future-general-v1"
    registry = RuntimeModelRegistry.from_allowed_models((only_model,))

    assert registry.model_ids == (only_model,)
    assert registry.select_for_task("factual_qa") == only_model
    assert registry.select_for_task("code_generation") == only_model


def test_multiple_runtime_models_are_selected_by_capability() -> None:
    general = "runtime/models/general-large"
    code = "runtime/models/future-code-pro"
    reasoning = "runtime/models/reasoning-standard"
    registry = RuntimeModelRegistry.from_allowed_models((general, code, reasoning))

    assert registry.select_for_task("code_generation") == code
    assert registry.select_for_task("math") == code
    assert registry.select_for_task("factual_qa") == general


def test_two_runtime_models_support_primary_and_dynamic_alternate() -> None:
    primary = "runtime/models/reasoning-pro"
    alternate = "runtime/models/general-large"
    registry = RuntimeModelRegistry.from_allowed_models((primary, alternate))

    assert registry.select_for_task("math") == primary
    assert registry.select_for_task("math", exclude=(primary,)) == alternate


def test_ten_runtime_models_are_all_preserved_and_selectable() -> None:
    allowed = tuple(f"future-provider/models/model-{index}" for index in range(9)) + (
        "future-provider/models/code-pro",
    )
    registry = RuntimeModelRegistry.from_allowed_models(allowed)

    assert len(registry.model_ids) == 10
    assert set(registry.model_ids) == set(allowed)
    assert registry.select_for_task("code_generation") == "future-provider/models/code-pro"


def test_unknown_future_model_remains_eligible() -> None:
    future = "new-provider/models/alpha-2030"
    capabilities = classify_runtime_model(future)
    registry = RuntimeModelRegistry.from_allowed_models((future,))

    assert capabilities.capabilities == frozenset({GENERAL})
    assert capabilities.chat_eligible is True
    assert registry.select_for_task("unknown") == future


def test_reordered_allowlist_produces_same_capability_selection() -> None:
    models = (
        "runtime/models/general-large",
        "runtime/models/future-code-pro",
        "runtime/models/reasoning-standard",
    )
    forward = RuntimeModelRegistry.from_allowed_models(models)
    reverse = RuntimeModelRegistry.from_allowed_models(reversed(models))

    for task_type in ("code_debug", "math", "factual_qa", "sentiment", "unknown"):
        assert forward.select_for_task(task_type) == reverse.select_for_task(task_type)


def test_empty_allowlist_builds_empty_registry() -> None:
    registry = RuntimeModelRegistry.from_allowed_models(())

    assert registry.model_ids == ()
    assert registry.select_for_task("math") == ""


def test_duplicate_ids_are_removed_without_reordering_unique_ids() -> None:
    first = "runtime/models/general-large"
    second = "runtime/models/future-code-pro"
    registry = RuntimeModelRegistry.from_allowed_models((first, first, second, first, second))

    assert registry.model_ids == (first, second)


def test_family_and_cost_categories_are_soft_id_inferences() -> None:
    gemma_small = classify_runtime_model("runtime/models/gemma-e4b")
    kimi_code = classify_runtime_model("runtime/models/kimi-next-code")
    minimax = classify_runtime_model("runtime/models/minimax-next")

    assert {GENERAL, CHEAP, "gemma"} <= gemma_small.capabilities
    assert {GENERAL, REASONING, CODE, STRONG, "kimi"} <= kimi_code.capabilities
    assert {GENERAL, STRONG, "minimax"} <= minimax.capabilities


def test_family_detection_tolerates_case_separators_and_version_suffixes() -> None:
    assert classify_runtime_model("provider/models/Google_Gemma4-E4B").family == "gemma"
    assert classify_runtime_model("provider/models/moonshot-KIMI2").family == "kimi"
    assert classify_runtime_model("provider/models/Mini_Max3").family == "minimax"
    assert classify_runtime_model("provider/models/notgemmatic").family == "unknown"


def test_role_assignment_is_runtime_driven_and_uses_distinct_alternates() -> None:
    models = (
        "runtime/models/gemma-e4b",
        "runtime/models/kimi-reasoning-pro",
        "runtime/models/minimax-large",
    )
    registry = RuntimeModelRegistry.from_allowed_models(models)
    assignment = registry.role_assignment()

    assert set(assignment.values()) <= set(models)
    assert assignment[DIRECT_ANSWER]
    assert assignment[SEMANTIC_PARSER]
    assert assignment[CRITIC] != assignment[SEMANTIC_PARSER]
    assert assignment[FALLBACK] != assignment[DIRECT_ANSWER]


def test_runtime_allowlist_is_never_narrowed_by_static_records() -> None:
    runtime_allowed = (
        "new-provider/models/unseen-a",
        "new-provider/models/unseen-b",
    )

    assert production_intersection(runtime_allowed, object()) == runtime_allowed


def test_compatibility_helper_selects_from_runtime_ids_only() -> None:
    allowed = (
        "runtime/models/future-code-pro",
        "runtime/models/general-large",
    )

    assert select_capability_model("code_generation", allowed) == allowed[0]
    assert select_capability_model("factual_qa", allowed) == allowed[1]


def test_provider_ignores_legacy_static_registry_environment(monkeypatch) -> None:
    monkeypatch.setenv("ALLOWED_MODELS", "runtime/models/future-general-v1")
    monkeypatch.setenv("MODEL_REGISTRY_PATH", "/does/not/exist.json")
    monkeypatch.setenv("FIREWORKS_MODEL", "not-runtime-authorized")
    monkeypatch.setenv("FIREWORKS_MODEL_RANKING", "not-runtime-authorized")
    settings = Settings()
    settings.allow_remote = True
    settings.fireworks_api_key = "test-key"
    settings.fireworks_base_url = "https://example.invalid/v1"

    provider = FireworksProvider(settings)

    assert provider.production_allowed_models == ("runtime/models/future-general-v1",)
    assert provider.select_model_for("math") == "runtime/models/future-general-v1"


def test_parse_allowed_models_handles_runner_forms_and_duplicates() -> None:
    assert parse_allowed_models(
        '["runtime/models/a", "runtime/models/b", "runtime/models/a"]'
    ) == ("runtime/models/a", "runtime/models/b")
