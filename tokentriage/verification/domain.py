from __future__ import annotations

import ast
import json
from dataclasses import dataclass
from typing import Any

from tokentriage.local_engines.candidate import Candidate, ProofLevel
from tokentriage.local_engines.contracts import ContractSpec


@dataclass(frozen=True, slots=True)
class VerificationOutcome:
    score: float
    is_valid: bool
    reasons: tuple[str, ...]
    metadata: tuple[tuple[str, Any], ...] = ()


def verify_local_candidate(candidate: Candidate, contract: ContractSpec, prompt: str) -> VerificationOutcome:
    reasons: list[str] = []
    if candidate.is_abstention:
        return VerificationOutcome(0.0, False, (candidate.abstain_reason or "abstain",))
    if not candidate.consumed_input:
        reasons.append("input_not_fully_consumed")
    if candidate.proof_level in {ProofLevel.HEURISTIC, ProofLevel.MODEL_ONLY}:
        reasons.append("proof_level_requires_independent_semantic_verification")
    answer = candidate.answer
    if answer is None or (isinstance(answer, str) and not answer.strip()):
        reasons.append("empty_answer")

    if contract.kind == "JSON object":
        parsed = _json(answer)
        if not isinstance(parsed, dict):
            reasons.append("not_json_object")
        elif contract.required_keys and tuple(parsed.keys()) != contract.required_keys:
            reasons.append("json_keys_mismatch")
    elif contract.kind == "JSON array":
        if not isinstance(_json(answer), list):
            reasons.append("not_json_array")
    elif contract.kind == "integer":
        try:
            value = float(answer)
            if not value.is_integer():
                reasons.append("not_integer")
        except (TypeError, ValueError):
            reasons.append("not_numeric")
    elif contract.kind == "decimal":
        try:
            float(answer)
        except (TypeError, ValueError):
            reasons.append("not_numeric")
    elif contract.kind in {"single label", "multiple choice"} and contract.allowed_labels:
        if str(answer) not in contract.allowed_labels:
            reasons.append("label_not_allowed")
    elif contract.kind == "code only":
        try:
            tree = ast.parse(str(answer))
        except SyntaxError:
            reasons.append("python_parse_failed")
        else:
            if not any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) for node in tree.body):
                reasons.append("required_code_definition_missing")

    text = str(answer)
    if contract.max_words is not None and len(text.split()) > contract.max_words:
        reasons.append("word_limit_exceeded")
    if contract.max_sentences is not None and sum(text.count(mark) for mark in ".!?") > contract.max_sentences:
        reasons.append("sentence_limit_exceeded")
    if contract.max_characters is not None and len(text) > contract.max_characters:
        reasons.append("character_limit_exceeded")
    if contract.source_span_required:
        parsed = _json(answer)
        if not isinstance(parsed, list) or not all(isinstance(value, str) and value in prompt for value in parsed):
            reasons.append("source_span_missing")

    valid = not reasons
    return VerificationOutcome(1.0 if valid else 0.0, valid, tuple(reasons or ("verified",)))


def _json(value: Any) -> Any:
    if not isinstance(value, str):
        return value
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return None
