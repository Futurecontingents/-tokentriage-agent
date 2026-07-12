from __future__ import annotations

import json
import math
import re
from typing import Any


def normalize_scalar(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    return " ".join(str(value).strip().split())


def validate(candidate: Any, key: dict[str, Any]) -> bool:
    kind = str(key.get("validator", "exact"))
    expected = key.get("expected_answer")
    if kind == "exact":
        return normalize_scalar(candidate).casefold() == normalize_scalar(expected).casefold()
    if kind == "numeric":
        try:
            return math.isclose(float(candidate), float(expected), rel_tol=1e-9, abs_tol=1e-9)
        except (TypeError, ValueError):
            return False
    if kind == "json":
        try:
            parsed = json.loads(candidate) if isinstance(candidate, str) else candidate
        except (TypeError, ValueError):
            return False
        return parsed == expected
    if kind == "python_code":
        text = str(candidate).strip().removeprefix("```python").removesuffix("```").strip()
        return text == str(expected).strip()
    if kind == "source_spans":
        try:
            parsed = json.loads(candidate) if isinstance(candidate, str) else candidate
        except (TypeError, ValueError):
            return False
        if parsed != expected or not isinstance(parsed, list):
            return False
        source = str(key.get("source_text", ""))
        return all(isinstance(value, str) and value in source for value in parsed)
    if kind == "word_limited_exact":
        text = normalize_scalar(candidate)
        return text == normalize_scalar(expected) and len(text.split()) <= int(
            key.get("max_words", 0)
        )
    if kind == "regex":
        return re.fullmatch(str(key.get("pattern", "")), str(candidate).strip()) is not None
    raise ValueError(f"unknown validator: {kind}")
