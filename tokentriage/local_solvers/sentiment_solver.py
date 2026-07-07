from __future__ import annotations

import re

from tokentriage.schemas import CandidateAnswer, Task

POSITIVE = {
    "delightful",
    "love",
    "great",
    "excellent",
    "amazing",
    "good",
    "happy",
    "liked",
    "reliable",
    "smooth",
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
    "broken",
    "disappointing",
    "frustrating",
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
NEUTRAL = {
    "average",
    "fine",
    "neutral",
    "okay",
    "ordinary",
    "standard",
}
NEGATIONS = {"not", "never", "no", "isn't", "isnt", "wasn't", "wasnt", "don't", "dont"}


def try_sentiment(task: Task) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if not any(word in lower for word in ("sentiment", "тональность", "positive", "negative", "настроение")):
        return None

    text = sentiment_text(task.prompt)
    tokens = re.findall(r"[\w'а-яё]+", text.lower(), flags=re.IGNORECASE)
    positive_hits, negative_hits, neutral_hits = polarity_counts(tokens)

    if positive_hits == 0 and negative_hits == 0:
        confidence = 0.76 if neutral_hits else 0.55
        rationale = "neutral keywords" if neutral_hits else "no polarity keywords"
        return CandidateAnswer("neutral", confidence, "deterministic_sentiment", rationale)
    if positive_hits > negative_hits:
        return CandidateAnswer("positive", 0.86, "deterministic_sentiment", "positive keywords")
    if negative_hits > positive_hits:
        return CandidateAnswer("negative", 0.86, "deterministic_sentiment", "negative keywords")
    return CandidateAnswer("neutral", 0.62, "deterministic_sentiment", "mixed polarity keywords")


def sentiment_text(prompt: str) -> str:
    if ":" in prompt:
        return prompt.split(":", 1)[1]
    return prompt


def polarity_counts(tokens: list[str]) -> tuple[int, int, int]:
    positive_hits = 0
    negative_hits = 0
    neutral_hits = 0
    for index, token in enumerate(tokens):
        previous = tokens[index - 1] if index > 0 else ""
        negated = previous in NEGATIONS
        if token in POSITIVE:
            if negated:
                negative_hits += 1
            else:
                positive_hits += 1
        elif token in NEGATIVE:
            if negated:
                positive_hits += 1
            else:
                negative_hits += 1
        elif token in NEUTRAL:
            neutral_hits += 1
    return positive_hits, negative_hits, neutral_hits
