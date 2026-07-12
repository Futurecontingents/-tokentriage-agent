from __future__ import annotations

import ast
import json
import math
import re
import signal
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ValidatorResult:
    passed: bool
    reasons: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


def validate_answer(answer: Any, validator: dict[str, Any]) -> ValidatorResult:
    validator_type = str(validator.get("type", "")).strip()
    if validator_type == "exact_string_normalized":
        return validate_exact_string(answer, validator)
    if validator_type == "numeric_exact":
        return validate_numeric(answer, validator, tolerance=0.0)
    if validator_type == "numeric_tolerance":
        return validate_numeric(answer, validator, tolerance=float(validator.get("tolerance", 0.0)))
    if validator_type == "label_exact":
        return validate_label(answer, validator)
    if validator_type == "json_contains":
        return validate_json_contains(answer, validator)
    if validator_type == "summary_constraints":
        return validate_summary_constraints(answer, validator)
    if validator_type == "python_function_tests":
        return validate_python_function_tests(answer, validator)
    if validator_type == "code_output_exact":
        return validate_exact_string(answer, validator)
    if validator_type == "regex_match":
        return validate_regex(answer, validator)
    if validator_type == "any_of":
        return validate_any_of(answer, validator)
    return ValidatorResult(False, [f"unknown_validator_type:{validator_type or '<missing>'}"])


def normalize_text(value: Any) -> str:
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
    text = str(value).strip().lower()
    text = text.replace("’", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"\s+", " ", text)
    return text.strip(" \t\r\n\"'`.,;:")


def validate_exact_string(answer: Any, validator: dict[str, Any]) -> ValidatorResult:
    expected = validator.get("expected", "")
    if normalize_text(answer) == normalize_text(expected):
        return ValidatorResult(True, ["exact_string_normalized"])
    return ValidatorResult(False, [f"expected:{expected!r}", f"actual:{answer!r}"])


def extract_number(value: Any) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    match = re.search(r"[-+]?\d+(?:,\d{3})*(?:\.\d+)?", str(value))
    if not match:
        return None
    try:
        return float(match.group(0).replace(",", ""))
    except ValueError:
        return None


def validate_numeric(answer: Any, validator: dict[str, Any], tolerance: float) -> ValidatorResult:
    expected = extract_number(validator.get("expected"))
    actual = extract_number(answer)
    if expected is None:
        return ValidatorResult(False, ["validator_expected_not_numeric"])
    if actual is None:
        return ValidatorResult(False, ["answer_not_numeric"])
    delta = abs(actual - expected)
    if delta <= tolerance:
        return ValidatorResult(True, ["numeric_match"], {"actual": actual, "expected": expected, "delta": delta})
    return ValidatorResult(False, ["numeric_mismatch"], {"actual": actual, "expected": expected, "delta": delta})


def validate_label(answer: Any, validator: dict[str, Any]) -> ValidatorResult:
    expected = normalize_text(validator.get("expected", ""))
    actual = normalize_text(answer)
    aliases = {normalize_text(item) for item in validator.get("aliases", [])}
    if actual == expected or actual in aliases:
        return ValidatorResult(True, ["label_exact"])
    return ValidatorResult(False, [f"expected_label:{expected}", f"actual_label:{actual}"])


def parse_json_value(value: Any) -> Any:
    if isinstance(value, (dict, list)):
        return value
    text = str(value).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"(\{.*\}|\[.*\])", text, flags=re.DOTALL)
        if match:
            return json.loads(match.group(1))
    raise ValueError("not_json")


def validate_json_contains(answer: Any, validator: dict[str, Any]) -> ValidatorResult:
    try:
        payload = parse_json_value(answer)
    except (TypeError, ValueError, json.JSONDecodeError):
        return ValidatorResult(False, ["answer_not_json"])

    required = validator.get("required", {})
    missing: list[str] = []
    if isinstance(required, dict):
        for key, expected in required.items():
            actual = value_at_path(payload, str(key))
            if not value_contains(actual, expected):
                missing.append(str(key))
    elif isinstance(required, list):
        for expected in required:
            if not value_contains(payload, expected):
                missing.append(str(expected))
    else:
        return ValidatorResult(False, ["json_required_invalid"])

    if missing:
        return ValidatorResult(False, ["json_missing_required"], {"missing": missing})
    return ValidatorResult(True, ["json_contains"])


