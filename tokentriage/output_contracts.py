from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class OutputContractClass:
    code: str
    description: str
    minimum_cap: int
    standard_cap: int
    expanded_cap: int


_BASE = {
    "C0": ("one label", 12, 20, 28),
    "C1": ("one number", 16, 30, 40),
    "C2": ("short phrase", 24, 40, 60),
    "C3": ("label plus one sentence", 45, 70, 90),
    "C4": ("concise factual answer", 60, 100, 130),
    "C5": ("two-part factual comparison", 90, 140, 180),
    "C6": ("multi-output math", 80, 140, 180),
    "C7": ("exact sentence count", 70, 120, 180),
    "C8": ("exact bullet count", 70, 120, 180),
    "C9": ("structured NER list", 80, 160, 200),
    "C10": ("corrected code or debugging", 120, 220, 260),
    "C11": ("generated function or script", 180, 220, 320),
    "C12": ("unknown or complex", 180, 220, 260),
}
_COUNT_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
}
_COUNT_PATTERN = r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)"


def infer_output_contract_class(prompt: str) -> OutputContractClass:
    """Infer only requested output shape and size from prompt text."""
    lower = " ".join(prompt.lower().split())
    code = "C12"
    if re.search(r"\b(return|write|implement|define|generate)\b.*\b(function|script|code)\b", lower):
        code = "C11"
    elif "```" in prompt or re.search(r"\b(debug|fix|corrected code|defect)\b", lower):
        code = "C10"
    elif re.search(r"\b(named entities|extract every|extract all|\bner\b)\b", lower):
        code = "C9"
    elif re.search(rf"exactly\s+{_COUNT_PATTERN}\s+bullet", lower):
        code = "C8"
    elif re.search(rf"exactly\s+{_COUNT_PATTERN}\s+sentence", lower):
        code = "C7"
    elif _looks_multi_output_math(lower):
        code = "C6"
    elif re.search(r"\b(compare|difference between|differs? from|versus|\bvs\.?\b)\b", lower):
        code = "C5"
    elif re.search(r"\b(classify|sentiment|label)\b", lower) and re.search(
        r"\b(reason|explain|justif)\w*\b", lower
    ):
        code = "C3"
    elif re.search(r"\b(classify|sentiment|label)\b", lower):
        code = "C0"
    elif _looks_one_number(lower):
        code = "C1"
    elif re.search(r"\b(briefly explain|explain|define|what is|who|where|when)\b", lower):
        code = "C4"
    elif re.search(r"\b(short phrase|one phrase|one word|name)\b", lower):
        code = "C2"
    description, minimum, standard, expanded = _BASE[code]
    if code == "C7":
        count = _requested_count(lower, "sentence")
        minimum, standard, expanded = _scaled(count, 32, 46, 64)
    elif code == "C8":
        count = _requested_count(lower, "bullet")
        word_limit = _word_limit(lower)
        base = max(18, word_limit * 2 if word_limit else 28)
        minimum, standard, expanded = _scaled(count, base, base + 12, base + 24)
    return OutputContractClass(code, description, minimum, standard, expanded)


def cap_for(prompt: str, tier: str = "standard") -> int:
    contract = infer_output_contract_class(prompt)
    return int(getattr(contract, f"{tier}_cap"))


def compact_contract_text(prompt: str) -> str:
    contract = infer_output_contract_class(prompt)
    return f"{contract.code} {contract.description}"


def _looks_multi_output_math(lower: str) -> bool:
    math_terms = re.search(r"\b(percent|percentage|ratio|cost|remain|average|interest|rate|equation|calculate|how many|how much)\b", lower)
    multi = lower.count("?") > 1 or re.search(r"\b(and|both)\b.*\b(how|what|cost|amount|spent|remain)", lower)
    return bool(math_terms and multi)


def _looks_one_number(lower: str) -> bool:
    return bool(re.search(r"\b(calculate|compute|evaluate|how many|how much)\b", lower))


def _requested_count(lower: str, unit: str) -> int:
    match = re.search(rf"exactly\s+({_COUNT_PATTERN})\s+{unit}", lower)
    if not match:
        return 1
    raw = match.group(1)
    return max(1, int(raw) if raw.isdigit() else _COUNT_WORDS[raw])


def _word_limit(lower: str) -> int:
    match = re.search(r"(?:no longer than|at most|<=?)\s*(\d+)\s*words", lower)
    return int(match.group(1)) if match else 0


def _scaled(count: int, per_min: int, per_standard: int, per_expanded: int) -> tuple[int, int, int]:
    return (
        min(220, 12 + count * per_min),
        min(240, 16 + count * per_standard),
        min(320, 20 + count * per_expanded),
    )
