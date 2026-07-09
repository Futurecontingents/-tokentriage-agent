from __future__ import annotations

from typing import Any

import pytest

from tokentriage.config import Settings
from tokentriage.providers.fireworks import FireworksProvider, RemoteUnavailable
from tokentriage.schemas import Task


class FakeResponse:
    def __init__(self, payload: dict[str, Any]) -> None:
        self.payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, Any]:
        return self.payload


def configured_settings() -> Settings:
    settings = Settings()
    settings.allow_remote = True
    settings.fireworks_api_key = "test-key"
    settings.fireworks_base_url = "https://fireworks.test/v1"
    settings.fireworks_model = ""
    settings.allowed_models = ("first-model", "second-model")
    return settings


def test_fireworks_provider_uses_first_allowed_model_and_answer_only(monkeypatch):
    settings = configured_settings()
    captured: dict[str, Any] = {}

    def fake_post(url: str, headers: dict[str, str], json: dict[str, Any], timeout: int) -> FakeResponse:
        captured["url"] = url
        captured["headers"] = headers
        captured["json"] = json
        captured["timeout"] = timeout
        return FakeResponse(
            {
                "choices": [{"message": {"content": "{\"answer\": \"Jane Austen\"}"}}],
                "usage": {"total_tokens": 9},
            }
        )

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)

    result = FireworksProvider(settings, timeout_seconds=7).solve(
        Task(id="qa", prompt="Who wrote Pride and Prejudice?", task_type="factual_qa")
    )

    assert result.answer == "Jane Austen"
    assert result.metadata["model"] == "first-model"
    assert result.metadata["usage"] == {"total_tokens": 9}
    assert captured["url"] == "https://fireworks.test/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer test-key"
    assert captured["json"]["model"] == "first-model"
    assert captured["json"]["temperature"] == 0
    assert captured["json"]["max_tokens"] == 256
    assert captured["json"]["response_format"] == {"type": "json_object"}
    assert "Answer directly" in captured["json"]["messages"][1]["content"]


def test_fireworks_provider_explicit_model_overrides_when_allowed(monkeypatch):
    settings = configured_settings()
    settings.fireworks_model = "second-model"
    captured: dict[str, Any] = {}

    def fake_post(url: str, headers: dict[str, str], json: dict[str, Any], timeout: int) -> FakeResponse:
        captured["json"] = json
        return FakeResponse({"choices": [{"message": {"content": "{\"answer\": 4}"}}]})

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)

    result = FireworksProvider(settings).solve(Task(id="m", prompt="What is 2+2?", task_type="math"))

    assert result.answer == 4
    assert captured["json"]["model"] == "second-model"
    assert captured["json"]["max_tokens"] == 64
    assert "final value" in captured["json"]["messages"][1]["content"]


def test_fireworks_provider_rejects_explicit_model_not_in_allowed_models(monkeypatch):
    settings = configured_settings()
    settings.fireworks_model = "not-allowed-model"

    def fail_post(*args: object, **kwargs: object) -> None:
        raise AssertionError("network should not be called when model is not allowed")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fail_post)

    with pytest.raises(RemoteUnavailable, match="ALLOWED_MODELS"):
        FireworksProvider(settings).solve(Task(id="m", prompt="What is 2+2?", task_type="math"))


def test_fireworks_provider_prefers_task_appropriate_allowed_model(monkeypatch):
    settings = configured_settings()
    settings.allowed_models = (
        "accounts/fireworks/models/tiny-chat",
        "accounts/fireworks/models/gemma-3",
        "accounts/fireworks/models/kimi-k2p6",
    )
    captured_models: list[str] = []

    def fake_post(url: str, headers: dict[str, str], json: dict[str, Any], timeout: int) -> FakeResponse:
        captured_models.append(json["model"])
        return FakeResponse({"choices": [{"message": {"content": "{\"answer\": \"ok\"}"}}]})

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)

    provider = FireworksProvider(settings)
    provider.solve(Task(id="m", prompt="What is 8 * 7?", task_type="math"))
    provider.solve(Task(id="q", prompt="Who wrote Emma?", task_type="factual_qa"))

    assert captured_models == [
        "accounts/fireworks/models/kimi-k2p6",
        "accounts/fireworks/models/gemma-3",
    ]


def test_fireworks_provider_missing_api_key_raises_controlled_error_without_network(monkeypatch):
    settings = configured_settings()
    settings.fireworks_api_key = ""

    def fail_post(*args: object, **kwargs: object) -> None:
        raise AssertionError("network should not be called when provider config is missing")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fail_post)

    with pytest.raises(RemoteUnavailable, match="FIREWORKS_API_KEY"):
        FireworksProvider(settings).solve(Task(id="qa", prompt="Question?", task_type="factual_qa"))


def test_fireworks_provider_missing_base_url_and_model_are_controlled(monkeypatch):
    settings = configured_settings()
    settings.fireworks_base_url = ""
    settings.fireworks_model = ""
    settings.allowed_models = ()

    def fail_post(*args: object, **kwargs: object) -> None:
        raise AssertionError("network should not be called when provider config is missing")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fail_post)

    with pytest.raises(RemoteUnavailable) as exc:
        FireworksProvider(settings).solve(Task(id="qa", prompt="Question?", task_type="factual_qa"))

    message = str(exc.value)
    assert "FIREWORKS_BASE_URL" in message
    assert "ALLOWED_MODELS or FIREWORKS_MODEL" in message
