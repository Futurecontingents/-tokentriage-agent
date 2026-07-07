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


def format_number(value: float | int) -> str:
    try:
        decimal = Decimal(str(value)).normalize()
    except InvalidOperation:
        return str(value)
    if decimal == decimal.to_integral():
        return str(decimal.quantize(Decimal(1)))
    return format(decimal, "f").rstrip("0").rstrip(".")
