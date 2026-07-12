from __future__ import annotations

from pathlib import Path

import pytest

from tokentriage.answer_contract import AnswerContract, infer_answer_contract
from tokentriage.features import classify_task, normalize_type
from tokentriage.response_parser import parse_response
from tokentriage.schemas import Task
from tokentriage.validators import validate_answer


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("arithmetic", "math"),
        ("code_debugging", "code_debug"),
        ("formatting_json", "formatting"),
        ("logic_puzzle", "logic"),
        ("logic_puzzles", "logic"),
        ("structured_ner", "ner"),
        ("summarization_constraints", "summarization"),
        ("unknown_mixed", "unknown"),
        ("mixed", "unknown"),
        ("multi_step_word_problems", "math"),
    ],
)
def test_known_category_aliases_are_canonical(raw, expected):
    assert normalize_type(raw) == expected


def test_explicit_answer_contract_beats_prompt_inference():
    task = Task(id="x", prompt="Return a JSON object", raw={"answer_type": "list_of_strings"})
    assert infer_answer_contract(task).kind == "list_of_strings"


def test_return_this_json_object_infers_object_contract():
    task = Task(id="json", prompt='Return this JSON object as valid JSON: {"answer": 42}')

    assert infer_answer_contract(task).kind == "json_object"


def test_prompt_only_classifier_does_not_treat_return_json_as_code():
    task = Task(
        id="format",
        prompt="Return JSON with keys ticket and owner. Return JSON only.",
        task_type="unknown",
    )

    assert classify_task(task) == "formatting"


def test_prompt_only_classifier_does_not_find_ner_inside_runner():
    task = Task(
        id="summary",
        prompt="Summarize the benchmark runner in 8 words or fewer.",
        task_type="unknown",
    )

    assert classify_task(task) == "summarization"


def test_prompt_only_classifier_identifies_ner_schema_request():
    task = Task(
        id="ner",
        prompt="Extract people, organizations, dates, and locations into JSON.",
        task_type="unknown",
    )

    assert classify_task(task) == "ner"


def test_json_with_keys_infers_object_contract():
    task = Task(id="json", prompt="Return JSON with keys ticket and owner. Return JSON only.")

    assert infer_answer_contract(task).kind == "json_object"


def test_conservative_parser_only_unwraps_exact_envelope():
    assert parse_response('{"answer":["b", "a"]}').answer == ["b", "a"]
    assert parse_response('```json\n["b", "a"]\n```').answer == ["b", "a"]
    arbitrary = parse_response('{"answer":"x", "other": true}')
    assert arbitrary.answer == {"answer": "x", "other": True}
    assert parse_response('prefix {"answer": 4} suffix').parse_method == "trimmed_text"


def test_validator_preserves_contract_specific_types_and_list_order():
    numeric = validate_answer(Task("n", "", raw={}), 4, AnswerContract("numeric", 1, "test"))
    string = validate_answer(Task("s", "", raw={}), "4", AnswerContract("scalar_string", 1, "test"))
    ordered = validate_answer(Task("l", "", raw={}), ["b", "a"], AnswerContract("list_of_strings", 1, "test"))
    assert numeric.is_valid and string.is_valid and ordered.is_valid
    assert ordered.reasons == ["ordered_list_preserved"]


def test_root_weights_ignore_rule_does_not_hide_python_package():
    assert "/models/" in Path(".gitignore").read_text(encoding="utf-8")
    from tokentriage.models import LocalLLMSolver

    assert LocalLLMSolver.__name__ == "LocalLLMSolver"
