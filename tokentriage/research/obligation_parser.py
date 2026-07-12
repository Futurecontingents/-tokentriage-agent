from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from tokentriage.research.request_graph import (
    Clause,
    ConstraintNode,
    CoreferenceLink,
    Entity,
    EvidenceSpan,
    GoalNode,
    NumberNode,
    OperationNode,
    OutputRequirement,
    RequestGraph,
    SpanAssignment,
    sha256_text,
)
from tokentriage.research.whole_request import WholeRequestReport, verify_whole_request

_CARDINALS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20,
}
_ORDINALS = {
    "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5,
    "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10,
}
_NUMBER = r"(?:[+-]?\d+(?:\.\d+)?|" + "|".join(_CARDINALS) + r")"
_DIRECT_SUM = re.compile(
    rf"\A\s*(?P<goal>what\s+is\s+the\s+sum\s+of\s+(?P<a>{_NUMBER})\s+and\s+(?P<b>{_NUMBER})\s*\?)\s*(?P<format>(?:return|answer|output)\s+[^\n.?!]+[.?!]?)?\s*\Z",
    re.I,
)
_DIRECT_EXPR = re.compile(
    rf"\A\s*(?P<goal>what\s+is\s+(?P<a>{_NUMBER})\s*(?P<op>[+\-*/])\s*(?P<b>{_NUMBER})\s*\?)\s*(?P<format>(?:return|answer|output)\s+[^\n.?!]+[.?!]?)?\s*\Z",
    re.I,
)
_STATE_CHANGE = re.compile(
    rf"\A\s*(?P<distractor>.+?)(?:,\s*)?(?P<prohibition>but\s+do\s+not\s+answer\s+(?P<reference>that))\.\s*"
    rf"(?P<given>the\s+(?P<ordinal>{'|'.join(_ORDINALS)})\s+(?P<entity_type>person)\s+owned\s+(?P<start>{_NUMBER})\s+(?P<object>[A-Za-z][\w-]*))\s+"
    rf"(?P<change>and\s+later\s+(?P<verb>bought|received|gained)\s+(?P<delta>{_NUMBER})\s+more)\.\s*"
    rf"(?P<goal>how\s+many\s+(?P<goal_object>[A-Za-z][\w-]*)\s+does\s+the\s+(?P<goal_ordinal>{'|'.join(_ORDINALS)})\s+(?P<goal_entity_type>person)\s+have\s+now\?)\s*\Z",
    re.I | re.S,
)


@dataclass(frozen=True, slots=True)
class LocalSolveResult:
    accepted: bool
    answer: str
    route: str
    reason: str
    graph: RequestGraph
    verification: WholeRequestReport


def _span(prompt: str, match: re.Match[str], group: str) -> EvidenceSpan:
    start, end = match.span(group)
    return EvidenceSpan.from_prompt(prompt, start, end)


def _value(text: str) -> Decimal:
    lowered = text.casefold()
    if lowered in _CARDINALS:
        return Decimal(_CARDINALS[lowered])
    return Decimal(text)


def _format_number(value: Decimal) -> str:
    if value == value.to_integral_value():
        return str(int(value))
    return format(value.normalize(), "f")


def _assignments(clauses: tuple[Clause, ...]) -> tuple[SpanAssignment, ...]:
    return tuple(
        SpanAssignment(
            id=f"span-accounting-{index}",
            role=clause.role,
            target_id=clause.id,
            evidence_spans=clause.evidence_spans,
        )
        for index, clause in enumerate(clauses, start=1)
    )


def _direct_graph(prompt: str, match: re.Match[str], operation: str) -> RequestGraph:
    goal_span = _span(prompt, match, "goal")
    a_span = _span(prompt, match, "a")
    b_span = _span(prompt, match, "b")
    clauses = [Clause("clause-goal", "primary_goal", "arithmetic", (goal_span,))]
    format_nodes: tuple[ConstraintNode, ...] = ()
    if match.groupdict().get("format"):
        format_span = _span(prompt, match, "format")
        clauses.append(Clause("clause-format", "format_requirement", "formatting", (format_span,)))
        format_nodes = (
            ConstraintNode("format-1", "format", "atomic_answer", ("output-1",), "required", (format_span,)),
        )
    number_a = NumberNode("number-1", _format_number(_value(match.group("a"))), match.group("a"), "operand", (a_span,))
    number_b = NumberNode("number-2", _format_number(_value(match.group("b"))), match.group("b"), "operand", (b_span,))
    op = OperationNode("operation-1", operation, (number_a.id, number_b.id), "goal-1", (goal_span,))
    goal = GoalNode("goal-1", "compute_exact_value", True, (op.id,), (), (goal_span,))
    output = OutputRequirement("output-1", goal.id, "atomic", "integer", None, None, "forbidden", (), (goal_span,))
    return RequestGraph(
        schema_version=1,
        prompt=prompt,
        prompt_sha256=sha256_text(prompt),
        clauses=tuple(clauses),
        numbers=(number_a, number_b),
        operations=(op,),
        primary_goals=(goal,),
        required_outputs=(output,),
        format_constraints=format_nodes,
        span_accounting=_assignments(tuple(clauses)),
        support_metadata={"parser": "obligation_led_local_v1", "formalizable_domain": "direct_arithmetic"},
    )


