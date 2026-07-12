from __future__ import annotations

import json
from typing import Any

import pytest

from tokentriage.answer_contract import infer_answer_contract
from tokentriage.cache import ExactAnswerCache
from tokentriage.config import Settings
from tokentriage.features import classify_task
from tokentriage.prompts.specialists import (
    N0_SPECIALIST_PROMPT_VERSION,
    classify_specialist_category,
)
from tokentriage.providers.fireworks import FireworksProvider, build_messages
from tokentriage.router import TokenEfficientRouter
from tokentriage.schemas import CandidateAnswer, Task


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        ("Who wrote Pride and Prejudice?", "factual_qa"),
        ("Calculate 18 percent of 250.", "math"),
        (
            "Classify the sentiment as positive, negative, or neutral: Excellent service.",
            "sentiment",
        ),
        (
            "Summarize the following passage in one sentence.\nPassage: A short source.",
            "summarization",
        ),
        ("Extract all named entities.\nText: Ada Lovelace worked in London.", "ner"),
        (
            "Extract structured entities as JSON. Mina spoke in Paris on 2025-11-02.",
            "ner",
        ),
        ("Fix the bug in this code.\nCode:\ndef f():\n    return 1 / 0", "code_debug"),
        ("What is the output of this Python code: print(6 * 7)", "code_debug"),
        ("In this logic puzzle, which statement must be true?", "logic"),
        ("Ava is left of Bo and Cy is right of Bo. Who sits in the middle?", "logic"),
        ("Write a Python function that reverses a string.", "code_generation"),
    ],
)
def test_prompt_only_specialist_classifier_covers_official_categories(prompt, expected):
    task = Task(id="x", prompt=prompt, task_type="unknown")

    selection = classify_specialist_category(task)

    assert selection.category == expected
    assert selection.specialized


def test_specialist_classifier_ignores_labels_and_falls_back_on_ambiguity():
    mislabeled = Task(
        id="label",
        prompt="Transform the supplied data exactly as requested.",
        task_type="math",
    )
    multi_request = Task(
        id="ambiguous",
        prompt="Summarize this review and classify its sentiment as positive or negative.",
    )

    assert classify_specialist_category(mislabeled).category == "unknown"
    ambiguous = classify_specialist_category(multi_request)
    assert ambiguous.category == "unknown"
    assert ambiguous.reason.startswith("ambiguous:")


def test_formatting_is_a_contract_not_a_specialist_category():
    task = Task(id="json", prompt='Return only JSON matching {"value": 1}.')

    assert classify_specialist_category(task).category == "unknown"
    assert classify_task(task) == "formatting"


def test_classifier_does_not_treat_return_or_runner_as_code_or_ner():
    return_json = Task(id="return", prompt="Return a JSON object with one value.")
    runner = Task(id="runner", prompt="The runner emits a JSON object. Format it exactly.")

    assert classify_task(return_json) == "formatting"
    assert classify_task(runner) != "ner"


def test_specialist_message_is_category_native_without_generic_json_envelope():
    task = Task(id="fact", prompt="Who wrote Pride and Prejudice?", task_type="factual_qa")
    contract = infer_answer_contract(task)
    messages = build_messages(
        task,
        contract,
        enable_category_prompts=True,
        response_mode="contract_native",
    )

    assert contract.kind == "unknown"
    assert '{"answer"' not in messages[0]["content"]
    assert "Expected output: a single string." in messages[1]["content"]
    assert "only the requested entity or value" in messages[1]["content"]


def test_specialist_contract_tightening_is_disabled_with_generic_control():
    task = Task(id="fact", prompt="Who wrote Pride and Prejudice?", task_type="factual_qa")
    settings = Settings()
    router = TokenEfficientRouter(settings)

    assert router._answer_contract(task).kind == "unknown"
    settings.enable_category_prompts = True
    assert router._answer_contract(task).kind == "scalar_string"


def test_ambiguous_prompt_uses_generic_message_even_when_specialists_are_enabled():
    task = Task(
        id="ambiguous",
        prompt="Summarize this review and classify its sentiment as positive or negative.",
    )
    messages = build_messages(
        task,
        enable_category_prompts=True,
        response_mode="contract_native",
    )

    assert "only the supplied source" not in messages[1]["content"]
    assert "sentiment label" not in messages[1]["content"]


