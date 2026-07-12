from __future__ import annotations

import pytest

from tokentriage.features import classify_task
from tokentriage.local_solvers.code_solver import try_code
from tokentriage.local_solvers.factual_solver import try_factual
from tokentriage.local_solvers.formatting import try_formatting
from tokentriage.local_solvers.logic_solver import try_logic
from tokentriage.local_solvers.math_solver import extract_expression, try_math
from tokentriage.local_solvers.ner_solver import try_ner
from tokentriage.local_solvers.sentiment_solver import try_sentiment
from tokentriage.local_solvers.summarizer import try_summarize
from tokentriage.schemas import Task


def test_math_expression_extraction():
    assert extract_expression("What is 12 + 30 / 3?") == "12 + 30 / 3"


def test_math_solver():
    answer = try_math(Task(id="m", prompt="What is 12 + 30 / 3?", task_type="math"))
    assert answer is not None
    assert answer.answer == "22"


def test_math_solver_handles_percentages_and_units():
    percent = try_math(Task(id="p", prompt="What is 15% of 200?", task_type="math"))
    unit = try_math(Task(id="u", prompt="Calculate 4 km + 3 km.", task_type="math"))

    assert percent is not None
    assert percent.answer == "30"
    assert unit is not None
    assert unit.answer == "7 km"


def test_math_solver_handles_simple_word_problem():
    answer = try_math(Task(id="w", prompt="Mia has 7 apples and buys 5 more.", task_type="math"))

    assert answer is not None
    assert answer.answer == "12 apples"


def test_math_solver_declines_relative_percent_word_problem():
    answer = try_math(
        Task(
            id="w2",
            prompt="A store has 240 items. It sells 15% on Monday and 60 more on Tuesday. How many items remain?",
            task_type="math",
        )
    )

    assert answer is None


def test_classifier_recognizes_multi_relation_dependency_ordering():
    task = Task(
        id="logic-order",
        prompt=(
            "Build happens after Test. Deploy happens after Build. "
            "Which stage happens second? Return one word only."
        ),
    )

    assert classify_task(task) == "logic"


def test_sentiment_solver_positive():
    answer = try_sentiment(
        Task(
            id="s", prompt="Classify sentiment: I love this excellent model.", task_type="sentiment"
        )
    )
    assert answer is not None
    assert answer.answer == "positive"


def test_sentiment_solver_handles_negation_and_neutral():
    negative = try_sentiment(
        Task(id="n", prompt="Classify sentiment: This is not good.", task_type="sentiment")
    )
    neutral = try_sentiment(
        Task(
            id="z",
            prompt="Classify sentiment: The update is okay and average.",
            task_type="sentiment",
        )
    )

    assert negative is not None
    assert negative.answer == "negative"
    assert neutral is not None
    assert neutral.answer == "neutral"


def test_formatting_solver_handles_case_list_and_json_field():
    lower = try_formatting(
        Task(id="lower", prompt="Convert to lowercase: Mixed CASE Text", task_type="formatting")
    )
    items = try_formatting(
        Task(id="items", prompt="Extract comma-separated items: red, blue", task_type="formatting")
    )
    field = try_formatting(
        Task(
            id="field",
            prompt='Extract field name from JSON: {"name": "Ada", "role": "analyst"}',
            task_type="formatting",
        )
    )

    assert lower is not None
    assert lower.answer == "mixed case text"
    assert items is not None
    assert items.answer == ["red", "blue"]
    assert field is not None
    assert field.answer == "Ada"


def test_ner_solver_extracts_structured_entities():
    answer = try_ner(
        Task(
            id="e",
            prompt="Extract named entities: Ada Lovelace emailed ana@example.com on June 4, 2026.",
            task_type="ner",
        )
    )

    assert answer is not None
    assert "Ada Lovelace" in answer.answer
    assert "ana@example.com" in answer.answer
    assert "June 4, 2026" in answer.answer


def test_summarizer_uses_one_sentence_or_key_sentence():
    one = try_summarize(
        Task(
            id="sum1",
            prompt="Summarize in one sentence: The router checks local solvers first. Remote is a fallback.",
            task_type="summarization",
        )
    )
    key = try_summarize(
        Task(
            id="sum2",
            prompt="Summarize the key point: Logs help review. Therefore failures should be grouped by type.",
            task_type="summarization",
        )
    )

    assert one is not None
    assert one.answer == "The router checks local solvers first."
    assert key is not None
    assert key.answer == "Therefore failures should be grouped by type."


def test_code_solver_detects_syntax_and_simple_output():
    syntax = try_code(
        Task(id="c1", prompt="Debug Python: if x > 3\n print(x)", task_type="code_debug")
    )
    output = try_code(
        Task(
            id="c2",
            prompt="What is the output of this Python code: print(2 + 3 * 4)",
            task_type="code_debug",
        )
    )

    assert syntax is not None
    assert syntax.answer == "SyntaxError: missing colon"
    assert output is not None
    assert output.answer == "14"


def test_code_solver_generates_simple_python_function():
    answer = try_code(
        Task(
            id="cg",
            prompt="Write a Python function square(x) that returns x squared.",
            task_type="code_generation",
        )
    )

    assert answer is not None
    assert answer.answer == "def square(x):\n    return x * x"


def test_factual_solver_uses_known_facts_and_explicit_prompt_answers():
    fact = try_factual(
        Task(id="f1", prompt="What is the capital of France?", task_type="factual_qa")
    )
    explicit = try_factual(
        Task(id="f2", prompt="The answer is Nimbus. What is the codename?", task_type="factual_qa")
    )

    assert fact is not None
    assert fact.answer == "Paris"
    assert explicit is not None
    assert explicit.answer == "Nimbus"


def test_logic_solver_handles_simple_patterns():
    answer = try_logic(
        Task(
            id="l",
            prompt="Logic: All cats are mammals. All mammals are animals. Are all cats animals?",
            task_type="logic",
        )
    )

    assert answer is not None
    assert answer.answer == "yes"


def test_classifier_detects_math():
    task = Task(id="x", prompt="Calculate 7 * 6", task_type="unknown")
    assert classify_task(task) == "math"


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        (
            "What does this Python code print?\n```python\nvalues=[1,2]\nprint(sum(values))\n```",
            "code_debug",
        ),
        (
            "A warehouse has 240 boxes. It ships 15% and then 60 more. How many boxes remain?",
            "math",
        ),
        (
            "An association has 84 members. Three sevenths pay first, then 18 more pay. "
            "How many members have paid?",
            "math",
        ),
        (
            "Dana sits immediately right of Eli, Fran sits left of Dana, and Eli is not at "
            "an end. Who is far left?",
            "logic",
        ),
        ("Who wrote the novel published in 1984?", "factual_qa"),
    ],
)
def test_label_blind_hidden_style_classification(prompt: str, expected: str) -> None:
    assert classify_task(Task(id="blind", prompt=prompt)) == expected
