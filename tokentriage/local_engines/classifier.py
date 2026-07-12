from __future__ import annotations

import re
from dataclasses import dataclass

PRIMARY_DOMAINS = (
    "factual",
    "math",
    "logic",
    "sentiment",
    "summarization",
    "ner",
    "code_debugging",
    "code_output",
    "code_generation",
    "formatting_JSON",
    "multiple_choice",
    "unknown",
)


@dataclass(frozen=True, slots=True)
class DomainClassification:
    domains: tuple[str, ...]
    confidence: float
    evidence: tuple[str, ...]

    @property
    def primary(self) -> str:
        return self.domains[0]


def classify_domains(prompt: str) -> DomainClassification:
    """Prompt-only, multi-label classifier with conservative precedence."""
    text = prompt.casefold()
    labels: list[str] = []
    evidence: list[str] = []

    def add(label: str, reason: str) -> None:
        if label not in labels:
            labels.append(label)
            evidence.append(reason)

    code_block = "```" in prompt or bool(re.search(r"\bdef\s+\w+\s*\(", text))
    if code_block and re.search(r"\b(what does|what will).{0,80}\b(print|output)\b", text, re.S):
        add("code_output", "code plus output question")
    if re.search(r"\b(fix|debug|comparison bug|syntax error|traceback)\b", text):
        add("code_debugging", "debugging directive")
    if re.search(r"\b(implement|write|generate|create)\b.{0,60}\b(code|function|class|method|def)\b", text, re.S):
        add("code_generation", "code construction directive")
    if code_block and not any(label.startswith("code_") for label in labels):
        add("code_output", "code literal present")

    if re.search(r"\b(extract|identify|return)\b.{0,90}\b(email|url|entities|named entit|source order)\b", text, re.S):
        add("ner", "source-span extraction directive")
    if re.search(r"\b(summarize|summarise|summary|extractive summary|first sentence)\b", text):
        add("summarization", "summary directive")
    if re.search(r"\b(sentiment|positive|negative|neutral|stance)\b", text):
        add("sentiment", "sentiment label vocabulary")
    if re.search(
        r"\b(unique order|which item is first|constraint puzzle|must be true)\b|"
        r"\bitem-\d+\s+is before\s+item-\d+",
        text,
    ):
        add("logic", "finite-order or constraint language")
    if re.search(
        r"\b(compute|calculate|percent|percentage)\b|"
        r"\b\d+\s*[%+*/=-]\s*\d+|\b\d+(?:\.\d+)?%\s+of\b",
        text,
    ):
        add("math", "explicit numeric operation")
    if re.search(r"\bjson (?:object|array)\b|return only a json|keys?\s+[^\n]+using.+literal", text):
        add("formatting_JSON", "literal JSON contract")
    if re.search(r"\bchoose one exact label\b|\bone of\s*\[", text):
        add("multiple_choice", "closed label set")
    if re.search(r"\bwhat is the\b.{0,80}\bof\b|according to the packaged factual snapshot", text):
        add("factual", "factual relation question")

    if not labels:
        return DomainClassification(("unknown",), 0.40, ("no high-precision domain signal",))
    confidence = 0.995 if len(labels) == 1 else 0.96
    return DomainClassification(tuple(labels), confidence, tuple(evidence))
