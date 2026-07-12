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
    settings.allowed_models = (
        "runtime/models/general-large",
        "runtime/models/reasoning-pro",
    )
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


def test_provider_uses_capability_selected_runtime_model_and_preserves_json_type(monkeypatch):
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
    assert result.metadata["model"] == "runtime/models/reasoning-pro"
    assert captured["json"]["model"] == "runtime/models/reasoning-pro"
    assert captured["json"]["response_format"] == {"type": "json_object"}
    assert captured["timeout"] == (
        settings.remote_connect_timeout_s,
        settings.remote_read_timeout_s,
    )
    assert result.metadata["remote_diagnostics"]["finish_reason"] == "stop"
    assert result.metadata["remote_diagnostics"]["raw_content_length"] == len('{"answer": 4}')
    assert "FIREWORKS_API_KEY" not in str(result.metadata)


def test_a2_uses_runtime_parser_role_and_renders_direct_json_without_empty_output(monkeypatch):
    settings = configured_settings()
    settings.allowed_models = (
        "runtime/models/minimax-large",
        "runtime/models/kimi-reasoning-pro",
    )
    captured: dict[str, Any] = {}

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured.update({"json": json})
        return FakeResponse(
            {
                "choices": [
                    {"message": {"content": '{"name":"Ada","count":2}'}, "finish_reason": "stop"}
                ],
                "usage": {"prompt_tokens": 20, "completion_tokens": 9, "total_tokens": 29},
            }
        )

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    result = FireworksProvider(settings).solve_a2(Task("structured", "Return a JSON object."))

    assert captured["json"]["model"] == "runtime/models/kimi-reasoning-pro"
    assert captured["json"]["response_format"] == {"type": "json_object"}
    assert captured["json"]["reasoning_effort"] == "none"
    assert result.answer == '{"name":"Ada","count":2}'
    assert result.metadata["a2_render_mode"] == "direct_json_object"
    assert result.metadata["usage"]["total_tokens"] == 29


def test_a2_retry_exclusion_selects_next_runtime_parser_model(monkeypatch):
    settings = configured_settings()
    settings.allowed_models = (
        "runtime/models/minimax-large",
        "runtime/models/kimi-reasoning-pro",
    )
    captured: dict[str, Any] = {}

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured.update({"json": json})
        return FakeResponse({"choices": [{"message": {"content": '{"final_answer":"ok"}'}}]})

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    task = Task(
        "retry",
        "Return ok.",
        metadata={"_a2_exclude_models": ("runtime/models/kimi-reasoning-pro",)},
    )

    FireworksProvider(settings).solve_a2(task)

    assert captured["json"]["model"] == "runtime/models/minimax-large"


def test_provider_sends_exact_runtime_authorized_id_without_rewriting(monkeypatch):
    settings = configured_settings()
    settings.allowed_models = ("organizer-short-id",)
    captured: dict[str, Any] = {}

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured.update({"json": json})
        return FakeResponse({"choices": [{"message": {"content": "ok"}}], "usage": {}})

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    FireworksProvider(settings).solve(Task(id="x", prompt="Return ok", task_type="unknown"))

    assert captured["json"]["model"] == "organizer-short-id"


def test_direct_completion_preserves_exact_runtime_id(monkeypatch):
    settings = configured_settings()
    settings.allowed_models = ("organizer-short-id",)
    captured: dict[str, Any] = {}

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured.update({"json": json})
        return FakeResponse({"choices": [{"message": {"content": "ok"}}], "usage": {}})

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    FireworksProvider(settings).chat_completion(
        model="organizer-short-id",
        messages=[{"role": "user", "content": "Return ok"}],
        max_tokens=16,
        response_format=False,
    )

    assert captured["json"]["model"] == "organizer-short-id"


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
        model="runtime/models/general-large",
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


def test_track1_actual_prompt_is_model_independent() -> None:
    task = Task(id="x", prompt="Return ok", task_type="unknown")

    general = build_messages(
        task,
        model="runtime/models/general-large",
        prompt_style="track1_actual",
        response_mode="plain_text",
    )
    code = build_messages(
        task,
        model="runtime/models/future-code-pro",
        prompt_style="track1_actual",
        response_mode="plain_text",
    )

    assert general == code
    assert "silently verify" in general[0]["content"]
    assert general[1]["content"] == task.prompt


def test_ultimate_p0_prompt_is_minimal_and_model_independent() -> None:
    task = Task(id="x", prompt="Explain both requested parts.", task_type="factual_qa")

    general = build_messages(
        task,
        model="runtime/models/general-large",
        prompt_style="ultimate_p0",
        response_mode="plain_text",
    )
    code = build_messages(
        task,
        model="runtime/models/future-code-pro",
        prompt_style="ultimate_p0",
        response_mode="plain_text",
    )

    assert general == code
    assert general == [
        {"role": "system", "content": "Solve the task exactly as requested."},
        {"role": "user", "content": task.prompt},
    ]


def test_direct_completion_rejects_invalid_sampling_temperature_without_network(monkeypatch):
    settings = configured_settings()

    def fail_post(*args: object, **kwargs: object) -> None:
        raise AssertionError("network must not be called")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fail_post)
    with pytest.raises(ValueError, match="temperature"):
        FireworksProvider(settings).chat_completion(
            model="runtime/models/general-large",
            messages=[{"role": "user", "content": "Task"}],
            max_tokens=32,
            temperature=2.1,
        )


def test_provider_rejects_explicit_model_outside_allowlist_without_network(monkeypatch):
    settings = configured_settings()

    def fail_post(*args: object, **kwargs: object) -> None:
        raise AssertionError("network must not be called")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fail_post)
    with pytest.raises(RemoteUnavailable, match="ALLOWED_MODELS"):
        FireworksProvider(settings).select_model_for("math", override="not-allowed")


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


def test_empty_runtime_allowlist_is_visible_without_network(monkeypatch):
    settings = configured_settings()
    settings.allowed_models = ()

    def fail_post(*args: object, **kwargs: object) -> None:
        raise AssertionError("network must not be called")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fail_post)
    with pytest.raises(RemoteUnavailable, match="ALLOWED_MODELS"):
        FireworksProvider(settings).solve(Task(id="u", prompt="Task", task_type="unknown"))
