from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class ParsedResponse:
    raw: str
    answer: Any
    answer_type: str
    parse_method: str
    parse_error: str = ""


def parse_response(content: str) -> ParsedResponse:
    raw = str(content or "")
    text = raw.strip()
    if not text:
        return ParsedResponse(raw, "", "string", "empty", "empty_response")

    fenced = _unfence_complete_payload(text)
    if fenced is not None:
        parsed = _parse_complete_json(fenced)
        if parsed is not None:
            return _parsed_json(raw, parsed, "complete_markdown_fence")
        return ParsedResponse(
            raw, fenced, "string", "complete_markdown_fence", "fenced_payload_not_json"
        )

    parsed = _parse_complete_json(text)
    if parsed is not None:
        return _parsed_json(raw, parsed, "complete_json")
    return ParsedResponse(raw, text, "string", "trimmed_text")


def _parsed_json(raw: str, parsed: Any, method: str) -> ParsedResponse:
    if isinstance(parsed, dict) and set(parsed) == {"answer"}:
        answer = parsed["answer"]
        return ParsedResponse(raw, answer, type(answer).__name__, f"{method}_answer_envelope")
    return ParsedResponse(raw, parsed, type(parsed).__name__, method)


def _parse_complete_json(text: str) -> Any | None:
    try:
        value, end = json.JSONDecoder().raw_decode(text)
    except json.JSONDecodeError:
        return None
    return value if not text[end:].strip() else None


def _unfence_complete_payload(text: str) -> str | None:
    match = re.fullmatch(
        r"```(?:json|python|text)?\s*\n?(.*?)\n?```", text, flags=re.IGNORECASE | re.DOTALL
    )
    return match.group(1).strip() if match else None
