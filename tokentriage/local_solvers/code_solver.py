from __future__ import annotations

import ast
import re
from decimal import Decimal

from tokentriage.local_solvers.math_solver import format_number, safe_eval
from tokentriage.schemas import CandidateAnswer, Task


def try_code(task: Task) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if not any(
        word in lower
        for word in (
            "python",
            "code",
            "debug",
            "traceback",
            "syntax",
            "output",
            "print(",
            "function",
            "implement",
        )
    ):
        return None

    generated = simple_python_function(task.prompt)
    if generated is not None:
        return CandidateAnswer(
            answer=generated,
            confidence=0.94,
            source="deterministic_code",
            rationale="simple Python function generated from constrained spec",
            metadata={"code_kind": "python_function_generation"},
        )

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


def simple_python_function(prompt: str) -> str | None:
    lower = " ".join(prompt.lower().split())
    if not any(word in lower for word in ("write", "generate", "implement")):
        return None
    if "python" not in lower and "function" not in lower:
        return None

    signature = extract_function_signature(prompt)
    name, params = signature if signature else ("", "")

    if not name and "square" in lower:
        name, params = "square", "x"
    if not name and "is_even" in lower:
        name, params = "is_even", "n"
    if not name and ("add" in lower or "sum" in lower):
        name, params = "add", "a, b"

    if not name:
        return None

    params = params or default_params_for(name, lower)
    expr = expression_for_function(name, params, lower)
    if not expr:
        return None

    return f"def {name}({params}):\n    return {expr}"


def extract_function_signature(prompt: str) -> tuple[str, str] | None:
    match = re.search(r"\b([a-zA-Z_]\w*)\s*\(([^)]*)\)", prompt)
    if match:
        name = match.group(1)
        params = ", ".join(param.strip() for param in match.group(2).split(",") if param.strip())
        return name, params

    named = re.search(r"(?:function|named|called)\s+([a-zA-Z_]\w*)", prompt, flags=re.IGNORECASE)
    if named:
        return named.group(1), ""
    return None


def default_params_for(name: str, lower: str) -> str:
    if name == "is_even":
        return "n"
    if name == "square":
        return "x"
    if "two" in lower or name in {"add", "sum_numbers"}:
        return "a, b"
    return "x"


def expression_for_function(name: str, params: str, lower: str) -> str:
    param_names = [param.split("=")[0].strip() for param in params.split(",") if param.strip()]
    first = param_names[0] if param_names else "x"
    second = param_names[1] if len(param_names) > 1 else "b"

    if "square" in lower or name == "square":
        return f"{first} * {first}"
    if name == "is_even" or ("even" in lower and name in {"", "is_even"}):
        return f"{first} % 2 == 0"
    if "sum" in lower or "add" in lower or name in {"add", "sum_numbers"}:
        return f"{first} + {second}"
    if "uppercase" in lower or "upper case" in lower:
        return f"{first}.upper()"
    if "lowercase" in lower or "lower case" in lower:
        return f"{first}.lower()"
    return ""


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
