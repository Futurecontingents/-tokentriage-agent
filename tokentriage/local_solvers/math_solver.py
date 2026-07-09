from __future__ import annotations

import ast
import operator as op
import re
from decimal import Decimal, InvalidOperation
from typing import Any

from tokentriage.schemas import CandidateAnswer, Task

ALLOWED_OPERATORS: dict[type[ast.AST], Any] = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}

WORD_OPERATORS = {
    " plus ": " + ",
    " minus ": " - ",
    " times ": " * ",
    " multiplied by ": " * ",
    " divided by ": " / ",
}


def try_math(task: Task) -> CandidateAnswer | None:
    for handler in (try_percentage, try_same_unit_arithmetic, try_word_problem):
        candidate = handler(task.prompt)
        if candidate:
            return candidate

    if is_relative_or_percent_word_problem(task.prompt.lower()):
        return None

    expression = extract_expression(task.prompt)
    if not expression:
        return None
    try:
        value = safe_eval(expression)
    except Exception as exc:  # noqa: BLE001 - candidate solver should fail softly
        return CandidateAnswer(
            answer=None,
            confidence=0.0,
            source="deterministic_math",
            rationale=f"math_parse_failed: {type(exc).__name__}",
            metadata={"expression": expression},
        )

    answer = format_number(value)
    return CandidateAnswer(
        answer=answer,
        confidence=0.98,
        source="deterministic_math",
        rationale="safe arithmetic expression evaluated",
        metadata={"expression": expression},
    )


def try_percentage(prompt: str) -> CandidateAnswer | None:
    lower = prompt.lower()

    percent_of = re.search(
        r"(?P<percent>-?\d+(?:\.\d+)?)\s*%\s+of\s+(?P<base>-?\d+(?:\.\d+)?)",
        lower,
    )
    if percent_of:
        percent = Decimal(percent_of.group("percent"))
        base = Decimal(percent_of.group("base"))
        return math_candidate(
            format_number((percent / Decimal(100)) * base),
            "percentage of value",
            {"operation": "percent_of"},
        )

    changed_by_percent = re.search(
        r"(?P<base>-?\d+(?:\.\d+)?)\s+"
        r"(?P<direction>increased|increase|decreased|decrease|reduced|reduce)\s+by\s+"
        r"(?P<percent>-?\d+(?:\.\d+)?)\s*%",
        lower,
    )
    if changed_by_percent:
        base = Decimal(changed_by_percent.group("base"))
        percent = Decimal(changed_by_percent.group("percent")) / Decimal(100)
        direction = changed_by_percent.group("direction")
        value = base * (Decimal(1) - percent if direction.startswith(("decrease", "reduce")) else Decimal(1) + percent)
        return math_candidate(
            format_number(value),
            "percentage change",
            {"operation": "percentage_change"},
        )

    percent_relation = re.search(
        r"(?P<part>-?\d+(?:\.\d+)?)\s+is\s+what\s+percent\s+of\s+(?P<whole>-?\d+(?:\.\d+)?)",
        lower,
    )
    if percent_relation:
        part = Decimal(percent_relation.group("part"))
        whole = Decimal(percent_relation.group("whole"))
        if whole == 0:
            return None
        return math_candidate(
            f"{format_number((part / whole) * Decimal(100))}%",
            "percent relation",
            {"operation": "percent_relation", "unit": "%"},
        )

    return None


def try_same_unit_arithmetic(prompt: str) -> CandidateAnswer | None:
    match = re.search(
        r"(?P<left>-?\d+(?:\.\d+)?)\s*(?P<unit>[a-zA-Z]+)\s*"
        r"(?P<operator>\+|-|plus|minus)\s*"
        r"(?P<right>-?\d+(?:\.\d+)?)\s*(?P=unit)\b",
        prompt,
        flags=re.IGNORECASE,
    )
    if not match:
        return None

    left = Decimal(match.group("left"))
    right = Decimal(match.group("right"))
    operator = match.group("operator").lower()
    value = left - right if operator in {"-", "minus"} else left + right
    unit = match.group("unit")
    return math_candidate(
        f"{format_number(value)} {unit}",
        "same-unit arithmetic",
        {"operation": "same_unit_arithmetic", "unit": unit},
    )


