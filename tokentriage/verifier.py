from __future__ import annotations

import json
import re
from typing import Any

from tokentriage.schemas import CandidateAnswer, Task, VerificationResult


def verify_candidate(task: Task, candidate: CandidateAnswer | None) -> VerificationResult:
    if candidate is None:
        return VerificationResult(score=0.0, is_valid=False, reasons=["no_candidate"])
    if not candidate.has_answer:
        return VerificationResult(score=0.0, is_valid=False, reasons=["empty_answer"])

    score = clamp(candidate.confidence)
    reasons = [candidate.source]
    answer = candidate.answer

    if task.task_type == "math":
        if looks_numeric(answer):
            score = max(score, 0.96)
            reasons.append("numeric_answer")
        elif looks_numeric_with_unit(answer):
            score = max(score, 0.94)
            reasons.append("numeric_answer_with_unit")
        else:
            score = min(score, 0.40)
            reasons.append("math_answer_not_numeric")

    elif task.task_type in {"sentiment"}:
        if str(answer).lower() in {"positive", "negative", "neutral"}:
            score = max(score, candidate.confidence)
            reasons.append("valid_sentiment_label")
        else:
            score = min(score, 0.30)
            reasons.append("invalid_sentiment_label")

    elif task.task_type == "ner":
        if isinstance(answer, list):
            score = max(score, min(0.88, 0.60 + 0.05 * len(answer)))
            reasons.append("list_entities")
            if all(str(entity) in task.prompt for entity in answer):
                reasons.append("entities_present_in_prompt")
                score = max(score, 0.80)
        else:
            score = min(score, 0.30)
            reasons.append("ner_answer_not_list")

    elif task.task_type == "summarization":
        if len(str(answer)) < len(task.prompt):
            reasons.append("summary_shorter_than_prompt")
            score = max(score, candidate.confidence)
        else:
            score = min(score, 0.50)
            reasons.append("summary_not_shorter")

    elif task.task_type == "formatting":
        if is_json_like(answer):
            score = max(score, 0.86)
            reasons.append("json_like")
        elif candidate.metadata.get("formatting_kind") in {"case_transform", "json_field_extract"}:
            score = max(score, candidate.confidence)
            reasons.append(str(candidate.metadata["formatting_kind"]))
        else:
            score = min(score, 0.50)
            reasons.append("format_not_json_like")

    elif task.task_type in {"code_debug", "code_generation"}:
        if candidate.metadata.get("code_kind") in {"syntax_error", "python_output"}:
            score = max(score, candidate.confidence)
            reasons.append(str(candidate.metadata["code_kind"]))
        elif "```" in str(answer) or "def " in str(answer) or "return" in str(answer):
            reasons.append("code_like")
        else:
            score = min(score, 0.55)
            reasons.append("not_code_like")

    else:
        if len(str(answer).strip()) > 0:
            reasons.append("non_empty")

    return VerificationResult(score=clamp(score), is_valid=score > 0.0, reasons=reasons)


def accepted(task: Task, verification: VerificationResult, thresholds: dict[str, float]) -> bool:
    threshold = thresholds.get(task.task_type, thresholds.get("unknown", 0.90))
    return verification.is_valid and verification.score >= threshold


def looks_numeric(value: Any) -> bool:
    return bool(re.fullmatch(r"[-+]?\d+(?:\.\d+)?", str(value).strip()))


def looks_numeric_with_unit(value: Any) -> bool:
    return bool(re.fullmatch(r"[-+]?\d+(?:\.\d+)?\s*(?:%|[A-Za-z]+)", str(value).strip()))


def is_json_like(value: Any) -> bool:
    if isinstance(value, (dict, list)):
        return True
    try:
        json.loads(str(value))
        return True
    except json.JSONDecodeError:
        return False


def clamp(value: float) -> float:
    return max(0.0, min(1.0, float(value)))
