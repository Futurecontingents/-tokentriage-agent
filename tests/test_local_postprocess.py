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


def test_postprocess_json_accepts_a_single_trailing_sentence_mark():
    assert postprocess_answer('{"answer":"ok"}.', task_type="formatting") == '{"answer": "ok"}'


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


def test_postprocess_strips_inline_continuation_marker():
    answer = postprocess_answer(
        "Cora. Task type: logic_puzzle\nTask: Who is in the middle?",
        task_type="logic_puzzle",
        validator={"type": "label_exact", "expected": "Ben"},
    )

    assert answer == "Cora."


def test_postprocess_code_output_uses_first_line():
    answer = postprocess_answer(
        "4\nThe code will print `4` because alias points to the same list.",
        task_type="code_debugging",
        validator={"type": "code_output_exact", "expected": "4"},
    )

    assert answer == "4"


def test_postprocess_regex_uses_first_line():
    answer = postprocess_answer(
        "ABC-12\nThe final answer is ABC-12.",
        task_type="unknown_mixed",
        validator={"type": "regex_match", "pattern": "^[A-Z]{3}-\\d{2}$"},
    )

    assert answer == "ABC-12"
