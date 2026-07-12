from __future__ import annotations

import json
from pathlib import Path

from tokentriage.benchmark_validators import validate_answer


def test_numeric_validators_accept_varied_phrasings():
    exact = validate_answer(
        "The answer is 1,024 items.", {"type": "numeric_exact", "expected": 1024}
    )
    tolerant = validate_answer(
        "about 3.141", {"type": "numeric_tolerance", "expected": 3.14, "tolerance": 0.01}
    )

    assert exact.passed
    assert tolerant.passed


def test_json_contains_nested_and_list_values():
    answer = {"user": {"name": "Mina"}, "items": ["alpha", "beta"]}

    result = validate_answer(
        answer, {"type": "json_contains", "required": {"user.name": "Mina", "items": "beta"}}
    )

    assert result.passed


def test_json_contains_accepts_literal_or_nested_dotted_keys():
    validator = {
        "type": "json_contains",
        "required": {"record.id": "R-22", "record.score": 97},
    }

    literal = validate_answer({"record.id": "R-22", "record.score": 97}, validator)
    nested = validate_answer({"record": {"id": "R-22", "score": 97}}, validator)

    assert literal.passed
    assert nested.passed


def test_summary_constraints_accept_multiple_phrasings():
    result = validate_answer(
        "The router escalates uncertain tasks.",
        {
            "type": "summary_constraints",
            "max_words": 8,
            "max_sentences": 1,
            "must_include_any": ["router", "judge"],
            "must_not_include": ["unrelated"],
        },
    )

    assert result.passed


def test_python_function_tests_safe_case_and_unsafe_blocked():
    safe = validate_answer(
        "def square(x):\n    return x * x",
        {
            "type": "python_function_tests",
            "function_name": "square",
            "tests": [{"args": [5], "expected": 25}],
        },
    )
    unsafe = validate_answer(
        "def square(x):\n    return open('/tmp/nope').read()",
        {
            "type": "python_function_tests",
            "function_name": "square",
            "tests": [{"args": [5], "expected": 25}],
        },
    )

    assert safe.passed
    assert not unsafe.passed
    assert any("blocked" in reason for reason in unsafe.reasons)


def test_any_of_validator_accepts_first_passing_nested_validator():
    result = validate_answer(
        "H2O",
        {
            "type": "any_of",
            "validators": [
                {"type": "exact_string_normalized", "expected": "water"},
                {"type": "exact_string_normalized", "expected": "H2O"},
            ],
        },
    )

    assert result.passed


def test_local_model_benchmark_dataset_has_required_size_and_validators():
    payload = json.loads(
        Path("benchmarks/local_model_benchmark_tasks.json").read_text(encoding="utf-8")
    )
    validator_types = {item["validator"]["type"] for item in payload}

    assert len(payload) >= 120
    assert all({"task_id", "category", "prompt", "validator"} <= set(item) for item in payload)
    assert {
        "exact_string_normalized",
        "numeric_exact",
        "numeric_tolerance",
        "label_exact",
        "json_contains",
        "summary_constraints",
        "python_function_tests",
        "code_output_exact",
        "regex_match",
        "any_of",
    } <= validator_types