def _state_change_graph(prompt: str, match: re.Match[str]) -> RequestGraph:
    spans = {name: _span(prompt, match, name) for name in match.groupdict() if match.group(name) is not None}
    object_name = match.group("object").casefold().removesuffix("s")
    goal_object = match.group("goal_object").casefold().removesuffix("s")
    entity_surface = f"{match.group('ordinal').casefold()} {match.group('entity_type').casefold()}"
    goal_entity_surface = f"{match.group('goal_ordinal').casefold()} {match.group('goal_entity_type').casefold()}"
    residual: list[str] = []
    if object_name != goal_object:
        residual.append("goal_object_does_not_match_state_object")
    if entity_surface != goal_entity_surface:
        residual.append("goal_entity_does_not_match_state_entity")
    entity = Entity("entity-1", (entity_surface, goal_entity_surface), "person", (spans["ordinal"], spans["goal_ordinal"]))
    clauses = (
        Clause("clause-distractor", "distractor_question", "factual_lookup", (spans["distractor"],)),
        Clause("clause-prohibition", "prohibition", "instruction", (spans["prohibition"],), ("clause-distractor",)),
        Clause("clause-given", "given", "arithmetic_word_problem", (spans["given"],)),
        Clause("clause-change", "state_change", "arithmetic_word_problem", (spans["change"],)),
        Clause("clause-goal", "primary_goal", "arithmetic_word_problem", (spans["goal"],)),
    )
    start_node = NumberNode(
        "number-start", _format_number(_value(match.group("start"))), match.group("start"), "operand",
        (spans["start"],), entity.id, object_name, "count", "initial",
    )
    delta_node = NumberNode(
        "number-delta", _format_number(_value(match.group("delta"))), match.group("delta"), "operand",
        (spans["delta"],), entity.id, object_name, "count", "later",
    )
    ordinal_a = NumberNode(
        "number-entity-initial", str(_ORDINALS[match.group("ordinal").casefold()]), match.group("ordinal"),
        "entity_identifier", (spans["ordinal"],), entity.id,
    )
    ordinal_b = NumberNode(
        "number-entity-goal", str(_ORDINALS[match.group("goal_ordinal").casefold()]), match.group("goal_ordinal"),
        "entity_identifier", (spans["goal_ordinal"],), entity.id,
    )
    operation = OperationNode(
        "operation-1", "add", (start_node.id, delta_node.id), "goal-1",
        (spans["given"], spans["change"]), entity.id, object_name, "count", "now",
    )
    distractor_goal = GoalNode(
        "goal-distractor", "factual_lookup", False, ("clause-distractor",), (), (spans["distractor"],), "forbidden",
    )
    primary_goal = GoalNode(
        "goal-1", "final_quantity", True, ("clause-given", "clause-change", operation.id), (entity.id,), (spans["goal"],),
    )
    required_output = OutputRequirement(
        "output-1", primary_goal.id, "atomic", "integer", None, None, "forbidden", (), (spans["goal"],),
    )
    forbidden_output = OutputRequirement(
        "output-forbidden", distractor_goal.id, "atomic", "short_string", None, None, "forbidden", (), (spans["prohibition"],),
    )
    prohibition = ConstraintNode(
        "prohibition-1", "prohibition", "do_not_answer", ("clause-distractor", distractor_goal.id), "negative", (spans["prohibition"],),
    )
    reference = CoreferenceLink(
        "coreference-1", ("clause-distractor",), "clause-distractor", False, (spans["reference"],), "nearest_preceding_question",
    )
    return RequestGraph(
        schema_version=1,
        prompt=prompt,
        prompt_sha256=sha256_text(prompt),
        clauses=clauses,
        entities=(entity,),
        coreference_links=(reference,),
        numbers=(start_node, delta_node, ordinal_a, ordinal_b),
        operations=(operation,),
        prohibitions=(prohibition,),
        candidate_goals=(distractor_goal,),
        primary_goals=(primary_goal,),
        required_outputs=(required_output,),
        forbidden_outputs=(forbidden_output,),
        span_accounting=_assignments(clauses),
        residual_meaning=tuple(residual),
        support_metadata={"parser": "obligation_led_local_v1", "formalizable_domain": "state_change"},
    )


def parse_supported_request(prompt: str) -> RequestGraph:
    match = _DIRECT_SUM.fullmatch(prompt)
    if match:
        return _direct_graph(prompt, match, "add")
    match = _DIRECT_EXPR.fullmatch(prompt)
    if match:
        operation = {"+": "add", "-": "subtract", "*": "multiply", "/": "divide"}[match.group("op")]
        return _direct_graph(prompt, match, operation)
    match = _STATE_CHANGE.fullmatch(prompt)
    if match:
        return _state_change_graph(prompt, match)
    return RequestGraph.empty(prompt, "unsupported_whole_request")


def _execute(graph: RequestGraph) -> str:
    if len(graph.operations) != 1:
        return ""
    operation = graph.operations[0]
    values = {node.id: Decimal(node.normalized_value) for node in graph.numbers}
    try:
        operands = [values[node_id] for node_id in operation.input_ids]
        if operation.operation == "add":
            value = operands[0] + operands[1]
        elif operation.operation == "subtract":
            value = operands[0] - operands[1]
        elif operation.operation == "multiply":
            value = operands[0] * operands[1]
        elif operation.operation == "divide" and operands[1] != 0:
            value = operands[0] / operands[1]
        else:
            return ""
    except (InvalidOperation, KeyError, IndexError):
        return ""
    if abs(value) > Decimal("1e18"):
        return ""
    return _format_number(value)


def solve_supported_request(prompt: str) -> LocalSolveResult:
    graph = parse_supported_request(prompt)
    answer = _execute(graph)
    report = verify_whole_request(graph, answer or None)
    if report.result.is_valid:
        return LocalSolveResult(True, answer, "a6_obligation_local", "all_whole_request_checks_passed", graph, report)
    reason = report.result.reasons[0] if report.result.reasons else "whole_request_rejected"
    return LocalSolveResult(False, "", "abstain", reason, graph, report)
