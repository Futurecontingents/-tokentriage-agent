from __future__ import annotations

import ast
import json
import math
import re
from dataclasses import dataclass
from typing import Any

from tokentriage.response_parser import parse_response
from tokentriage.schemas import Task

A2_PROMPT_VERSION = "a2-production-v9"
A2_SYSTEM_PROMPT = (
    "Parse and solve the complete request. Return JSON only with task_type, obligations, "
    "output_contract, calculation_steps, and final_answer. Keep the graph compact and never restate "
    "these instructions. obligations is a short list covering every requested detail, constraint, "
    "and distinct source theme; output_contract is a short phrase. final_answer is the exact, "
    "concise, complete user-facing answer and must satisfy each obligation, using exact source "
    "evidence in reasons and extractions. Unless the user requests more, final_answer is at most "
    "120 words. Only for summarization tasks, preserve source benefits, "
    "problems, and responses. For arithmetic, calculation_steps has one {label, expression, unit} per requested "
    "final numeric result; expressions are self-contained using only numeric literals, +, -, *, /, "
    "and parentheses. Otherwise it is empty. Encode requested JSON or code as a compact string."
)


@dataclass(frozen=True, slots=True)
class A2RenderedAnswer:
    answer: str
    graph: dict[str, Any] | list[Any] | None
    parse_method: str
    render_mode: str
    execution: dict[str, Any] | None = None


def build_a2_messages(task: Task) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": A2_SYSTEM_PROMPT},
        {"role": "user", "content": task.prompt},
    ]


def render_a2_response(content: str, task: Task | None = None) -> A2RenderedAnswer:
    raw = str(content or "").strip()
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        parsed = parse_response(raw)
        return A2RenderedAnswer(
            answer=_nonempty_text(parsed.answer, raw),
            graph=None,
            parse_method=parsed.parse_method,
            render_mode="legacy_response",
        )

    if isinstance(payload, dict):
        if "final_answer" in payload:
            answer = _nonempty_text(payload.get("final_answer"), raw)
            executed, execution = _execute_calculation_steps(payload, answer, task)
            return A2RenderedAnswer(
                answer=executed,
                graph=payload,
                parse_method="a2_graph",
                render_mode=(
                    "calculation_corrected"
                    if execution and execution.get("corrected")
                    else "wrapped_final_answer"
                ),
                execution=execution,
            )
        if set(payload) == {"answer"}:
            return A2RenderedAnswer(
                answer=_nonempty_text(payload.get("answer"), raw),
                graph=payload,
                parse_method="a2_answer_wrapper",
                render_mode="answer_wrapper",
            )
        # Some models obey the user's requested JSON contract directly instead of
        # wrapping it. Rendering that object is the correct deterministic behavior.
        return A2RenderedAnswer(
            answer=_compact_json(payload),
            graph=payload,
            parse_method="a2_direct_json",
            render_mode="direct_json_object",
        )

    if isinstance(payload, list):
        return A2RenderedAnswer(
            answer=_compact_json(payload),
            graph=payload,
            parse_method="a2_direct_json",
            render_mode="direct_json_array",
        )

    return A2RenderedAnswer(
        answer=_nonempty_text(payload, raw),
        graph=None,
        parse_method="a2_json_scalar",
        render_mode="json_scalar",
    )


def _nonempty_text(value: Any, raw: str) -> str:
    if isinstance(value, (dict, list)):
        text = _compact_json(value)
    elif value is None:
        text = ""
    else:
        text = str(value).strip()
    if text:
        return text
    if raw:
        return raw
    return "Unable to produce a valid answer."


def _compact_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def _execute_calculation_steps(
    graph: dict[str, Any], answer: str, task: Task | None
) -> tuple[str, dict[str, Any] | None]:
    raw_steps = graph.get("calculation_steps")
    if not isinstance(raw_steps, list) or not raw_steps:
        return answer, None
    results: list[dict[str, Any]] = []
    try:
        for raw_step in raw_steps:
            if not isinstance(raw_step, dict):
                raise ValueError("calculation step is not an object")
            expression = str(raw_step.get("expression", "")).strip()
            value = _safe_arithmetic(expression)
            results.append(
                {
                    "label": str(raw_step.get("label", "result")).strip() or "result",
                    "expression": expression,
                    "unit": str(raw_step.get("unit", "")).strip(),
                    "value": value,
                }
            )
    except (ArithmeticError, TypeError, ValueError):
        return answer, {"status": "invalid_calculation_steps", "corrected": False}

    prompt = task.prompt.casefold() if task is not None else ""
    final_only = bool(
        re.search(
            r"\b(?:print|return|respond with|output)\s+(?:just|only)\b|"
            r"\b(?:just|only)\s+the\s+(?:result|integer|number|numeric value)\b",
            prompt,
        )
    )
    requested_results = results[-1:] if final_only else results
    if all(_answer_contains_value(answer, row["value"]) for row in requested_results):
        return answer, {
            "status": "verified",
            "corrected": False,
            "results": results,
        }
    return _render_calculation_results(requested_results), {
        "status": "corrected_mismatch",
        "corrected": True,
        "results": results,
    }


def _safe_arithmetic(expression: str) -> int | float:
    if not expression or len(expression) > 256:
        raise ValueError("invalid expression length")
    node = ast.parse(expression, mode="eval")

    def evaluate(current: ast.AST) -> float:
        if isinstance(current, ast.Expression):
            return evaluate(current.body)
        if isinstance(current, ast.Constant) and type(current.value) in {int, float}:
            return float(current.value)
        if isinstance(current, ast.UnaryOp) and isinstance(current.op, (ast.UAdd, ast.USub)):
            value = evaluate(current.operand)
            return value if isinstance(current.op, ast.UAdd) else -value
        if isinstance(current, ast.BinOp) and isinstance(
            current.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)
        ):
            left = evaluate(current.left)
            right = evaluate(current.right)
            if isinstance(current.op, ast.Add):
                return left + right
            if isinstance(current.op, ast.Sub):
                return left - right
            if isinstance(current.op, ast.Mult):
                return left * right
            if right == 0:
                raise ArithmeticError("division by zero")
            return left / right
        raise ValueError("unsupported arithmetic syntax")

    value = evaluate(node)
    if not math.isfinite(value) or abs(value) > 1e15:
        raise ArithmeticError("unsafe arithmetic result")
    rounded = round(value)
    return int(rounded) if math.isclose(value, rounded, rel_tol=0.0, abs_tol=1e-10) else value


def _answer_contains_value(answer: str, expected: int | float) -> bool:
    for token in re.findall(r"[-+]?(?:\d[\d,]*)(?:\.\d+)?", answer):
        try:
            observed = float(token.replace(",", ""))
        except ValueError:
            continue
        if math.isclose(observed, float(expected), rel_tol=1e-9, abs_tol=1e-9):
            return True
    return False


def _render_calculation_results(results: list[dict[str, Any]]) -> str:
    rendered: list[str] = []
    for row in results:
        value = _format_number(row["value"])
        unit = str(row["unit"])
        if unit.casefold() in {"dollar", "dollars", "usd", "us dollars"}:
            formatted = f"${float(row['value']):,.2f}"
        elif unit in {"$", "€", "£", "¥"}:
            formatted = f"{unit}{value}"
        else:
            formatted = f"{value} {unit}".strip()
        rendered.append(f"{row['label']}: {formatted}")
    return "; ".join(rendered)


def _format_number(value: int | float) -> str:
    if isinstance(value, int):
        return f"{value:,}"
    return f"{value:.10f}".rstrip("0").rstrip(".")
