from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from tokentriage.research.request_graph import EvidenceSpan, RequestGraph, sha256_text
from tokentriage.schemas import VerificationResult

_TOKEN_RE = re.compile(r"\b[\w]+(?:['’][\w]+)?\b", re.UNICODE)
_DIGIT_RE = re.compile(r"(?<!\w)[+-]?(?:\d+(?:[.,]\d+)?|\.\d+)(?!\w)")
_NUMBER_WORDS = {
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
    "eighteen", "nineteen", "twenty", "thirty", "forty", "fifty", "sixty", "seventy",
    "eighty", "ninety", "hundred", "thousand", "first", "second", "third", "fourth",
    "fifth", "sixth", "seventh", "eighth", "ninth", "tenth",
}
_NEGATION_RE = re.compile(
    r"\b(?:not|do\s+not|don't|except|unless|ignore|instead|without|neither|only|anything\s+but)\b",
    re.I,
)


@dataclass(frozen=True, slots=True)
class WholeRequestReport:
    result: VerificationResult
    checks: dict[str, VerificationResult]


def _ok(**metadata: Any) -> VerificationResult:
    return VerificationResult(score=1.0, is_valid=True, reasons=[], metadata=metadata)


def _fail(*reasons: str, **metadata: Any) -> VerificationResult:
    return VerificationResult(score=0.0, is_valid=False, reasons=list(reasons), metadata=metadata)


def _span_valid(prompt: str, span: EvidenceSpan) -> bool:
    return (
        0 <= span.start <= span.end <= len(prompt)
        and prompt[span.start : span.end] == span.text
        and sha256_text(span.text) == span.span_sha256
    )


def _schema_evidence(graph: RequestGraph, _answer: str | None) -> VerificationResult:
    reasons: list[str] = []
    if graph.schema_version != 1:
        reasons.append("unsupported_schema_version")
    if graph.prompt_sha256 != sha256_text(graph.prompt):
        reasons.append("prompt_hash_mismatch")
    ids = graph.node_ids()
    if len(ids) != len(set(ids)):
        reasons.append("duplicate_node_id")
    invalid_spans = [span for span in graph.evidence_spans() if not _span_valid(graph.prompt, span)]
    if invalid_spans:
        reasons.append("invalid_evidence_span")
    return _fail(*reasons, invalid_span_count=len(invalid_spans)) if reasons else _ok(node_count=len(ids))


def _span_accounting(graph: RequestGraph, _answer: str | None) -> VerificationResult:
    covered: set[int] = set()
    for assignment in graph.span_accounting:
        for span in assignment.evidence_spans:
            covered.update(range(span.start, span.end))
    uncovered = [
        match.group(0)
        for match in _TOKEN_RE.finditer(graph.prompt)
        if not all(index in covered for index in range(match.start(), match.end()))
    ]
    return _fail("unmapped_meaningful_tokens", uncovered=uncovered[:25]) if uncovered else _ok()


def numeric_mentions(prompt: str) -> list[tuple[int, int, str]]:
    mentions = [(m.start(), m.end(), m.group(0)) for m in _DIGIT_RE.finditer(prompt)]
    mentions.extend(
        (m.start(), m.end(), m.group(0))
        for m in _TOKEN_RE.finditer(prompt)
        if m.group(0).casefold() in _NUMBER_WORDS
    )
    return sorted(mentions)


def _number_conservation(graph: RequestGraph, _answer: str | None) -> VerificationResult:
    accounted = {(span.start, span.end) for node in graph.numbers for span in node.evidence_spans}
    missing = [text for start, end, text in numeric_mentions(graph.prompt) if (start, end) not in accounted]
    allowed_roles = {"operand", "entity_identifier", "date", "unit_quantity", "format_constraint", "distractor", "irrelevant"}
    invalid_roles = [node.id for node in graph.numbers if node.semantic_role not in allowed_roles]
    reasons = []
    if missing:
        reasons.append("unexplained_number")
    if invalid_roles:
        reasons.append("invalid_number_role")
    return _fail(*reasons, missing=missing, invalid_roles=invalid_roles) if reasons else _ok(count=len(accounted))


def _negation_conservation(graph: RequestGraph, _answer: str | None) -> VerificationResult:
    constraints = graph.negations + graph.exceptions + graph.prohibitions
    covered = {(span.start, span.end) for node in constraints for span in node.evidence_spans}
    missing = [m.group(0) for m in _NEGATION_RE.finditer(graph.prompt) if not any(start <= m.start() and end >= m.end() for start, end in covered)]
    return _fail("unrepresented_negation", missing=missing) if missing else _ok(count=len(constraints))


def _goal_completeness(graph: RequestGraph, _answer: str | None) -> VerificationResult:
    goals = {goal.id for goal in graph.primary_goals}
    output_goals = {output.goal_id for output in graph.required_outputs}
    reasons: list[str] = []
    if not goals:
        reasons.append("missing_primary_goal")
    if goals != output_goals:
        reasons.append("goal_output_mismatch")
    if any(goal.status != "required" for goal in graph.primary_goals):
        reasons.append("nonrequired_primary_goal")
    return _fail(*reasons, goals=sorted(goals), output_goals=sorted(output_goals)) if reasons else _ok(goal_count=len(goals))


