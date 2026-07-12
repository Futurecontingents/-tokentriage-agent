from __future__ import annotations

import pytest

from tokentriage.config import Settings
from tokentriage.features import classify_task
from tokentriage.providers.fireworks import FireworksProvider
from tokentriage.schemas import Task

MINIMAX = "accounts/fireworks/models/minimax-m3"
KIMI = "accounts/fireworks/models/kimi-k2p7-code"


@pytest.mark.parametrize(
    "prompt",
    [
        "Write a function reverse_text(value) that reverses a string.",
        "Implement the following method: merge(left, right).",
        "Complete the function stub def total(items): ...",
        "Generate a program that reads two integers and prints their sum.",
        "Return Python code only defining shift_values_0(items) to add two.",
        "Create a class implementing a bounded counter.",
        "Implement this sorting algorithm in Java.",
        "Write JavaScript code that removes duplicate values.",
        "Define a function parse_record(text) with the supplied signature.",
        "Fill in the missing function body for normalize(value).",
        "Write an SQL query that returns active customers.",
        "Produce a regex that matches a six-digit identifier.",
    ],
)
def test_explicit_generation_prompts_route_to_kimi(prompt: str) -> None:
    task_type = classify_task(Task("runtime-only", prompt))
    provider = _provider()

    assert task_type == "code_generation"
    assert provider.select_model_for(task_type) == KIMI


@pytest.mark.parametrize(
    "prompt",
    [
        "What does this code print? ```python\nprint(2 + 2)\n```",
        "What is the output of function f when x is 3?",
        "Find the bug in this code: ```python\ndef f(: pass\n```",
        "Why does this code fail with TypeError?",
        "Explain this code in one sentence.",
        "What is the time complexity of binary search?",
        "Which line causes the exception in this traceback?",
        "Return the numeric result of 17 + 8.",
        'Extract the JSON object from: {"value": 3}.',
        "If A is before B and B is before C, who is first?",
        "Calculate 15 percent of 240.",
        "Extract every named entity and label each.",
        "Summarize this passage in exactly two sentences.",
        "Who developed the Python language?",
        "Classify the sentiment as positive, negative, or neutral.",
        "Pseudocode says x <- x + 1. What value follows from x=2?",
    ],
)
def test_non_generation_prompts_do_not_route_as_code_generation(prompt: str) -> None:
    assert classify_task(Task("runtime-only", prompt)) != "code_generation"


def test_label_blind_runtime_fixture_routes_only_logic_and_code_to_kimi() -> None:
    prompts = {
        "logic-1": "Exactly one candidate is selected. Bea and Cal are not. Who is selected?",
        "logic-2": "Which statement must be true in this logic puzzle?",
        "debug-1": "Find the bug in this code: ```python\ndef f(: pass\n```",
        "debug-2": "What does this Python code print? ```python\nprint(4)\n```",
        "generation-1": "Write a Python function square(x).",
        "generation-2": "Implement the method merge(left, right).",
        "generation-3": "Return Python code only defining shift_values(items).",
        "factual-1": "Who wrote Pride and Prejudice?",
        "factual-2": "Compare HTTP and HTTPS.",
        "summary-1": "Summarize this passage in two sentences.",
        "summary-2": "Give a short summary of the supplied report.",
        "ner-1": "Extract all named entities and label each.",
        "ner-2": "Identify every PERSON and LOCATION in the source.",
        "math-1": "Calculate 7 * 6.",
        "math-2": "How many remain after reducing 100 by 20 percent?",
    }
    provider = _provider()

    for task_id, prompt in prompts.items():
        task_type = classify_task(Task(task_id, prompt))
        selected = provider.select_model_for(task_type)
        expected = KIMI if task_id.startswith(("logic", "debug", "generation")) else MINIMAX
        assert selected == expected, (task_id, task_type, selected)


def _provider() -> FireworksProvider:
    settings = Settings()
    settings.allowed_models = (MINIMAX, KIMI)
    settings.fireworks_model = ""
    settings.fireworks_api_key = "test-key"
    settings.fireworks_base_url = "https://example.invalid/v1"
    settings.model_registry_path = None
    return FireworksProvider(settings)
