from __future__ import annotations

import json
import re

from tokentriage.schemas import CandidateAnswer, Task


def try_formatting(task: Task) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if "json" not in lower and "format" not in lower and "валидный json" not in lower:
        return None

    # If the prompt contains a JSON object, return normalized JSON.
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

    return CandidateAnswer(
        answer=payload,
        confidence=0.92,
        source="deterministic_formatting",
        rationale="valid JSON object normalized",
    )
