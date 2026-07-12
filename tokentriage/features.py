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
        asks_for_generation=_asks_for_code_generation(lower),
    )


def classify_task(task: Task) -> str:
    explicit = normalize_type(task.task_type)
    if explicit != "unknown":
        return explicit

    prompt = task.prompt
    lower = prompt.lower()
    features = extract_features(prompt)

    if features.has_code and (
        any(
            word in lower
            for word in ("bug", "debug", "fix", "traceback", "error", "syntax", "output")
        )
        or bool(
            re.search(
                r"\bwhat\s+(?:does|will)\s+(?:this|the).+\bprint\b",
                lower,
                flags=re.DOTALL,
            )
        )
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
        or _looks_like_quantity_question(lower)
    ):
        return "math"
    if features.asks_for_logic or _looks_like_logic_question(lower):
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


def _looks_like_quantity_question(lower: str) -> bool:
    question_target = bool(
        re.search(
            r"\b(?:how\s+(?:many|much)|what\s+is\s+(?:the\s+)?(?:final|new|total))\b",
            lower,
        )
    )
    if not question_target:
        return False
    numeric_mentions = len(re.findall(r"\d+(?:\.\d+)?", lower))
    explicit_fraction = bool(
        re.search(
            r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten)\s+"
            r"(?:half|halves|third|thirds|quarter|quarters|fourth|fourths|fifth|fifths|"
            r"sixth|sixths|seventh|sevenths|eighth|eighths|ninth|ninths|tenth|tenths)\b",
            lower,
        )
    )
    arithmetic_context = any(
        marker in lower
        for marker in (
            "%",
            " percent",
            "discount",
            "coupon",
            "fraction",
            " half",
            " third",
            " quarter",
            " fifth",
            " sixth",
            " seventh",
            " eighth",
            " ninth",
            " tenth",
            " remain",
            " paid",
            " absent",
            " deducted",
            " concentration",
            " km/h",
            " liters",
            " salary",
            " price",
        )
    )
    return (numeric_mentions >= 2 or (numeric_mentions >= 1 and explicit_fraction)) and arithmetic_context


def _looks_like_logic_question(lower: str) -> bool:
    return bool(
        re.search(
            r"\b(?:sits?|stands?|placed?)\b.+\b(?:left|right|middle|between|end)\b|"
            r"\b(?:must\s+be\s+true|cannot\s+be\s+true|which\s+(?:option|statement))\b|"
            r"\bexactly\s+(?:one|two|three)\b.+\b(?:assigned|selected|placed|sits?)\b",
            lower,
            flags=re.DOTALL,
        )
        or (
            len(re.findall(r"\b(?:before|after|depends?\s+on)\b", lower)) >= 2
            and bool(re.search(r"\b(?:who|which|what)\b", lower))
        )
    )


def _asks_for_code_generation(lower: str) -> bool:
    """Recognize explicit implementation requests without treating code discussion as generation."""
    return bool(
        re.search(
            r"\b(?:write|create|generate|produce|return)\s+"
            r"(?:(?:a|an|the)\s+)?(?:(?:python|java|javascript|typescript|c\+\+|sql)\s+)?"
            r"(?:code|program|script|solution|function|method|class|query|regex)\b|"
            r"\b(?:complete|implement)\s+(?:(?:the|this|following|a)\s+)?"
            r"(?:function|method|class|algorithm|program|code|stub)\b|"
            r"\bfill\s+in\s+(?:the\s+)?missing\s+(?:code|function|method|body)\b|"
            r"\b(?:define|defining)\s+(?:a\s+)?(?:function|method|class)\b|"
            r"(?:^|[.!?]\s+)(?:please\s+)?implement\b",
            lower,
            flags=re.DOTALL,
        )
    )