def value_at_path(payload: Any, path: str) -> Any:
    # Prompts that request a key literally named ``record.id`` are satisfied by
    # either {"record.id": ...} or the semantically equivalent nested object.
    # Prefer the literal key before interpreting dots as traversal separators.
    if isinstance(payload, dict) and path in payload:
        return payload[path]
    current = payload
    for part in path.split("."):
        if isinstance(current, dict) and part in current:
            current = current[part]
        elif isinstance(current, list) and part.isdigit() and int(part) < len(current):
            current = current[int(part)]
        else:
            return None
    return current


def value_contains(actual: Any, expected: Any) -> bool:
    if isinstance(actual, str) or isinstance(expected, str):
        return normalize_text(actual) == normalize_text(expected) or normalize_text(expected) in normalize_text(actual)
    if isinstance(actual, list):
        return any(value_contains(item, expected) for item in actual)
    if isinstance(actual, dict):
        if isinstance(expected, dict):
            return all(key in actual and value_contains(actual[key], value) for key, value in expected.items())
        return any(value_contains(value, expected) for value in actual.values())
    return actual == expected


def validate_summary_constraints(answer: Any, validator: dict[str, Any]) -> ValidatorResult:
    text = str(answer).strip()
    normalized = normalize_text(text)
    reasons: list[str] = []
    words = re.findall(r"\b[\w'-]+\b", text)
    sentences = [item for item in re.split(r"(?<=[.!?])\s+", text) if item.strip()]

    max_words = validator.get("max_words")
    if isinstance(max_words, int) and len(words) > max_words:
        reasons.append(f"too_many_words:{len(words)}>{max_words}")

    max_sentences = validator.get("max_sentences")
    if isinstance(max_sentences, int) and len(sentences) > max_sentences:
        reasons.append(f"too_many_sentences:{len(sentences)}>{max_sentences}")

    for item in validator.get("must_include_all", []):
        if normalize_text(item) not in normalized:
            reasons.append(f"missing_required:{item}")

    any_terms = validator.get("must_include_any", [])
    if any_terms and not any(normalize_text(item) in normalized for item in any_terms):
        reasons.append("missing_any_required")

    for item in validator.get("must_not_include", []):
        if normalize_text(item) in normalized:
            reasons.append(f"forbidden:{item}")

    if reasons:
        return ValidatorResult(False, reasons, {"words": len(words), "sentences": len(sentences)})
    return ValidatorResult(True, ["summary_constraints"], {"words": len(words), "sentences": len(sentences)})


SAFE_BUILTINS: dict[str, Any] = {
    "abs": abs,
    "all": all,
    "any": any,
    "bool": bool,
    "dict": dict,
    "enumerate": enumerate,
    "float": float,
    "int": int,
    "len": len,
    "list": list,
    "max": max,
    "min": min,
    "pow": pow,
    "range": range,
    "round": round,
    "set": set,
    "sorted": sorted,
    "str": str,
    "sum": sum,
    "tuple": tuple,
    "zip": zip,
}