def try_word_problem(prompt: str) -> CandidateAnswer | None:
    lower = prompt.lower()
    numbers = [Decimal(match) for match in re.findall(r"-?\d+(?:\.\d+)?", lower)]
    if len(numbers) < 2:
        return None
    if is_relative_or_percent_word_problem(lower):
        return None

    unit = first_unit_after_number(lower)
    addition_words = ("buy", "buys", "get", "gets", "add", "adds", "more", "receive", "receives", "gain", "gains")
    subtraction_words = ("give away", "gives away", "lost", "lose", "loses", "remove", "removes", "sold", "spend", "spends")

    if any(word in lower for word in addition_words) and any(word in lower for word in ("have", "has", "start", "starts", "there are")):
        answer = numbers[0] + numbers[1]
    elif any(word in lower for word in subtraction_words):
        answer = numbers[0] - numbers[1]
    else:
        return None

    formatted = format_number(answer)
    if unit:
        formatted = f"{formatted} {unit}"
    return math_candidate(
        formatted,
        "simple word problem",
        {"operation": "word_problem", "unit": unit or ""},
    )


def is_relative_or_percent_word_problem(lower: str) -> bool:
    risky_terms = ("%", "percent", "discount", "twice", "half", "more than", "less than")
    return any(term in lower for term in risky_terms)


def first_unit_after_number(text: str) -> str:
    match = re.search(r"-?\d+(?:\.\d+)?\s+([a-zA-Z]+)", text)
    if not match:
        return ""
    unit = match.group(1).strip(".,?!:;")
    if unit in {"and", "then", "more", "less", "percent"}:
        return ""
    return unit


def math_candidate(answer: str, rationale: str, metadata: dict[str, str]) -> CandidateAnswer:
    return CandidateAnswer(
        answer=answer,
        confidence=0.97,
        source="deterministic_math",
        rationale=rationale,
        metadata=metadata,
    )


def extract_expression(prompt: str) -> str | None:
    normalized = f" {prompt.lower()} "
    for word, symbol in WORD_OPERATORS.items():
        normalized = normalized.replace(word, symbol)
    normalized = normalized.replace("×", "*").replace("÷", "/")
    normalized = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"(\1/100)", normalized)

    candidates = re.findall(r"[-+*/().\d\s]+", normalized)
    candidates = [" ".join(c.split()) for c in candidates]
    candidates = [c for c in candidates if re.search(r"\d", c) and re.search(r"[+\-*/]", c)]
    if not candidates:
        return None

    # Prefer the longest expression-like span.
    expression = max(candidates, key=len).strip()
    expression = expression.strip(" .,:;?!")
    if expression.startswith(('+', '*', '/', ')')):
        expression = expression[1:].strip()
    return expression or None


def safe_eval(expression: str) -> float | int:
    node = ast.parse(expression, mode="eval").body
    return _eval_node(node)


def _eval_node(node: ast.AST) -> float | int:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp):
        operator = ALLOWED_OPERATORS.get(type(node.op))
        if operator is None:
            raise ValueError(f"operator not allowed: {type(node.op).__name__}")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        return operator(left, right)
    if isinstance(node, ast.UnaryOp):
        operator = ALLOWED_OPERATORS.get(type(node.op))
        if operator is None:
            raise ValueError(f"operator not allowed: {type(node.op).__name__}")
        return operator(_eval_node(node.operand))
    raise ValueError(f"node not allowed: {type(node).__name__}")


def format_number(value: float | int | Decimal) -> str:
    try:
        decimal = Decimal(str(value)).normalize()
    except InvalidOperation:
        return str(value)
    if decimal == decimal.to_integral():
        return str(decimal.quantize(Decimal(1)))
    return format(decimal, "f").rstrip("0").rstrip(".")
