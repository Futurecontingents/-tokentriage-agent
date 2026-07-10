from __future__ import annotations

from tokentriage.config import Settings, parse_stop_sequences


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
