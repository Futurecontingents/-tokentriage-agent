from __future__ import annotations

import ast
import re
from typing import Any

from tokentriage.answer_contract import AnswerContract
from tokentriage.schemas import Task, VerificationResult


def validate_answer(task: Task, answer: Any, contract: AnswerContract) -> VerificationResult:
    if answer is None or (isinstance(answer, str) and not answer.strip()):
        return VerificationResult(0.0, False, ["empty_answer"])
    kind = contract.kind
    if kind == "unknown":
        return VerificationResult(0.6, True, ["nonempty_unknown_contract"])
    if kind == "numeric":
        return _numeric(answer)
    if kind == "boolean":
        return _boolean(answer)
    if kind == "enum":
        return _enum(answer, contract)
    if kind in {"ordered_list", "list_of_strings", "json_array"}:
        return _list(answer, strings_only=kind == "list_of_strings")
    if kind == "json_object":
        return _object(answer)
    if kind == "code":
        return _code(answer)
    if kind == "constrained_prose":
        return _prose(answer, contract)
    if kind == "scalar_string":
        return VerificationResult(
            1.0 if isinstance(answer, str) else 0.0, isinstance(answer, str), ["scalar_string"]
        )
    return VerificationResult(0.0, False, ["unknown_contract_kind"])


def _numeric(answer: Any) -> VerificationResult:
    if isinstance(answer, bool):
        return VerificationResult(0.0, False, ["numeric_not_boolean"])
    if isinstance(answer, (int, float)):
        return VerificationResult(1.0, True, ["numeric_json_scalar"])
    if isinstance(answer, str) and re.fullmatch(
        r"[-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d+)?(?:\s*%)?",
        answer.strip(),
    ):
        return VerificationResult(0.9, True, ["numeric_text_scalar"])
    return VerificationResult(0.0, False, ["numeric_representation_invalid"])


def _boolean(answer: Any) -> VerificationResult:
    if isinstance(answer, bool):
        return VerificationResult(1.0, True, ["boolean_json_scalar"])
    if isinstance(answer, str) and answer.strip().lower() in {"true", "false", "yes", "no"}:
        return VerificationResult(0.9, True, ["boolean_text_scalar"])
    return VerificationResult(0.0, False, ["boolean_representation_invalid"])


def _enum(answer: Any, contract: AnswerContract) -> VerificationResult:
    if not isinstance(answer, str):
        return VerificationResult(0.0, False, ["enum_not_string"])
    if contract.allowed_labels and answer not in contract.allowed_labels:
        return VerificationResult(0.0, False, ["enum_label_not_allowed"])
    return VerificationResult(1.0 if contract.allowed_labels else 0.8, True, ["enum_label"])


def _list(answer: Any, strings_only: bool) -> VerificationResult:
    if not isinstance(answer, list):
        return VerificationResult(0.0, False, ["expected_json_array"])
    if strings_only and not all(isinstance(item, str) for item in answer):
        return VerificationResult(0.0, False, ["list_elements_not_strings"])
    return VerificationResult(1.0, True, ["ordered_list_preserved"])


def _object(answer: Any) -> VerificationResult:
    return (
        VerificationResult(1.0, True, ["json_object"])
        if isinstance(answer, dict)
        else VerificationResult(0.0, False, ["expected_json_object"])
    )


def _code(answer: Any) -> VerificationResult:
    if not isinstance(answer, str):
        return VerificationResult(0.0, False, ["code_not_string"])
    try:
        ast.parse(answer)
    except SyntaxError:
        return VerificationResult(0.0, False, ["code_syntax_invalid"])
    return VerificationResult(0.9, True, ["python_syntax_valid"])


def _prose(answer: Any, contract: AnswerContract) -> VerificationResult:
    if not isinstance(answer, str):
        return VerificationResult(0.0, False, ["prose_not_string"])
    words = re.findall(r"\b[\w'-]+\b", answer)
    sentences = [item for item in re.split(r"(?<=[.!?])\s+", answer) if item.strip()]
    reasons = ["prose_structure"]
    if contract.max_words is not None and len(words) > contract.max_words:
        return VerificationResult(0.0, False, [f"too_many_words:{len(words)}>{contract.max_words}"])
    if contract.max_sentences is not None and len(sentences) > contract.max_sentences:
        return VerificationResult(
            0.0, False, [f"too_many_sentences:{len(sentences)}>{contract.max_sentences}"]
        )
    lower = answer.lower()
    if any(word.lower() not in lower for word in contract.required_words):
        return VerificationResult(0.0, False, ["missing_required_word"])
    if any(word.lower() in lower for word in contract.forbidden_words):
        return VerificationResult(0.0, False, ["forbidden_word_present"])
    return VerificationResult(
        0.8, True, reasons, {"words": len(words), "sentences": len(sentences)}
    )