def validate_python_function_tests(answer: Any, validator: dict[str, Any]) -> ValidatorResult:
    code = strip_code_fences(str(answer))
    timeout_s = float(validator.get("timeout_s", 1.0))
    function_name = str(validator.get("function_name", "")).strip()
    tests = validator.get("tests", [])
    if not function_name or not isinstance(tests, list):
        return ValidatorResult(False, ["invalid_python_function_validator"])

    try:
        tree = ast.parse(code)
        unsafe_reason = unsafe_python_reason(tree)
        if unsafe_reason:
            return ValidatorResult(False, [unsafe_reason])
    except SyntaxError as exc:
        return ValidatorResult(False, ["syntax_error"], {"detail": str(exc)})

    namespace: dict[str, Any] = {"__builtins__": SAFE_BUILTINS}
    try:
        with time_limit(timeout_s):
            exec(compile(tree, "<candidate>", "exec"), namespace, namespace)
            fn = namespace.get(function_name)
            if not callable(fn):
                return ValidatorResult(False, [f"missing_function:{function_name}"])
            failures: list[str] = []
            for index, item in enumerate(tests):
                args = item.get("args", []) if isinstance(item, dict) else []
                kwargs = item.get("kwargs", {}) if isinstance(item, dict) else {}
                expected = item.get("expected") if isinstance(item, dict) else None
                actual = fn(*args, **kwargs)
                if not python_values_equal(actual, expected):
                    failures.append(f"case_{index}:expected={expected!r}:actual={actual!r}")
            if failures:
                return ValidatorResult(False, ["python_tests_failed", *failures])
    except TimeoutError:
        return ValidatorResult(False, ["python_tests_timeout"])
    except Exception as exc:  # noqa: BLE001 - validator must report failures, not crash eval
        return ValidatorResult(False, ["python_tests_exception"], {"error_type": type(exc).__name__})
    return ValidatorResult(True, ["python_function_tests"])


def strip_code_fences(text: str) -> str:
    match = re.search(r"```(?:python)?\s*(.*?)```", text, flags=re.IGNORECASE | re.DOTALL)
    return match.group(1).strip() if match else text.strip()


def unsafe_python_reason(tree: ast.AST) -> str:
    blocked_names = {"open", "input", "eval", "exec", "compile", "__import__", "globals", "locals"}
    blocked_modules = {"os", "sys", "socket", "subprocess", "pathlib", "shutil", "requests"}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            return "python_import_blocked"
        if isinstance(node, ast.Name) and node.id in blocked_names:
            return f"python_name_blocked:{node.id}"
        if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            return "python_dunder_blocked"
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            root = node.func.value
            if isinstance(root, ast.Name) and root.id in blocked_modules:
                return f"python_module_blocked:{root.id}"
    return ""


def python_values_equal(actual: Any, expected: Any) -> bool:
    if isinstance(actual, float) or isinstance(expected, float):
        try:
            return math.isclose(float(actual), float(expected), rel_tol=1e-9, abs_tol=1e-9)
        except (TypeError, ValueError):
            return False
    return actual == expected


class time_limit:
    def __init__(self, seconds: float) -> None:
        self.seconds = max(0.001, seconds)
        self.previous: Any = None

    def __enter__(self) -> None:
        self.previous = signal.getsignal(signal.SIGALRM)
        signal.signal(signal.SIGALRM, self._handle_timeout)
        signal.setitimer(signal.ITIMER_REAL, self.seconds)

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, self.previous)

    @staticmethod
    def _handle_timeout(signum: int, frame: Any) -> None:
        raise TimeoutError("validator timed out")


def validate_regex(answer: Any, validator: dict[str, Any]) -> ValidatorResult:
    pattern = str(validator.get("pattern", ""))
    flags = re.IGNORECASE if validator.get("ignore_case", True) else 0
    if re.search(pattern, str(answer), flags=flags):
        return ValidatorResult(True, ["regex_match"])
    return ValidatorResult(False, ["regex_no_match"], {"pattern": pattern})


def validate_any_of(answer: Any, validator: dict[str, Any]) -> ValidatorResult:
    validators = validator.get("validators", [])
    if not isinstance(validators, list) or not validators:
        return ValidatorResult(False, ["any_of_empty"])
    failures: list[str] = []
    for nested in validators:
        if not isinstance(nested, dict):
            failures.append("invalid_nested_validator")
            continue
        result = validate_answer(answer, nested)
        if result.passed:
            return ValidatorResult(True, ["any_of", *result.reasons], result.metadata)
        failures.extend(result.reasons)
    return ValidatorResult(False, ["any_of_failed", *failures[:6]])