def _primary_goal(graph: RequestGraph, _answer: str | None) -> VerificationResult:
    primary_clause_ids = {clause.id for clause in graph.clauses if clause.role == "primary_goal"}
    forbidden_targets = {target for node in graph.prohibitions for target in node.target_ids}
    goal_evidence = {(span.start, span.end) for goal in graph.primary_goals for span in goal.evidence_spans}
    clause_evidence = {(span.start, span.end) for clause in graph.clauses if clause.id in primary_clause_ids for span in clause.evidence_spans}
    reasons: list[str] = []
    if not primary_clause_ids or not graph.primary_goals:
        reasons.append("primary_goal_not_evidenced")
    if primary_clause_ids & forbidden_targets:
        reasons.append("forbidden_clause_selected_as_goal")
    if goal_evidence and clause_evidence and not any(gs <= cs and ge >= ce or cs <= gs and ce >= ge for gs, ge in goal_evidence for cs, ce in clause_evidence):
        reasons.append("goal_clause_evidence_disagreement")
    return _fail(*reasons) if reasons else _ok()


def _dependency_closure(graph: RequestGraph, _answer: str | None) -> VerificationResult:
    ids = set(graph.node_ids())
    refs: list[str] = []
    refs.extend(target for clause in graph.clauses for target in clause.targets)
    refs.extend(target for link in graph.coreference_links for target in link.candidate_target_ids)
    refs.extend(link.selected_target_id for link in graph.coreference_links if link.selected_target_id)
    refs.extend(value for operation in graph.operations for value in (*operation.input_ids, operation.output_id))
    refs.extend(target for node in graph.conditions + graph.negations + graph.exceptions + graph.prohibitions + graph.format_constraints for target in node.target_ids)
    refs.extend(value for goal in graph.candidate_goals + graph.primary_goals for value in (*goal.dependency_ids, *goal.target_entity_ids))
    refs.extend(output.goal_id for output in graph.required_outputs + graph.forbidden_outputs)
    missing = sorted(set(refs) - ids)
    return _fail("unresolved_dependency", missing=missing) if missing else _ok(reference_count=len(refs))


def _coreference(graph: RequestGraph, _answer: str | None) -> VerificationResult:
    bad = [link.id for link in graph.coreference_links if link.ambiguous or not link.selected_target_id or link.selected_target_id not in link.candidate_target_ids]
    unconverged = [ambiguity.id for ambiguity in graph.unresolved_ambiguities if not ambiguity.converges_to_same_answer]
    reasons: list[str] = []
    if bad:
        reasons.append("unresolved_coreference")
    if unconverged:
        reasons.append("unresolved_ambiguity")
    return _fail(*reasons, links=bad, ambiguities=unconverged) if reasons else _ok()


def _unit_entity_time(graph: RequestGraph, _answer: str | None) -> VerificationResult:
    numbers = {node.id: node for node in graph.numbers}
    mismatches: list[str] = []
    for operation in graph.operations:
        operands = [numbers[node_id] for node_id in operation.input_ids if node_id in numbers]
        for field in ("entity_id", "object_type", "unit"):
            expected = getattr(operation, field)
            values = {getattr(node, field) for node in operands if getattr(node, field) is not None}
            if expected is not None and values and values != {expected}:
                mismatches.append(f"{operation.id}:{field}")
    return _fail("quantity_identity_mismatch", mismatches=mismatches) if mismatches else _ok()


def _output_contract(graph: RequestGraph, answer: str | None) -> VerificationResult:
    reasons: list[str] = []
    if not graph.required_outputs:
        reasons.append("missing_output_contract")
    for output in graph.required_outputs:
        if output.shape not in {"atomic", "composite"} or not output.value_type:
            reasons.append(f"invalid_output_contract:{output.id}")
        if answer is not None:
            if output.value_type == "integer" and not re.fullmatch(r"[+-]?\d+", answer.strip()):
                reasons.append(f"not_integer:{output.id}")
            if output.explanation == "forbidden" and "\n" in answer.strip():
                reasons.append(f"extra_explanation:{output.id}")
            if output.exact_length is not None and len(answer) != output.exact_length:
                reasons.append(f"wrong_length:{output.id}")
            if any(value.casefold() in answer.casefold() for value in output.forbidden_content):
                reasons.append(f"forbidden_content:{output.id}")
    return _fail(*reasons) if reasons else _ok()


def _residual(graph: RequestGraph, _answer: str | None) -> VerificationResult:
    return _fail("residual_meaning", residual=list(graph.residual_meaning)) if graph.residual_meaning else _ok()


def _final_answer(_graph: RequestGraph, answer: str | None) -> VerificationResult:
    if answer is None or not isinstance(answer, str) or not answer.strip():
        return _fail("missing_string_answer")
    return _ok(answer_sha256=sha256_text(answer))


def verify_whole_request(graph: RequestGraph, answer: str | None) -> WholeRequestReport:
    checks: tuple[tuple[str, Callable[[RequestGraph, str | None], VerificationResult]], ...] = (
        ("schema_evidence_integrity", _schema_evidence),
        ("span_accounting", _span_accounting),
        ("number_conservation", _number_conservation),
        ("negation_conservation", _negation_conservation),
        ("goal_completeness", _goal_completeness),
        ("primary_goal_correctness", _primary_goal),
        ("dependency_closure", _dependency_closure),
        ("coreference_consistency", _coreference),
        ("unit_entity_time_consistency", _unit_entity_time),
        ("output_contract_completeness", _output_contract),
        ("residual_meaning", _residual),
        ("final_answer_verification", _final_answer),
    )
    results = {name: check(graph, answer) for name, check in checks}
    failed = [name for name, result in results.items() if not result.is_valid]
    reasons = [f"{name}:{reason}" for name in failed for reason in results[name].reasons]
    aggregate = VerificationResult(
        score=1.0 if not failed else 0.0,
        is_valid=not failed,
        reasons=reasons,
        metadata={"failed_checks": failed, "checks": {name: json.loads(json.dumps({"score": value.score, "is_valid": value.is_valid, "reasons": value.reasons, "metadata": value.metadata}, default=str)) for name, value in results.items()}},
    )
    return WholeRequestReport(result=aggregate, checks=results)
