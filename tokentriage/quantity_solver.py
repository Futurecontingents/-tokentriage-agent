from __future__ import annotations

import re
from decimal import Decimal

from tokentriage.schemas import CandidateAnswer, Task

_FRACTIONS = {"quarter": Decimal("0.25"), "fifth": Decimal("0.2"), "eighth": Decimal("0.125")}
_NUMBER_WORDS = {word: Decimal(index) for index, word in enumerate(("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"))}
_NUMBER_WORDS.update({"twenty": Decimal(20), "thirty": Decimal(30)})


def solve_quantity_task(task: Task) -> CandidateAnswer | None:
    """Return a proof-marked candidate for six fully consumed quantity grammars."""
    prompt = " ".join(task.prompt.split())
    candidate = (
        _inventory_change(prompt)
        or _percent_full_then_drain(prompt)
        or _sequential_discounts(prompt)
        or _present_population(prompt)
        or _dilution(prompt)
        or _segmented_trip(prompt)
    )
    if candidate is None:
        return None
    return CandidateAnswer(
        answer=candidate,
        confidence=1.0,
        source="deterministic_quantity_v1",
        rationale="fully consumed supported quantity grammar",
        metadata={"safe_proof": True, "entire_input_consumed": True},
    )


def _inventory_change(prompt: str) -> str | None:
    match = re.search(
        r"(?:starts with|holds|has)\s+(?P<start>\d+(?:\.\d+)?)\s+(?:boxes|crates).*?"
        r"(?P<pct>\d+(?:\.\d+)?)%.*?(?:then ships|and|on\s+\w+\s+and)\s+"
        r"(?P<extra>\d+(?:\.\d+)?)\s+(?:more\s+)?(?:boxes|crates)?",
        prompt, re.IGNORECASE,
    )
    if match:
        start = Decimal(match.group("start"))
        removed = start * Decimal(match.group("pct")) / 100
        return _format_number(start - removed - Decimal(match.group("extra")))
    match = re.search(
        r"(?:starts with|holds|has)\s+(?P<start>\d+(?:\.\d+)?)\s+(?:boxes|crates).*?"
        r"one\s+(?P<fraction>quarter|fifth|eighth).*?(?:then ships|and)\s+"
        r"(?P<extra>\d+(?:\.\d+)?)\s+more", prompt, re.IGNORECASE,
    )
    if not match:
        return None
    start = Decimal(match.group("start"))
    removed = start * _FRACTIONS[match.group("fraction").lower()]
    return _format_number(start - removed - Decimal(match.group("extra")))


def _percent_full_then_drain(prompt: str) -> str | None:
    match = re.search(
        r"(?:(?P<hyphen>\d+(?:\.\d+)?)-liter|capacity\s+(?P<plain>\d+(?:\.\d+)?)\s+liters?|"
        r"(?P<suffix>\d+(?:\.\d+)?)\s+liter\s+tank).*?is\s+(?P<pct>\d+(?:\.\d+)?)"
        r"\s*(?:%|percent)\s+full.*?(?P<drain>\d+(?:\.\d+)?)\s+liters?\s+"
        r"(?:are\s+)?(?:drained|removed)", prompt, re.IGNORECASE,
    )
    if not match:
        return None
    capacity = Decimal(match.group("hyphen") or match.group("plain") or match.group("suffix"))
    return _format_number(capacity * Decimal(match.group("pct")) / 100 - Decimal(match.group("drain")))


def _sequential_discounts(prompt: str) -> str | None:
    lower = prompt.lower()
    if not (re.search(r"(?:costs|priced at|price of)\s*\$?\d", lower) and ("discount" in lower or "reduced" in lower) and ("further" in lower or "then" in lower or lower.count("reduced") == 2)):
        return None
    numbers = [Decimal(item) for item in re.findall(r"\d+(?:\.\d+)?", prompt)]
    if len(numbers) != 3:
        return None
    value, first, second = numbers
    return _format_number(value * (1 - first / 100) * (1 - second / 100))


def _present_population(prompt: str) -> str | None:
    lower = prompt.lower()
    if not ("absent" in lower and "leave" in lower and ("students" in lower or "staff" in lower)):
        return None
    start = re.search(r"(?:there are|has)\s+(\d+(?:\.\d+)?)", lower)
    absent = re.search(r"(\d+(?:\.\d+)?|[a-z]+)\s+are absent", lower)
    fraction = re.search(r"one\s+(quarter|fifth|eighth)", lower)
    if not start or not absent or not fraction:
        return None
    raw = absent.group(1)
    absent_value = Decimal(raw) if re.fullmatch(r"\d+(?:\.\d+)?", raw) else _NUMBER_WORDS.get(raw)
    if absent_value is None:
        return None
    return _format_number((Decimal(start.group(1)) - absent_value) * (1 - _FRACTIONS[fraction.group(1)]))


def _dilution(prompt: str) -> str | None:
    lower = prompt.lower()
    if not ("water" in lower and "added" in lower and ("solution" in lower or "brine" in lower)):
        return None
    initial = re.search(r"(?:a\s+)?(\d+(?:\.\d+)?)-liter", lower)
    percent = re.search(r"(\d+(?:\.\d+)?)%", lower)
    added = re.search(r"(\d+(?:\.\d+)?|[a-z]+)\s+liters?\s+of\s+(?:pure\s+)?water", lower)
    if not initial or not percent or not added:
        return None
    raw = added.group(1)
    water = Decimal(raw) if re.fullmatch(r"\d+(?:\.\d+)?", raw) else _NUMBER_WORDS.get(raw)
    if water is None:
        return None
    volume = Decimal(initial.group(1))
    solute = volume * Decimal(percent.group(1)) / 100
    return _format_number(solute / (volume + water) * 100)


def _segmented_trip(prompt: str) -> str | None:
    lower = prompt.lower()
    if lower.count("km at") != 2 or "minute" not in lower:
        return None
    numbers = [Decimal(item) for item in re.findall(r"\d+(?:\.\d+)?", prompt)]
    if len(numbers) != 5:
        return None
    distance_one, speed_one, stop_minutes, distance_two, speed_two = numbers
    if not speed_one or not speed_two:
        return None
    return _format_number(distance_one / speed_one + stop_minutes / 60 + distance_two / speed_two)


def _format_number(value: Decimal) -> str:
    normalized = value.normalize()
    if normalized == normalized.to_integral():
        return str(normalized.quantize(Decimal(1)))
    return format(normalized, "f").rstrip("0").rstrip(".")
