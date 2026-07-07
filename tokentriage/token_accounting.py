from __future__ import annotations

import json
from typing import Any


def estimate_tokens(value: Any) -> int:
    text = stringify_for_tokens(value)
    if not text:
        return 0
    return max(1, int(len(text) / 4))


def stringify_for_tokens(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value).strip()


def parse_remote_usage(usage: Any) -> dict[str, int]:
    if not isinstance(usage, dict):
        return {"input": 0, "output": 0, "total": 0}

    input_tokens = first_int(usage, ("prompt_tokens", "input_tokens", "remote_input_tokens"))
    output_tokens = first_int(usage, ("completion_tokens", "output_tokens", "remote_output_tokens"))
    total_tokens = first_int(usage, ("total_tokens", "remote_total_tokens"))
    if total_tokens == 0 and (input_tokens or output_tokens):
        total_tokens = input_tokens + output_tokens
    return {"input": input_tokens, "output": output_tokens, "total": total_tokens}


def first_int(raw: dict[str, Any], keys: tuple[str, ...]) -> int:
    for key in keys:
        value = raw.get(key)
        if isinstance(value, bool):
            continue
        if isinstance(value, int):
            return max(0, value)
        if isinstance(value, float):
            return max(0, int(value))
    return 0