def test_constrained_summary_prompt_forbids_unsupported_comparisons():
    task = Task(
        id="summary",
        prompt="Summarize in one sentence: Alpha and Beta were evaluated.",
        task_type="summarization",
    )
    messages = build_messages(task, response_mode="contract_native")

    assert "do not add rankings, comparisons, or causal claims" in messages[1]["content"]


def test_provider_records_specialist_prompt_provenance(monkeypatch):
    settings = Settings()
    settings.allow_remote = True
    settings.fireworks_api_key = "test-key"
    settings.fireworks_base_url = "https://fireworks.test/v1"
    settings.allowed_models = ("test-model",)
    settings.enable_category_prompts = True
    settings.fireworks_response_mode = "json_object"
    captured: dict[str, Any] = {}

    class FakeResponse:
        status_code = 200
        headers: dict[str, str] = {}

        @staticmethod
        def json() -> dict[str, Any]:
            return {
                "choices": [{"message": {"content": "Jane Austen"}, "finish_reason": "stop"}],
                "usage": {"total_tokens": 12},
            }

    def fake_post(
        url: str, headers: dict[str, str], json: dict[str, Any], timeout: object
    ) -> FakeResponse:
        captured["payload"] = json
        return FakeResponse()

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    result = FireworksProvider(settings).solve(
        Task(id="fact", prompt="Who wrote Pride and Prejudice?", task_type="factual_qa")
    )

    assert "response_format" not in captured["payload"]
    assert result.metadata["specialist_category"] == "factual_qa"
    assert result.metadata["specialist_prompt_applied"] is True
    assert result.metadata["specialist_prompt_version"] == N0_SPECIALIST_PROMPT_VERSION


def test_router_writes_specialist_provenance_only_to_diagnostics(tmp_path):
    settings = Settings()
    settings.accuracy_mode = True
    settings.allow_remote = True
    settings.enable_category_prompts = True
    settings.diagnostics_path = tmp_path / "diagnostics.jsonl"

    class StubRemote:
        @staticmethod
        def solve(task: Task) -> CandidateAnswer:
            return CandidateAnswer("Jane Austen", 1.0, "remote_fireworks")

    result = TokenEfficientRouter(settings, remote_provider=StubRemote()).solve_task(
        Task(id="fact", prompt="Who wrote Pride and Prejudice?")
    )
    diagnostic = json.loads(settings.diagnostics_path.read_text(encoding="utf-8"))

    assert set(result.to_public_dict()) == {"task_id", "answer"}
    assert diagnostic["specialist_category"] == "factual_qa"
    assert diagnostic["specialist_prompt_applied"] is True
    assert diagnostic["specialist_prompt_version"] == N0_SPECIALIST_PROMPT_VERSION


def test_cache_identity_includes_model_category_and_prompt_version():
    settings = Settings()
    settings.allowed_models = ("model-a", "model-b")
    settings.fireworks_model = "model-a"
    settings.enable_category_prompts = True
    math_task = Task(id="math", prompt="Calculate 7 + 5.", task_type="math")
    fact_task = Task(id="fact", prompt="Who wrote Pride and Prejudice?", task_type="factual_qa")
    router = TokenEfficientRouter(settings)

    math_identity = router._cache_identity(infer_answer_contract(math_task), math_task)
    fact_identity = router._cache_identity(infer_answer_contract(fact_task), fact_task)
    settings.fireworks_model = "model-b"
    second_model_identity = router._cache_identity(infer_answer_contract(math_task), math_task)

    assert "model=model-a" in math_identity
    assert "specialist=math" in math_identity
    assert f"prompt_version={N0_SPECIALIST_PROMPT_VERSION}" in math_identity
    assert math_identity != fact_identity
    assert math_identity != second_model_identity
    assert ExactAnswerCache.key(math_task, math_identity) != ExactAnswerCache.key(
        Task(id="math-2", prompt="Calculate 9 + 5.", task_type="math"), math_identity
    )
