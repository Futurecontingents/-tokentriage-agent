from __future__ import annotations

import ast
import re
from decimal import Decimal

from tokentriage.local_solvers.math_solver import format_number, safe_eval
from tokentriage.schemas import CandidateAnswer, Task


def try_code(task: Task) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if not any(word in lower for word in ("python", "code", "debug", "traceback", "syntax", "output", "print(")):
        return None

    code = extract_code(task.prompt)
    if not code:
        return None

    syntax = syntax_error_answer(code)
    if syntax:
        return CandidateAnswer(
            answer=syntax,
            confidence=0.94,
            source="deterministic_code",
            rationale="simple syntax error pattern",
            metadata={"code_kind": "syntax_error"},
        )

    output = simple_print_output(code)
    if output is not None:
        return CandidateAnswer(
            answer=output,
            confidence=0.94,
            source="deterministic_code",
            rationale="simple print output evaluated safely",
            metadata={"code_kind": "python_output"},
        )

    return None


def extract_code(prompt: str) -> str:
    fenced = re.search(r"```(?:python)?\s*(.*?)```", prompt, flags=re.IGNORECASE | re.DOTALL)
    if fenced:
        return fenced.group(1).strip()
    if ":" in prompt:
        return prompt.rsplit(":", 1)[1].strip()
    return prompt.strip()


def syntax_error_answer(code: str) -> str:
    if code.count("(") > code.count(")") or code.count("[") > code.count("]") or code.count("{") > code.count("}"):
        return "SyntaxError: unclosed bracket"
    for line in code.splitlines():
        stripped = line.strip()
        if re.match(r"^(if|for|while|def|class)\b", stripped) and not stripped.endswith(":"):
            return "SyntaxError: missing colon"
    try:
        ast.parse(code)
    except SyntaxError as exc:
        if "unmatched" in str(exc).lower() or "never closed" in str(exc).lower():
            return "SyntaxError: unclosed bracket"
        return "SyntaxError: invalid syntax"
    return ""


def simple_print_output(code: str) -> str | None:
    match = re.fullmatch(r"\s*print\((?P<expr>[-+*/().\d\s]+)\)\s*", code, flags=re.DOTALL)
    if not match:
        return None
    try:
        value = safe_eval(match.group("expr"))
    except Exception:  # noqa: BLE001 - candidate solver should fail softly
        return None
    return format_number(Decimal(str(value)))
