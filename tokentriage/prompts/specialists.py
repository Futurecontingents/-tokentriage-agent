from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from tokentriage.answer_contract import AnswerContract
from tokentriage.schemas import Task

N0_SPECIALIST_PROMPT_VERSION = "n0-v1"

SpecialistCategory = Literal[
    "factual_qa",
    "math",
    "sentiment",
    "summarization",
    "ner",
    "code_debug",
    "logic",
    "code_generation",
    "unknown",
]

OFFICIAL_SPECIALIST_CATEGORIES: tuple[SpecialistCategory, ...] = (
    "factual_qa",
    "math",
    "sentiment",
    "summarization",
    "ner",
    "code_debug",
    "logic",
    "code_generation",
)


@dataclass(frozen=True, slots=True)
class SpecialistSelection:
    category: SpecialistCategory
    confidence: float
    reason: str
    signals: tuple[str, ...] = ()

    @property
    def specialized(self) -> bool:
        return self.category != "unknown"


def classify_specialist_category(task: Task) -> SpecialistSelection:
    """Infer one official semantic category from prompt text alone.

    The classifier intentionally ignores task labels. Multiple independent
    semantic requests are ambiguous and use the generic remote prompt instead of
    forcing a specialist. Output-format words such as JSON are not categories.
    """

    prompt = task.prompt.strip()
    lower = prompt.lower()
    instruction = _instruction_prefix(prompt)
    signals: list[tuple[SpecialistCategory, str]] = []

    code_evidence = bool(
        "```" in prompt
        or re.search(
            r"(?m)^\s*(?:def|class|import|from)\s+|"
            r"\b(?:function|console\.log|print)\s*\(|"
            r"\b(?:traceback|syntaxerror|typeerror|valueerror)\b",
            instruction,
        )
    )
    debug_cue = bool(
        re.search(
            r"\b(?:bug|debug|fix|traceback|exception|syntax error|runtime error)\b|"
            r"\bwhat (?:(?:does|will) .{0,40}|is the )(?:output|print)\b|"
            r"\b(?:find|identify) the error\b",
            lower,
        )
    )
    code_request = bool(
        re.search(
            r"\b(?:write|implement|generate|create)\b.{0,30}"
            r"\b(?:code|function|program|class|script|algorithm)\b",
            instruction,
        )
    )
    if debug_cue and (code_evidence or re.search(r"\b(?:code|program|script)\b", lower)):
        return SpecialistSelection(
            "code_debug", 0.98, "existing_code_or_error", ("existing_code_or_error",)
        )
    elif code_request:
        return SpecialistSelection(
            "code_generation",
            0.98,
            "explicit_code_generation",
            ("explicit_code_generation",),
        )

    ner_cue = re.search(
        r"\bnamed entit(?:y|ies)(?: recognition)?\b|\bner\b|"
        r"\b(?:extract|identify|list|return)\s+(?:all\s+)?(?:named\s+)?entities\b|"
        r"\b(?:extract|identify|list|return|label)\s+(?:all\s+|the\s+|each\s+)?"
        r"(?:people|persons|organizations?|locations?|dates?|emails?|urls?|entit(?:y|ies))\b|"
        r"\b(?:extract|return)\s+(?:structured\s+)?entities\s+as\s+json\b|"
        r"\b(?:extract|return)\s+json\s+(?:listing|for|with)\s+(?:the\s+)?"
        r"(?:people|persons|organizations?|entit(?:y|ies))\b",
        instruction,
    )
    if ner_cue:
        return SpecialistSelection(
            "ner", 0.98, "explicit_entity_extraction", ("explicit_entity_extraction",)
        )

    if re.search(
        r"\b(?:summari[sz]e|tl;?dr|condense)\b|"
        r"\b(?:write|provide|create|return)\s+(?:a\s+)?summary\b",
        instruction,
    ):
        signals.append(("summarization", "explicit_summary_request"))

    if re.search(
        r"\b(?:sentiment|polarity)\b|"
        r"\bclassify\b.{0,40}\b(?:positive|negative|neutral)\b|"
        r"\bpositive\s*,\s*negative\s*,\s*(?:or\s+)?neutral\b",
        instruction,
    ):
        signals.append(("sentiment", "explicit_sentiment_request"))

    ordering_terms = re.findall(
        r"\b(?:before|after|above|below|left|right|first|last|second|top|bottom|middle)\b",
        instruction,
    )
    math_cue = re.search(
        r"\b(?:calculate|compute|percentage|percent|ratio|sum|difference|product|quotient|"
        r"discount|sale price|final price|average|total)\b|\d+(?:\.\d+)?\s*%",
        instruction,
    )
    logic_cue = re.search(
        r"\b(?:logic|logical reasoning|deduce|infer)\b|"
        r"\bwhich (?:statement )?must be true\b|"
        r"\b(?:exactly one|at most one|if and only if)\b|"
        r"\b(?:sits?|stands?)\s+(?:immediately\s+)?(?:left|right)\s+of\b|"
        r"\b(?:all|no|some)\s+\w+\s+are\s+\w+\b|"
        r"\bif\s+.+\s+then\s+.+\b",
        instruction,
    ) or (len(ordering_terms) >= 2 and not math_cue)
    if logic_cue:
        return SpecialistSelection(
            "logic", 0.96, "explicit_logic_constraints", ("explicit_logic_constraints",)
        )

    arithmetic_expression = bool(
        re.search(r"(?:\d|\b[a-z]\b)\s*[+*/=]\s*(?:\d|\b[a-z]\b)", instruction)
        or re.search(r"\d\s*-\s*\d", instruction)
    )
    if arithmetic_expression or re.search(
        r"\b(?:calculate|compute|solve|evaluate|how many|how much|percentage|percent|"
        r"ratio|sum|difference|product|quotient|discount|sale price|final price|remain|"
        r"average|total)\b|\d+(?:\.\d+)?\s*%",
        instruction,
    ):
        signals.append(("math", "explicit_calculation"))

    categories = tuple(dict.fromkeys(category for category, _ in signals))
    signal_names = tuple(reason for _, reason in signals)
    if len(categories) == 1:
        return SpecialistSelection(categories[0], 0.98, signal_names[0], signal_names)
    if len(categories) > 1:
        return SpecialistSelection(
            "unknown",
            0.0,
            "ambiguous:" + ",".join(categories),
            signal_names,
        )

    if re.match(r"^(?:who|when|where)\b", lower) or re.search(
        r"\b(?:capital|author|composer|inventor|country|city|person|year|date|language|"
        r"planet|element|currency|founded|wrote|codename)\b",
        instruction,
    ):
        return SpecialistSelection("factual_qa", 0.78, "question_fallback", ("question",))
    return SpecialistSelection("unknown", 0.0, "no_high_precision_signal")


