from __future__ import annotations

import re
from dataclasses import dataclass

from tokentriage.schemas import KNOWN_TASK_TYPES, Task

CANONICAL_CATEGORY_ALIASES: dict[str, str] = {
    "arithmetic": "math",
    "math": "math",
    "code_debugging": "code_debug",
    "code_debug": "code_debug",
    "code_generation": "code_generation",
    "formatting_json": "formatting",
    "formatting": "formatting",
    "logic_puzzle": "logic",
    "logic_puzzles": "logic",
    "logic": "logic",
    "multi_step_word_problem": "math",
    "multi_step_word_problems": "math",
    "structured_ner": "ner",
    "ner": "ner",
    "summarization_constraints": "summarization",
    "summarization": "summarization",
    "unknown_mixed": "unknown",
    "unknown": "unknown",
    "mixed": "unknown",
    "qa": "factual_qa",
    "question_answering": "factual_qa",
    "code": "code_generation",
    "debugging": "code_debug",
    "entity_extraction": "ner",
    "named_entity_recognition": "ner",
    "summary": "summarization",
    "summarize": "summarization",
    "json": "formatting",
}


@dataclass(slots=True)
class TaskFeatures:
    length_chars: int
    has_code: bool
    has_numbers: bool
    has_equation_operator: bool
    asks_for_summary: bool
    asks_for_sentiment: bool
    asks_for_entities: bool
    asks_for_json: bool
    asks_for_logic: bool
    asks_for_generation: bool


def extract_features(prompt: str) -> TaskFeatures:
    lower = prompt.lower()
    return TaskFeatures(
        length_chars=len(prompt),
        has_code="```" in prompt
        or bool(
            re.search(
                r"(?m)^\s*(?:def|class|import|from)\s+|"
                r"\b(?:console\.log|function|print)\s*\(",
                lower,
            )
        ),
        has_numbers=bool(re.search(r"\d", prompt)),
        has_equation_operator=bool(re.search(r"[+\-*/=]", prompt)),
        asks_for_summary=any(word in lower for word in ("summarize", "summary", "tl;dr")),
        asks_for_sentiment=any(
            word in lower for word in ("sentiment", "positive", "negative", "neutral")
        ),
        asks_for_entities=bool(re.search(r"\bner\b", lower))
        or any(
            word in lower
            for word in (
                "entities",
                "entity",
                "extract names",
                "extract emails",
                "extract urls",
                "named entities",
            )
        ),
        asks_for_json=any(
            word in lower
            for word in (
                "json",
                "schema",
                "format",
                "convert",
                "lowercase",
                "uppercase",
                "title case",
                "comma-separated",
                "comma separated",
            )
        ),
        asks_for_logic=any(
            word in lower for word in ("logic", "logical", "if and only if", "truth", "deduce")
        ),
        asks_for_generation=any(
            word in lower for word in ("write code", "generate code", "implement")
        ),
    )


def classify_task(task: Task) -> str:
    explicit = normalize_type(task.task_type)
    if explicit != "unknown":
        return explicit

    prompt = task.prompt
    lower = prompt.lower()
    features = extract_features(prompt)

    if features.has_code and any(
        word in lower for word in ("bug", "debug", "fix", "traceback", "error", "syntax", "output")
    ):
        return "code_debug"
    if features.has_code or features.asks_for_generation:
        return "code_generation"
    if features.asks_for_sentiment:
        return "sentiment"
    if features.asks_for_entities:
        return "ner"
    if features.asks_for_summary:
        return "summarization"
    if features.asks_for_json:
        return "formatting"
    if features.has_numbers and (
        features.has_equation_operator
        or any(w in lower for w in ("calculate", "compute", "what is"))
    ):
        return "math"
    if features.asks_for_logic:
        return "logic"
    if "?" in prompt or any(
        lower.startswith(prefix) for prefix in ("who ", "what ", "when ", "where ", "why ", "how ")
    ):
        return "factual_qa"
    return "unknown"


def normalize_type(task_type: str | None) -> str:
    if not task_type:
        return "unknown"
    normalized = task_type.strip().lower().replace("-", "_").replace(" ", "_")
    normalized = CANONICAL_CATEGORY_ALIASES.get(normalized, normalized)
    return normalized if normalized in KNOWN_TASK_TYPES else "unknown"
