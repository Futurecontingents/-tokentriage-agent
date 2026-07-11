from __future__ import annotations

import json
import re

from tokentriage.answer_contract import AnswerContract
from tokentriage.local_solvers.code_solver import simple_print_output, try_code
from tokentriage.local_solvers.factual_solver import try_factual
from tokentriage.local_solvers.formatting import try_formatting
from tokentriage.local_solvers.logic_solver import try_logic
from tokentriage.local_solvers.math_solver import try_math
from tokentriage.local_solvers.ner_solver import try_ner
from tokentriage.local_solvers.sentiment_solver import try_sentiment
from tokentriage.local_solvers.summarizer import try_summarize
from tokentriage.quantity_solver import solve_quantity_task
from tokentriage.schemas import CandidateAnswer, Task

SOLVER_BY_TYPE = {
    "math": try_math,
    "logic": try_logic,
    "code_debug": try_code,
    "code_generation": try_code,
    "sentiment": try_sentiment,
    "ner": try_ner,
    "summarization": try_summarize,
    "formatting": try_formatting,
    "factual_qa": try_factual,
}

GENERIC_SOLVERS = (
    try_math,
    try_formatting,
    try_sentiment,
    try_ner,
    try_summarize,
    try_code,
    try_factual,
    try_logic,
)


def solve_deterministic(task: Task) -> CandidateAnswer | None:
    preferred = SOLVER_BY_TYPE.get(task.task_type)
    if preferred:
        answer = preferred(task)
        if answer and answer.has_answer:
            return answer

    for solver in GENERIC_SOLVERS:
        if solver is preferred:
            continue
        answer = solver(task)
        if answer and answer.has_answer and answer.confidence >= 0.85:
            return answer
    return None


def solve_safe_deterministic(task: Task, contract: AnswerContract) -> CandidateAnswer | None:
    """Return only candidates accompanied by a proof-like acceptance condition.

    This is deliberately narrower than the legacy deterministic solver set: it
    never guesses word problems, facts, sentiment, NER spans, logic, summaries,
    or generated code.
    """
    candidate = solve_quantity_task(task) if contract.kind == "numeric" else None
    if candidate and re.fullmatch(r"-?\d+(?:\.\d+)?", str(candidate.answer)):
        return candidate
    candidate = _pure_arithmetic(task, contract)
    if candidate:
        return candidate
    candidate = _literal_case_transform(task, contract)
    if candidate:
        return candidate
    candidate = _supplied_json(task, contract)
    if candidate:
        return candidate
    candidate = _explicit_email_or_url(task, contract)
    if candidate:
        return candidate
    candidate = _pure_print_expression(task, contract)
    if candidate:
        return candidate
    return None


def _safe_candidate(
    answer: object, source: str, rationale: str, **metadata: object
) -> CandidateAnswer:
    return CandidateAnswer(
        answer=answer,
        confidence=1.0,
        source=source,
        rationale=rationale,
        metadata={"safe_proof": True, "entire_input_consumed": True, **metadata},
    )


def _pure_arithmetic(task: Task, contract: AnswerContract) -> CandidateAnswer | None:
    if contract.kind != "numeric":
        return None
    match = re.fullmatch(
        r"\s*(?:what is|calculate|compute|evaluate)\s+([0-9+\-*/().\s]+)\??\s*",
        task.prompt,
        flags=re.IGNORECASE,
    )
    if not match:
        return None
    from tokentriage.local_solvers.math_solver import format_number, safe_eval

    expression = match.group(1).strip()
    try:
        return _safe_candidate(
            format_number(safe_eval(expression)),
            "deterministic_safe_arithmetic",
            "full pure arithmetic expression",
            expression=expression,
        )
    except (ArithmeticError, SyntaxError, ValueError, TypeError):
        return None


def _literal_case_transform(task: Task, contract: AnswerContract) -> CandidateAnswer | None:
    if contract.kind not in {"scalar_string", "unknown"}:
        return None
    match = re.fullmatch(
        r"\s*convert\s+to\s+(uppercase|lowercase|title case)\s*:\s*(.+?)\s*",
        task.prompt,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not match:
        return None
    operation, text = match.groups()
    answer = (
        text.upper()
        if operation.lower() == "uppercase"
        else text.lower()
        if operation.lower() == "lowercase"
        else text.title()
    )
    return _safe_candidate(
        answer,
        "deterministic_safe_case",
        "literal source span case transformation",
        transform=operation.lower(),
    )


def _supplied_json(task: Task, contract: AnswerContract) -> CandidateAnswer | None:
    match = re.fullmatch(
        r"\s*(?:return|output|normalize)\s+(?:this\s+)?json\s*:\s*(\{.*\}|\[.*\])\s*",
        task.prompt,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not match:
        return None
    try:
        payload = json.loads(match.group(1))
    except json.JSONDecodeError:
        return None
    if contract.kind == "json_object" and not isinstance(payload, dict):
        return None
    if contract.kind in {"json_array", "ordered_list", "list_of_strings"} and not isinstance(
        payload, list
    ):
        return None
    return _safe_candidate(
        payload, "deterministic_safe_json", "complete supplied JSON parsed without transformation"
    )


def _explicit_email_or_url(task: Task, contract: AnswerContract) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if contract.kind not in {"scalar_string", "unknown", "list_of_strings"}:
        return None
    if "extract" not in lower or not ("email" in lower or "url" in lower):
        return None
    pattern = r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b" if "email" in lower else r"https?://[^\s)>,]+"
    matches = re.findall(pattern, task.prompt)
    if len(matches) != 1:
        return None
    answer: object = matches if contract.kind == "list_of_strings" else matches[0]
    return _safe_candidate(
        answer, "deterministic_safe_regex", "one explicitly requested source-grounded regex match"
    )


def _pure_print_expression(task: Task, contract: AnswerContract) -> CandidateAnswer | None:
    if (
        contract.kind not in {"numeric", "scalar_string", "unknown"}
        or "output" not in task.prompt.lower()
    ):
        return None
    match = re.search(
        r"```(?:python)?\s*(print\([-+*/().\d\s]+\))\s*```",
        task.prompt,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not match:
        return None
    answer = simple_print_output(match.group(1))
    if answer is None:
        return None
    return _safe_candidate(
        answer, "deterministic_safe_print", "safe full print arithmetic evaluation"
    )
