from __future__ import annotations

from pathlib import Path

import pytest

from tokentriage.answer_contract import AnswerContract, infer_answer_contract
from tokentriage.features import normalize_type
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


def test_python_print_question_infers_scalar_output_not_source_code():
    task = Task(
        id="code-output",
        prompt="What does this Python code print?\n```python\nprint(2 + 2)\n```",
        task_type="code_debug",
    )

    assert infer_answer_contract(task).kind == "scalar_string"


def test_explicit_json_field_request_infers_object_contract():
    task = Task("json", "Return JSON with keys record.id and record.score. id=x, score=1.")

    assert infer_answer_contract(task).kind == "json_object"


def test_structured_ner_json_under_prompt_infers_object_contract():
    task = Task(
        "ner-json",
        (
            "Extract entities into JSON under entities.people, entities.organizations, "
            "entities.locations, and entities.dates. Return JSON only."
        ),
        task_type="ner",
    )

    assert infer_answer_contract(task).kind == "json_object"


def test_summary_contract_infers_explicit_required_phrase():
    task = Task(
        "summary-required",
        "Summarize in 10 words or fewer and include stop sequence: Source text.",
        task_type="summarization",
    )

    assert infer_answer_contract(task).required_words == ("stop sequence",)


@pytest.mark.parametrize(
    ("prompt", "kind"),
    [
        ("Return only integer 7.", "numeric"),
        ("Return only 3.50 as a number.", "numeric"),
        ("Return only 1e-6.", "numeric"),
        ("Return exactly true.", "boolean"),
    ],
)
def test_explicit_scalar_literal_directives_infer_known_contract(prompt, kind):
    assert infer_answer_contract(Task("literal", prompt)).kind == kind


def test_conservative_parser_only_unwraps_exact_envelope():
    assert parse_response('{"answer":["b", "a"]}').answer == ["b", "a"]
    assert parse_response('```json\n["b", "a"]\n```').answer == ["b", "a"]
    arbitrary = parse_response('{"answer":"x", "other": true}')
    assert arbitrary.answer == {"answer": "x", "other": True}
    assert parse_response('prefix {"answer": 4} suffix').parse_method == "trimmed_text"


def test_validator_preserves_contract_specific_types_and_list_order():
    numeric = validate_answer(Task("n", "", raw={}), 4, AnswerContract("numeric", 1, "test"))
    string = validate_answer(Task("s", "", raw={}), "4", AnswerContract("scalar_string", 1, "test"))
    ordered = validate_answer(
        Task("l", "", raw={}), ["b", "a"], AnswerContract("list_of_strings", 1, "test")
    )
    assert numeric.is_valid and string.is_valid and ordered.is_valid
    assert ordered.reasons == ["ordered_list_preserved"]


def test_root_weights_ignore_rule_does_not_hide_python_package():
    assert "/models/" in Path(".gitignore").read_text(encoding="utf-8")
    from tokentriage.models import LocalLLMSolver

    assert LocalLLMSolver.__name__ == "LocalLLMSolver"
