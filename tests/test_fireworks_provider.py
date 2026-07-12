from __future__ import annotations

from typing import Any

import pytest

from tokentriage.config import Settings
from tokentriage.providers.fireworks import (
    FireworksProvider,
    RemoteFailure,
    RemoteUnavailable,
    build_messages,
)
from tokentriage.schemas import Task


class FakeResponse:
    def __init__(
        self, payload: dict[str, Any], status_code: int = 200, headers: dict[str, str] | None = None
    ) -> None:
        self.payload = payload
        self.status_code = status_code
        self.headers = headers or {}

    def json(self) -> dict[str, Any]:
        return self.payload


def configured_settings() -> Settings:
    settings = Settings()
    settings.allow_remote = True
    settings.fireworks_api_key = "test-key"
    settings.fireworks_base_url = "https://fireworks.test/v1"
    settings.fireworks_model = ""
    settings.allowed_models = ("first-model", "second-model")
    settings.strict_allowed_models = True
    settings.fireworks_model_ranking = ("second-model", "first-model")
    settings.fireworks_response_mode = "json_object"
    return settings


def test_v3_kimi_budget_defaults_match_selected_a1_configuration(monkeypatch):
    for name in (
        "FIREWORKS_MAX_TOKENS_SIMPLE",
        "FIREWORKS_MAX_TOKENS_DEFAULT",
        "FIREWORKS_MAX_TOKENS_REASONING",
        "FIREWORKS_MAX_TOKENS_CODE",
        "FIREWORKS_MAX_TOKENS_STRUCTURED",
        "FIREWORKS_MAX_TOKENS_SUMMARIZATION",
    ):
        monkeypatch.delenv(name, raising=False)

    settings = Settings()

    assert (
        settings.fireworks_max_tokens_simple,
        settings.fireworks_max_tokens_default,
        settings.fireworks_max_tokens_reasoning,
        settings.fireworks_max_tokens_code,
        settings.fireworks_max_tokens_structured,
        settings.fireworks_max_tokens_summarization,
    ) == (256, 1024, 1024, 1536, 512, 512)
    assert settings.fireworks_response_mode == "contract_native"


def test_provider_uses_ranked_allowlisted_model_and_preserves_json_type(monkeypatch):
    settings = configured_settings()
    captured: dict[str, Any] = {}

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured.update({"url": url, "headers": headers, "json": json, "timeout": timeout})
        return FakeResponse(
            {
                "choices": [{"message": {"content": '{"answer": 4}'}, "finish_reason": "stop"}],
                "usage": {"total_tokens": 9},
            }
        )

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    result = FireworksProvider(settings).solve(
        Task(id="m", prompt="What is 2 + 2?", task_type="math")
    )

    assert result.answer == 4
    assert result.metadata["model"] == "second-model"
    assert captured["json"]["model"] == "second-model"
    assert captured["json"]["response_format"] == {"type": "json_object"}
    assert captured["timeout"] == (
        settings.remote_connect_timeout_s,
        settings.remote_read_timeout_s,
    )
    assert result.metadata["remote_diagnostics"]["finish_reason"] == "stop"
    assert result.metadata["remote_diagnostics"]["raw_content_length"] == len('{"answer": 4}')
    assert "FIREWORKS_API_KEY" not in str(result.metadata)


def test_provider_preserves_short_authorization_with_proven_request_compatibility(monkeypatch):
    settings = configured_settings()
    settings.allowed_models = ("minimax-m3",)
    settings.fireworks_model_ranking = ()
    captured: dict[str, Any] = {}

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured.update({"json": json})
        return FakeResponse({"choices": [{"message": {"content": "ok"}}], "usage": {}})

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    FireworksProvider(settings).solve(Task(id="x", prompt="Return ok", task_type="unknown"))

    assert captured["json"]["model"] == "accounts/fireworks/models/minimax-m3"


def test_direct_probe_can_disable_compatibility_mapping(monkeypatch):
    settings = configured_settings()
    settings.allowed_models = ("minimax-m3",)
    captured: dict[str, Any] = {}

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured.update({"json": json})
        return FakeResponse({"choices": [{"message": {"content": "ok"}}], "usage": {}})

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    FireworksProvider(settings).chat_completion(
        model="minimax-m3",
        messages=[{"role": "user", "content": "Return ok"}],
        max_tokens=16,
        response_format=False,
        use_compatibility_mapping=False,
    )

    assert captured["json"]["model"] == "minimax-m3"


