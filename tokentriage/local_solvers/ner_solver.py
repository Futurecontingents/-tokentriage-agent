from __future__ import annotations

import re

from tokentriage.schemas import CandidateAnswer, Task


def try_ner(task: Task) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if not any(word in lower for word in ("ner", "entities", "named entities", "extract names", "сущност")):
        return None

    # Conservative heuristic: extract Title Case spans from the part after a colon if present.
    text = task.prompt.split(":", 1)[-1]
    spans = re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b", text)
    deduped = []
    for span in spans:
        if span not in deduped and span.lower() not in {"extract", "named", "entities"}:
            deduped.append(span)

    return CandidateAnswer(
        answer=deduped,
        confidence=0.78 if deduped else 0.52,
        source="deterministic_ner",
        rationale="title-case span extraction",
        metadata={"count": len(deduped)},
    )
