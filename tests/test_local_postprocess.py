from __future__ import annotations

from tokentriage.local_postprocess import postprocess_answer


def test_postprocess_numeric_extracts_first_number():
    assert postprocess_answer("The final answer is 42.", task_type="math") == "42"


def test_postprocess_json_returns_compact_sorted_json():
    answer = postprocess_answer(
        "Here is the object:\n```json\n{\"b\": 2, \"a\": 1}\n```",
        task_type="formatting_json",
        validator={"type": "json_contains", "required": {"a": 1}},
    )

    assert answer == '{"a": 1, "b": 2}'


def test_postprocess_code_returns_code_block_without_commentary():
    answer = postprocess_answer(
        "Here is the code:\n```python\n# ignore this\n\ndef add(a, b):\n    return a + b\n```",
        task_type="code_generation",
        validator={"type": "python_function_tests"},
    )

    assert answer.startswith("def add")
    assert "Here is the code" not in answer


def test_postprocess_label_prefers_expected_label():
    answer = postprocess_answer(
        "The sentiment is positive.",
        task_type="sentiment",
        validator={"type": "label_exact", "expected": "positive", "aliases": ["pos"]},
    )

    assert answer == "positive"
