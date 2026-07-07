from __future__ import annotations

import re

from tokentriage.schemas import CandidateAnswer, Task


def try_summarize(task: Task) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if not any(word in lower for word in ("summarize", "summary", "tl;dr", "резюм", "кратко")):
        return None

    text = task.prompt
    if ":" in text:
        text = text.split(":", 1)[1]

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    if not sentences:
        return None

    summary = " ".join(sentences[:2])
    confidence = 0.80 if len(sentences) <= 5 else 0.68
    return CandidateAnswer(
        answer=summary,
        confidence=confidence,
        source="deterministic_summarizer",
        rationale="extractive first-sentences summary",
        metadata={"sentences_used": min(2, len(sentences)), "sentences_total": len(sentences)},
    )