def test_provider_contract_native_mode_uses_text_for_scalar_and_keeps_reasoning_telemetry(
    monkeypatch,
):
    settings = configured_settings()
    settings.fireworks_response_mode = "contract_native"
    settings.fireworks_reasoning_mode = "none"
    captured: dict[str, Any] = {}

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured.update({"json": json})
        return FakeResponse(
            {
                "choices": [
                    {
                        "message": {"content": "positive", "reasoning_content": "short trace"},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {},
            }
        )

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    result = FireworksProvider(settings).solve(
        Task(id="s", prompt="Return one label: positive", task_type="sentiment")
    )

    assert "response_format" not in captured["json"]
    assert captured["json"]["reasoning_effort"] == "none"
    assert result.answer == "positive"
    assert result.metadata["remote_diagnostics"]["reasoning_content_present"] is True
    assert result.metadata["remote_diagnostics"]["reasoning_content_length"] == len("short trace")


def test_direct_completion_allows_opt_in_sampling_temperature(monkeypatch):
    settings = configured_settings()
    captured: dict[str, Any] = {}

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured.update({"json": json})
        return FakeResponse({"choices": [{"message": {"content": "ok"}}], "usage": {}})

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    FireworksProvider(settings).chat_completion(
        model="first-model",
        messages=[{"role": "user", "content": "Task"}],
        max_tokens=32,
        response_format=False,
        temperature=0.7,
    )

    assert captured["json"]["temperature"] == 0.7


def test_provider_solve_uses_zero_temperature_by_default(monkeypatch):
    settings = configured_settings()
    captured: dict[str, Any] = {}

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured.update({"json": json})
        return FakeResponse({"choices": [{"message": {"content": "ok"}}], "usage": {}})

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    FireworksProvider(settings).solve(Task(id="x", prompt="Return ok", task_type="unknown"))

    assert captured["json"]["temperature"] == 0.0


def test_track1_actual_prompt_profiles_are_model_family_specific() -> None:
    task = Task(id="x", prompt="Return ok", task_type="unknown")

    minimax = build_messages(
        task,
        model="accounts/fireworks/models/minimax-m3",
        prompt_style="track1_actual",
        response_mode="plain_text",
    )
    kimi = build_messages(
        task,
        model="accounts/fireworks/models/kimi-k2p7-code",
        prompt_style="track1_actual",
        response_mode="plain_text",
    )

    assert "exactly as requested" in minimax[0]["content"]
    assert "silently verify" in kimi[0]["content"]
    assert minimax[1]["content"] == task.prompt
    assert kimi[1]["content"] == task.prompt


def test_ultimate_p0_prompt_is_minimal_and_model_independent() -> None:
    task = Task(id="x", prompt="Explain both requested parts.", task_type="factual_qa")

    minimax = build_messages(
        task,
        model="accounts/fireworks/models/minimax-m3",
        prompt_style="ultimate_p0",
        response_mode="plain_text",
    )
    kimi = build_messages(
        task,
        model="accounts/fireworks/models/kimi-k2p7-code",
        prompt_style="ultimate_p0",
        response_mode="plain_text",
    )

    assert minimax == kimi
    assert minimax == [
        {"role": "system", "content": "Solve the task exactly as requested."},
        {"role": "user", "content": task.prompt},
    ]


def test_ultimate_p0_uses_prompt_derived_safe_caps() -> None:
    settings = configured_settings()
    settings.fireworks_prompt_style = "ultimate_p0"
    provider = FireworksProvider(settings)

    assert provider.max_tokens_for(
        "sentiment", "Classify sentiment and give a one-sentence reason."
    ) == 90
    assert provider.max_tokens_for(
        "summarization", "Summarize in exactly two sentences."
    ) == 108
    assert provider.max_tokens_for(
        "code_generation", "Return Python code defining function f(x)."
    ) == 320


def test_direct_completion_rejects_invalid_sampling_temperature_without_network(monkeypatch):
    settings = configured_settings()

    def fail_post(*args: object, **kwargs: object) -> None:
        raise AssertionError("network must not be called")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fail_post)
    with pytest.raises(ValueError, match="temperature"):
        FireworksProvider(settings).chat_completion(
            model="first-model",
            messages=[{"role": "user", "content": "Task"}],
            max_tokens=32,
            temperature=2.1,
        )


def test_provider_rejects_explicit_model_outside_allowlist_without_network(monkeypatch):
    settings = configured_settings()
    settings.fireworks_model = "not-allowed"

    def fail_post(*args: object, **kwargs: object) -> None:
        raise AssertionError("network must not be called")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fail_post)
    with pytest.raises(RemoteUnavailable, match="ALLOWED_MODELS"):
        FireworksProvider(settings).solve(Task(id="m", prompt="What is 2 + 2?", task_type="math"))


@pytest.mark.parametrize("status", [429, 500, 502, 503, 504])
def test_transient_http_failures_are_retryable(monkeypatch, status):
    settings = configured_settings()
    monkeypatch.setattr(
        "tokentriage.providers.fireworks.requests.post",
        lambda *args, **kwargs: FakeResponse({}, status, {"Retry-After": "2"}),
    )
    with pytest.raises(RemoteFailure) as exc:
        FireworksProvider(settings).solve(Task(id="u", prompt="Task", task_type="unknown"))
    assert exc.value.retryable is True
    assert exc.value.retry_after_s == 2


@pytest.mark.parametrize("status", [400, 401, 403, 404, 422])
def test_permanent_http_failures_are_not_retryable(monkeypatch, status):
    settings = configured_settings()
    monkeypatch.setattr(
        "tokentriage.providers.fireworks.requests.post",
        lambda *args, **kwargs: FakeResponse({}, status),
    )
    with pytest.raises(RemoteFailure) as exc:
        FireworksProvider(settings).solve(Task(id="u", prompt="Task", task_type="unknown"))
    assert exc.value.retryable is False


def test_missing_credentials_are_visible_without_network(monkeypatch):
    settings = configured_settings()
    settings.fireworks_api_key = ""

    def fail_post(*args: object, **kwargs: object) -> None:
        raise AssertionError("network must not be called")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fail_post)
    with pytest.raises(RemoteUnavailable, match="FIREWORKS_API_KEY"):
        FireworksProvider(settings).solve(Task(id="u", prompt="Task", task_type="unknown"))
