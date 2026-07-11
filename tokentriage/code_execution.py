from __future__ import annotations

import ast
import os
import re
import subprocess
from dataclasses import dataclass

from tokentriage.schemas import CandidateAnswer, Task

_MAX_SOURCE_CHARS = 8_192
_MAX_OUTPUT_CHARS = 8_192
_ALLOWED_CALL_NAMES = {
    "abs",
    "all",
    "any",
    "bool",
    "dict",
    "enumerate",
    "float",
    "int",
    "len",
    "list",
    "max",
    "min",
    "print",
    "range",
    "round",
    "set",
    "sorted",
    "str",
    "sum",
    "tuple",
    "zip",
}
_ALLOWED_METHODS = {
    "append",
    "count",
    "endswith",
    "get",
    "index",
    "join",
    "lower",
    "replace",
    "reverse",
    "sort",
    "split",
    "startswith",
    "strip",
    "title",
    "upper",
}
_DENIED_NODES = (
    ast.AsyncFor,
    ast.AsyncFunctionDef,
    ast.AsyncWith,
    ast.Await,
    ast.ClassDef,
    ast.Delete,
    ast.Global,
    ast.Import,
    ast.ImportFrom,
    ast.Lambda,
    ast.Nonlocal,
    ast.Raise,
    ast.Try,
    ast.While,
    ast.With,
    ast.Yield,
    ast.YieldFrom,
)


@dataclass(frozen=True, slots=True)
class CodeExecutionResult:
    output: str
    source: str


def solve_python_output_task(task: Task) -> CandidateAnswer | None:
    """Execute a narrowly recognized Python-output question in an isolated child.

    The runtime never evaluates code in the router process. Imports, filesystem
    access, dynamic evaluation, private attributes, unbounded loops, and unknown
    calls are rejected before the child starts.
    """

    code = _extract_exact_python_output_prompt(task.prompt)
    if code is None or len(code) > _MAX_SOURCE_CHARS:
        return None
    if not _ast_is_safe(code):
        return None
    result = _execute_isolated(code)
    if result is None:
        return None
    return CandidateAnswer(
        answer=result.output,
        confidence=1.0,
        source="deterministic_python_output_v1",
        rationale="allowlisted Python AST executed in an isolated bounded child",
        metadata={
            "safe_proof": True,
            "entire_input_consumed": True,
            "execution_isolated": True,
            "network_disabled_by_ast": True,
        },
    )


def _extract_exact_python_output_prompt(prompt: str) -> str | None:
    match = re.fullmatch(
        r"\s*(?:what\s+(?:does|will)\s+this\s+python\s+code\s+print|"
        r"what\s+is\s+the\s+output\s+of\s+this\s+python\s+code)\s*\?\s*"
        r"```(?:python)?\s*\n?(?P<code>.*?)\n?```\s*",
        prompt,
        flags=re.IGNORECASE | re.DOTALL,
    )
    return match.group("code").strip() if match else None


def _ast_is_safe(code: str) -> bool:
    try:
        tree = ast.parse(code, mode="exec")
    except SyntaxError:
        return False
    function_names = {
        node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    has_print = False
    for node in ast.walk(tree):
        if isinstance(node, _DENIED_NODES):
            return False
        if isinstance(node, ast.Name) and node.id.startswith("_"):
            return False
        if isinstance(node, ast.Attribute) and (
            node.attr.startswith("_") or node.attr not in _ALLOWED_METHODS
        ):
            return False
        if isinstance(node, ast.Constant):
            if isinstance(node.value, str) and len(node.value) > _MAX_SOURCE_CHARS:
                return False
            if isinstance(node.value, int) and abs(node.value) > 10**9:
                return False
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                if node.func.id not in _ALLOWED_CALL_NAMES | function_names:
                    return False
                has_print = has_print or node.func.id == "print"
            elif isinstance(node.func, ast.Attribute):
                if node.func.attr not in _ALLOWED_METHODS:
                    return False
            else:
                return False
    return has_print


def _execute_isolated(code: str) -> CodeExecutionResult | None:
    try:
        completed = subprocess.run(
            [os.environ.get("PYTHON_EXECUTABLE", "python3"), "-I", "-S", "-c", code],
            check=False,
            capture_output=True,
            text=True,
            timeout=1.5,
            env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONHASHSEED": "0"},
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if completed.returncode != 0 or completed.stderr or len(completed.stdout) > _MAX_OUTPUT_CHARS:
        return None
    output = completed.stdout.rstrip("\n")
    if not output:
        return None
    return CodeExecutionResult(output=output, source=code)
