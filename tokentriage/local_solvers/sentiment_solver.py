from __future__ import annotations

import re

from tokentriage.schemas import CandidateAnswer, Task

POSITIVE = {
    "love",
    "great",
    "excellent",
    "amazing",
    "good",
    "happy",
    "fantastic",
    "best",
    "positive",
    "нравится",
    "отлично",
    "класс",
    "супер",
    "хорош",
}
NEGATIVE = {
    "hate",
    "bad",
    "terrible",
    "awful",
    "worst",
    "poor",
    "sad",
    "negative",
    "ужас",
    "плохо",
    "ненавиж",
    "отстой",
}


def try_sentiment(task: Task) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if not any(word in lower for word in ("sentiment", "тональность", "positive", "negative", "настроение")):
        return None

    tokens = set(re.findall(r"[\wа-яё]+", lower, flags=re.IGNORECASE))
    positive_hits = sum(1 for word in POSITIVE if word in lower or word in tokens)
    negative_hits = sum(1 for word in NEGATIVE if word in lower or word in tokens)

    if positive_hits == 0 and negative_hits == 0:
        return CandidateAnswer("neutral", 0.55, "deterministic_sentiment", "no polarity keywords")
    if positive_hits > negative_hits:
        return CandidateAnswer("positive", 0.82, "deterministic_sentiment", "positive keywords")
    if negative_hits > positive_hits:
        return CandidateAnswer("negative", 0.82, "deterministic_sentiment", "negative keywords")
    return CandidateAnswer("neutral", 0.62, "deterministic_sentiment", "mixed polarity keywords")
