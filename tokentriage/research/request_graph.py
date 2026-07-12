from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass, field
from typing import Any


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class EvidenceSpan:
    start: int
    end: int
    text: str
    span_sha256: str

    @classmethod
    def from_prompt(cls, prompt: str, start: int, end: int) -> EvidenceSpan:
        text = prompt[start:end]
        return cls(start=start, end=end, text=text, span_sha256=sha256_text(text))


@dataclass(frozen=True, slots=True)
class Clause:
    id: str
    role: str
    task_type: str
    evidence_spans: tuple[EvidenceSpan, ...]
    targets: tuple[str, ...] = ()
    justification: str = ""


@dataclass(frozen=True, slots=True)
class Entity:
    id: str
    surface_forms: tuple[str, ...]
    entity_type: str
    evidence_spans: tuple[EvidenceSpan, ...]


@dataclass(frozen=True, slots=True)
class CoreferenceLink:
    id: str
    candidate_target_ids: tuple[str, ...]
    selected_target_id: str | None
    ambiguous: bool
    evidence_spans: tuple[EvidenceSpan, ...]
    inference_rule: str


@dataclass(frozen=True, slots=True)
class NumberNode:
    id: str
    normalized_value: str
    original_expression: str
    semantic_role: str
    evidence_spans: tuple[EvidenceSpan, ...]
    entity_id: str | None = None
    object_type: str | None = None
    unit: str | None = None
    time_point: str | None = None


@dataclass(frozen=True, slots=True)
class OperationNode:
    id: str
    operation: str
    input_ids: tuple[str, ...]
    output_id: str
    evidence_spans: tuple[EvidenceSpan, ...]
    entity_id: str | None = None
    object_type: str | None = None
    unit: str | None = None
    time_point: str | None = None


@dataclass(frozen=True, slots=True)
class ConstraintNode:
    id: str
    kind: str
    operator: str
    target_ids: tuple[str, ...]
    polarity: str
    evidence_spans: tuple[EvidenceSpan, ...]


@dataclass(frozen=True, slots=True)
class GoalNode:
    id: str
    query_type: str
    primary: bool
    dependency_ids: tuple[str, ...]
    target_entity_ids: tuple[str, ...]
    evidence_spans: tuple[EvidenceSpan, ...]
    status: str = "required"


@dataclass(frozen=True, slots=True)
class OutputRequirement:
    id: str
    goal_id: str
    shape: str
    value_type: str
    ordering: str | None
    capitalization: str | None
    explanation: str
    forbidden_content: tuple[str, ...]
    evidence_spans: tuple[EvidenceSpan, ...]
    exact_length: int | None = None


@dataclass(frozen=True, slots=True)
class SpanAssignment:
    id: str
    role: str
    target_id: str
    evidence_spans: tuple[EvidenceSpan, ...]


@dataclass(frozen=True, slots=True)
class Ambiguity:
    id: str
    alternatives: tuple[str, ...]
    affected_ids: tuple[str, ...]
    converges_to_same_answer: bool
    evidence_spans: tuple[EvidenceSpan, ...]


@dataclass(frozen=True, slots=True)
class RequestGraph:
    schema_version: int
    prompt: str
    prompt_sha256: str
    clauses: tuple[Clause, ...] = ()
    entities: tuple[Entity, ...] = ()
    coreference_links: tuple[CoreferenceLink, ...] = ()
    numbers: tuple[NumberNode, ...] = ()
    operations: tuple[OperationNode, ...] = ()
    conditions: tuple[ConstraintNode, ...] = ()
    negations: tuple[ConstraintNode, ...] = ()
    exceptions: tuple[ConstraintNode, ...] = ()
    prohibitions: tuple[ConstraintNode, ...] = ()
    candidate_goals: tuple[GoalNode, ...] = ()
    primary_goals: tuple[GoalNode, ...] = ()
    required_outputs: tuple[OutputRequirement, ...] = ()
    forbidden_outputs: tuple[OutputRequirement, ...] = ()
    format_constraints: tuple[ConstraintNode, ...] = ()
    span_accounting: tuple[SpanAssignment, ...] = ()
    unresolved_ambiguities: tuple[Ambiguity, ...] = ()
    residual_meaning: tuple[str, ...] = ()
    support_metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def empty(cls, prompt: str, reason: str) -> RequestGraph:
        return cls(
            schema_version=1,
            prompt=prompt,
            prompt_sha256=sha256_text(prompt),
            residual_meaning=(reason,),
            support_metadata={"parser_status": "abstain"},
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def node_ids(self) -> tuple[str, ...]:
        groups: tuple[tuple[Any, ...], ...] = (
            self.clauses,
            self.entities,
            self.coreference_links,
            self.numbers,
            self.operations,
            self.conditions,
            self.negations,
            self.exceptions,
            self.prohibitions,
            self.candidate_goals,
            self.primary_goals,
            self.required_outputs,
            self.forbidden_outputs,
            self.format_constraints,
            self.span_accounting,
            self.unresolved_ambiguities,
        )
        return tuple(str(node.id) for group in groups for node in group)

    def evidence_spans(self) -> tuple[EvidenceSpan, ...]:
        groups: tuple[tuple[Any, ...], ...] = (
            self.clauses,
            self.entities,
            self.coreference_links,
            self.numbers,
            self.operations,
            self.conditions,
            self.negations,
            self.exceptions,
            self.prohibitions,
            self.candidate_goals,
            self.primary_goals,
            self.required_outputs,
            self.forbidden_outputs,
            self.format_constraints,
            self.span_accounting,
            self.unresolved_ambiguities,
        )
        return tuple(span for group in groups for node in group for span in node.evidence_spans)
