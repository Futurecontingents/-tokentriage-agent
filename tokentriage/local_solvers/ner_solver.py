from __future__ import annotations

import re

from tokentriage.schemas import CandidateAnswer, Task

STOP_SPANS = {
    "Contact",
    "Date",
    "Email",
    "Extract",
    "Entities",
    "Entity",
    "Find",
    "Identify",
    "Named",
    "Names",
    "The",
    "URL",
    "Visit",
}


def try_ner(task: Task) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if not any(
        word in lower
        for word in (
            "ner",
            "entities",
            "entity",
            "named entities",
            "extract names",
            "extract emails",
            "extract urls",
            "сущност",
        )
    ):
        return None

    text = task.prompt.split(":", 1)[-1]
    spans: list[str] = []
    spans.extend(re.findall(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", text))
    spans.extend(match.rstrip(".,;)") for match in re.findall(r"https?://\S+", text))
    spans.extend(re.findall(r"\b\d{4}-\d{2}-\d{2}\b", text))
    spans.extend(
        re.findall(
            r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)"
            r"[a-z]*\s+\d{1,2},\s+\d{4}\b",
            text,
        )
    )
    spans.extend(re.findall(r"\b[A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*\b", text))

    deduped = []
    for span in spans:
        if span in STOP_SPANS:
            continue
        if any(span != existing and span in existing for existing in deduped):
            continue
        if span not in deduped:
            deduped.append(span)

    return CandidateAnswer(
        answer=deduped,
        confidence=0.82 if deduped else 0.52,
        source="deterministic_ner",
        rationale="source-grounded entity span extraction",
        metadata={"count": len(deduped)},
    )