def _instruction_prefix(prompt: str) -> str:
    """Exclude common source/code payload markers from semantic cue matching."""

    prefix = prompt.split("```", 1)[0]
    prefix = re.split(
        r"(?im)(?:^|\n)\s*(?:text|passage|source|review|article|input|code)\s*:",
        prefix,
        maxsplit=1,
    )[0]
    return prefix[:500].lower()


def specialist_instruction(
    selection: SpecialistSelection, contract: AnswerContract
) -> str:
    """Return a short category-native instruction without a universal envelope."""

    category = selection.category
    if category == "factual_qa":
        return (
            "Answer the factual question with only the requested entity or value. "
            "Do not add explanation or unsupported facts."
        )
    if category == "math":
        return (
            "Compute carefully, preserve units and requested precision, and return only "
            "the requested final value."
        )
    if category == "sentiment":
        labels = ", ".join(contract.allowed_labels) or "the labels named in the task"
        return f"Return exactly one sentiment label from: {labels}."
    if category == "summarization":
        return (
            "Summarize only the supplied source. Preserve material names, numbers, and "
            "negations while obeying every length constraint."
        )
    if category == "ner":
        return (
            "Return only the requested entities in source order with exact source spelling. "
            "When structured spans are requested, include text, start, end, and type."
        )
    if category == "code_debug":
        return (
            "Analyze the existing code precisely. Return only the requested output or error, "
            "or corrected code only when a correction is requested."
        )
    if category == "logic":
        return "Apply every stated constraint and return only the requested conclusion."
    if category == "code_generation":
        return (
            "Return code only, preserve the requested language and signature, and satisfy "
            "all stated edge cases."
        )
    return ""


def apply_specialist_contract(
    selection: SpecialistSelection, contract: AnswerContract
) -> AnswerContract:
    """Tighten only unknown contracts when an N0 specialist is actually active."""

    if contract.known:
        return contract
    if selection.category == "factual_qa":
        return AnswerContract("scalar_string", 0.78, "n0_specialist")
    return contract
