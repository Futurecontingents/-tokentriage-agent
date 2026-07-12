from __future__ import annotations

from typing import Any

from tokentriage.config import Settings
from tokentriage.gemma_judge import ModelJudge, parse_model_judge_decision
from tokentriage.schemas import CandidateAnswer, Task


class FakeModelProvider:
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
    ) -> tuple[str, dict[str, int], dict[str, object]]:
        self.calls.append({"model": model, "messages": messages, "max_tokens": max_tokens})
        return self.content, {"total_tokens": 7}, {}

    @staticmethod
    def select_model_for(task_type: str) -> str:
        assert task_type == "unknown"
        return "runtime/models/quality-strong"


def configured_settings() -> Settings:
    settings = Settings()
    settings.allow_remote = True
    settings.fireworks_api_key = "test-key"
    settings.fireworks_base_url = "https://fireworks.test/v1"
    settings.allowed_models = (
        "runtime/models/quality-strong",
        "runtime/models/future-general",
    )
    return settings


def test_model_judge_uses_runtime_capability_selection():
    settings = configured_settings()
    provider = FakeModelProvider()
    judge = ModelJudge(settings, provider=provider)  # type: ignore[arg-type]

    decision = judge.verify(
        Task(id="t", prompt="Question?", task_type="factual_qa"),
        CandidateAnswer(answer="ok", confidence=0.5, source="local_gguf"),
    )

    assert decision is not None
    assert decision.decision == "accept"
    assert provider.calls[0]["model"] == "runtime/models/quality-strong"
    assert provider.calls[0]["max_tokens"] == 64


def test_model_judge_does_not_require_a_specific_family():
    settings = configured_settings()
    provider = FakeModelProvider()

    assert ModelJudge(settings, provider=provider).available_model() == (  # type: ignore[arg-type]
        "runtime/models/quality-strong"
    )


def test_model_judge_malformed_json_falls_back_to_escalate():
    decision = parse_model_judge_decision("not json", "verify")

    assert decision.decision == "escalate"
    assert decision.confidence == 0.0
    assert decision.reason == "model_judge_malformed_json"


def test_model_judge_arbitrate_uses_96_tokens():
    settings = configured_settings()
    provider = FakeModelProvider(
        '{"decision":"accept","answer":"B","chosen_index":1,"confidence":0.8,"reason":"best"}'
    )
    judge = ModelJudge(settings, provider=provider)  # type: ignore[arg-type]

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
