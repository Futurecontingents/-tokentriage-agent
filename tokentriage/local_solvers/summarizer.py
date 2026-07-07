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

    if "key point" in lower or "main point" in lower or "main idea" in lower:
        selected = [key_sentence(sentences)]
    elif "one sentence" in lower or "one-sentence" in lower or len(sentences) <= 2:
        selected = [sentences[0]]
    else:
        selected = sentences[:2]

    summary = " ".join(selected)
    confidence = 0.84 if len(sentences) <= 5 else 0.72
    return CandidateAnswer(
        answer=summary,
        confidence=confidence,
        source="deterministic_summarizer",
        rationale="extractive first-sentences summary",
        metadata={"sentences_used": len(selected), "sentences_total": len(sentences)},
    )


def key_sentence(sentences: list[str]) -> str:
    keywords = ("therefore", "because", "important", "must", "should", "reduces", "prevents")
    for sentence in sentences:
        lower = sentence.lower()
        if any(keyword in lower for keyword in keywords):
            return sentence
    return sentences[0]
