from __future__ import annotations

import json
import re

from tokentriage.schemas import CandidateAnswer, Task


def try_formatting(task: Task) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if not any(
        word in lower
        for word in (
            "json",
            "format",
            "convert",
            "lowercase",
            "uppercase",
            "title case",
            "comma-separated",
            "comma separated",
            "валидный json",
        )
    ):
        return None

    case_candidate = try_case_transform(task.prompt)
    if case_candidate:
        return case_candidate

    list_candidate = try_comma_list(task.prompt)
    if list_candidate:
        return list_candidate

    match = re.search(r"\{.*\}", task.prompt, flags=re.DOTALL)
    if not match:
        return None

    try:
        payload = json.loads(match.group(0))
    except json.JSONDecodeError:
        return CandidateAnswer(
            answer=None,
            confidence=0.0,
            source="deterministic_formatting",
            rationale="json_parse_failed",
        )

    field_candidate = try_json_field_extract(task.prompt, payload)
    if field_candidate:
        return field_candidate

    return CandidateAnswer(
        answer=payload,
        confidence=0.92,
        source="deterministic_formatting",
        rationale="valid JSON object normalized",
        metadata={"formatting_kind": "json_normalize"},
    )


def try_case_transform(prompt: str) -> CandidateAnswer | None:
    lower = prompt.lower()
    transform = ""
    if "lowercase" in lower or "lower case" in lower:
        transform = "lower"
    elif "uppercase" in lower or "upper case" in lower:
        transform = "upper"
    elif "title case" in lower:
        transform = "title"
    if not transform:
        return None

    text = text_after_colon(prompt)
    if text == "":
        return None

    if transform == "lower":
        answer = text.lower()
    elif transform == "upper":
        answer = text.upper()
    else:
        answer = text.title()
    return CandidateAnswer(
        answer=answer,
        confidence=0.93,
        source="deterministic_formatting",
        rationale=f"{transform}case transform",
        metadata={"formatting_kind": "case_transform", "transform": transform},
    )


def try_comma_list(prompt: str) -> CandidateAnswer | None:
    lower = prompt.lower()
    if "comma-separated" not in lower and "comma separated" not in lower:
        return None

    text = text_after_colon(prompt)
    if "," not in text:
        return None
    items = [item.strip() for item in text.split(",") if item.strip()]
    if len(items) < 2:
        return None
    return CandidateAnswer(
        answer=items,
        confidence=0.92,
        source="deterministic_formatting",
        rationale="comma-separated list extraction",
        metadata={"formatting_kind": "list_extract", "count": len(items)},
    )


def try_json_field_extract(prompt: str, payload: object) -> CandidateAnswer | None:
    if not isinstance(payload, dict):
        return None
    lower = prompt.lower()
    if "extract" not in lower and "value of" not in lower and "field" not in lower:
        return None

    field_match = re.search(r"(?:field|value of|key)\s+['\"]?([A-Za-z_][\w-]*)['\"]?", prompt, flags=re.IGNORECASE)
    if not field_match:
        field_match = re.search(r"extract\s+['\"]?([A-Za-z_][\w-]*)['\"]?", prompt, flags=re.IGNORECASE)
    if not field_match:
        return None

    field = field_match.group(1)
    if field not in payload:
        return None
    return CandidateAnswer(
        answer=payload[field],
        confidence=0.94,
        source="deterministic_formatting",
        rationale="json field extracted",
        metadata={"formatting_kind": "json_field_extract", "field": field},
    )


def text_after_colon(prompt: str) -> str:
    if ":" not in prompt:
        return ""
    return prompt.rsplit(":", 1)[1].strip()
