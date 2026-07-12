from __future__ import annotations

import pytest

from tokentriage.config import Settings, parse_allowed_models, parse_stop_sequences

PRIMARY_MODEL = "runtime/models/reasoning-pro"
SECONDARY_MODEL = "runtime/models/general-large"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (PRIMARY_MODEL, (PRIMARY_MODEL,)),
        (f"{PRIMARY_MODEL},{SECONDARY_MODEL}", (PRIMARY_MODEL, SECONDARY_MODEL)),
        (f"{PRIMARY_MODEL}, {SECONDARY_MODEL}", (PRIMARY_MODEL, SECONDARY_MODEL)),
        (f"{PRIMARY_MODEL} {SECONDARY_MODEL}", (PRIMARY_MODEL, SECONDARY_MODEL)),
        (f"{PRIMARY_MODEL}\n{SECONDARY_MODEL}", (PRIMARY_MODEL, SECONDARY_MODEL)),
        (f'["{PRIMARY_MODEL}", "{SECONDARY_MODEL}"]', (PRIMARY_MODEL, SECONDARY_MODEL)),
        (f"['{PRIMARY_MODEL}', '{SECONDARY_MODEL}']", (PRIMARY_MODEL, SECONDARY_MODEL)),
        (f'"{PRIMARY_MODEL}"', (PRIMARY_MODEL,)),
        (f"'{PRIMARY_MODEL}'", (PRIMARY_MODEL,)),
        (f" {PRIMARY_MODEL}, ", (PRIMARY_MODEL,)),
        (f"{PRIMARY_MODEL},{PRIMARY_MODEL}", (PRIMARY_MODEL,)),
        ("", ()),
        ("null", ()),
        ("None", ()),
        ("[]", ()),
        ('""', ()),
    ],
)
def test_parse_allowed_models_normalizes_supported_runner_representations(raw, expected):
    assert parse_allowed_models(raw) == expected


def test_parse_stop_sequences_supports_json_and_delimited_inputs():
    assert parse_stop_sequences('["<stop-1>", "<stop-2>"]') == ("<stop-1>", "<stop-2>")
    assert parse_stop_sequences("<stop-1>||<stop-2>,<stop-3>\n<stop-4>") == (
        "<stop-1>",
        "<stop-2>",
        "<stop-3>",
        "<stop-4>",
    )


def test_settings_reads_local_model_policy_and_stop_sequences(monkeypatch):
    monkeypatch.setenv("LOCAL_MODEL_POLICY", "auto")
    monkeypatch.setenv("LOCAL_POLICY_CONFIG", "configs/local_model_policy.example.json")
    monkeypatch.setenv("LOCAL_GGUF_STOP_SEQUENCES", '["END", "STOP"]')

    settings = Settings()

    assert settings.local_model_policy == "auto"
    assert settings.local_policy_config == "configs/local_model_policy.example.json"
    assert settings.local_gguf_stop_sequences == ("END", "STOP")
    assert settings.local_gguf_n_ctx == 1024
    assert settings.local_gguf_max_tokens == 64
    assert settings.local_gguf_timeout_s == 20.0


def test_semantic_ner_is_disabled_by_default_and_explicitly_enableable(monkeypatch):
    assert Settings().enable_semantic_ner is False
    monkeypatch.setenv("ENABLE_SEMANTIC_NER", "true")
    assert Settings().enable_semantic_ner is True


def test_a2_is_the_default_production_architecture(monkeypatch):
    monkeypatch.delenv("PRODUCTION_ARCHITECTURE", raising=False)
    monkeypatch.delenv("A2_MAX_TOKENS", raising=False)

    settings = Settings()

    assert settings.production_architecture == "a2"
    assert settings.a2_max_tokens == 384


def test_a2_production_settings_are_runtime_configurable(monkeypatch):
    monkeypatch.setenv("PRODUCTION_ARCHITECTURE", "A2")
    monkeypatch.setenv("A2_MAX_TOKENS", "512")

    settings = Settings()

    assert settings.production_architecture == "a2"
    assert settings.a2_max_tokens == 512


def test_c0_environment_activates_only_direct_single_remote_path(monkeypatch):
    values = {
        "RUN_MODE": "remote_all",
        "ACCURACY_MODE": "false",
        "MAX_REMOTE_ATTEMPTS": "1",
        "ENABLE_CATEGORY_PROMPTS": "false",
        "ENABLE_SEMANTIC_NER": "false",
        "ENABLE_FORMAT_REPAIR": "false",
        "ENABLE_ADAPTIVE_RESAMPLING": "false",
        "ENABLE_ADJUDICATION": "false",
        "PRESERVE_REMOTE_CANDIDATE": "true",
        "DISABLE_CACHE": "true",
        "FIREWORKS_PROMPT_STYLE": "strict_final",
        "FIREWORKS_REASONING_MODE": "none",
        "FIREWORKS_RESPONSE_MODE": "contract_native",
        "LOCAL_MODEL_ROLE": "disabled",
        "LOCAL_MODEL_PROVIDER": "disabled",
        "ENABLE_LOCAL_GGUF": "false",
        "MODEL_JUDGE_ENABLED": "false",
    }
    for name, value in values.items():
        monkeypatch.setenv(name, value)

    settings = Settings()

    assert settings.run_mode == "remote_all"
    assert settings.accuracy_mode is False
    assert settings.max_remote_attempts == 1
    assert settings.enable_category_prompts is False
    assert settings.enable_semantic_ner is False
    assert settings.enable_format_repair is False
    assert settings.enable_adaptive_resampling is False
    assert settings.enable_adjudication is False
    assert settings.preserve_remote_candidate is True
    assert settings.disable_cache is True
    assert settings.fireworks_prompt_style == "strict_final"
    assert settings.fireworks_reasoning_mode == "none"
    assert settings.fireworks_response_mode == "contract_native"
    assert settings.local_model_role == "disabled"
    assert settings.local_model_provider == "disabled"
    assert settings.enable_local_gguf is False
    assert settings.model_judge_enabled is False
