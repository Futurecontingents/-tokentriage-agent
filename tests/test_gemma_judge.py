from __future__ import annotations

from typing import Any

import pytest

from tokentriage.config import Settings
from tokentriage.gemma_judge import GemmaJudge, parse_gemma_decision
from tokentriage.providers.fireworks import RemoteUnavailable
from tokentriage.schemas import CandidateAnswer, Task


class FakeGemmaProvider:
    def __init__(
        self, content: str = '{"decision":"accept","answer":"ok","confidence":0.9,"reason":"valid"}'
    ) -> None:
        self.content = content
        self.calls: list[dict[str, Any]] = []

    def chat_completion(
        self,
        model: str,
        messages: list[dict[str, str]],
        max_tokens: int,
        response_format: bool = True,
    ) -> tuple[str, dict[str, int]]:
        self.calls.append({"model": model, "messages": messages, "max_tokens": max_tokens})
        return self.content, {"total_tokens": 7}


def configured_settings() -> Settings:
    settings = Settings()
    settings.allow_remote = True
    settings.fireworks_api_key = "test-key"
    settings.fireworks_base_url = "https://fireworks.test/v1"
    settings.allowed_models = (
        "accounts/fireworks/models/kimi-k2p6",
        "accounts/fireworks/models/gemma-3-27b",
    )
    settings.fireworks_model = ""
    return settings


def test_gemma_judge_selects_only_gemma_from_allowed_models():
    settings = configured_settings()
    provider = FakeGemmaProvider()
    judge = GemmaJudge(settings, provider=provider)  # type: ignore[arg-type]

    decision = judge.verify(
        Task(id="t", prompt="Question?", task_type="factual_qa"),
        CandidateAnswer(answer="ok", confidence=0.5, source="local_gguf"),
    )

    assert decision is not None
    assert decision.decision == "accept"
    assert provider.calls[0]["model"] == "accounts/fireworks/models/gemma-3-27b"
    assert provider.calls[0]["max_tokens"] == 64


def test_gemma_judge_unavailable_without_gemma_model():
    settings = configured_settings()
    settings.allowed_models = ("accounts/fireworks/models/kimi-k2p6",)

    with pytest.raises(RemoteUnavailable):
        GemmaJudge(settings, provider=FakeGemmaProvider()).available_model()  # type: ignore[arg-type]


def test_gemma_judge_malformed_json_falls_back_to_escalate():
    decision = parse_gemma_decision("not json", "verify")

    assert decision.decision == "escalate"
    assert decision.confidence == 0.0
    assert decision.reason == "gemma_malformed_json"


def test_gemma_judge_arbitrate_uses_96_tokens():
    settings = configured_settings()
    provider = FakeGemmaProvider(
        '{"decision":"accept","answer":"B","chosen_index":1,"confidence":0.8,"reason":"best"}'
    )
    judge = GemmaJudge(settings, provider=provider)  # type: ignore[arg-type]

    decision = judge.arbitrate(
        Task(id="t", prompt="Pick one", task_type="logic"),
        [
            CandidateAnswer(answer="A", confidence=0.4, source="local_1"),
            CandidateAnswer(answer="B", confidence=0.5, source="local_2"),
        ],
    )

    assert decision is not None
    assert decision.chosen_index == 1
    assert provider.calls[0]["max_tokens"] == 96
