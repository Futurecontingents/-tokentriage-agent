# Typed RequestGraph specification

Status: frozen design v1 before implementation

## Purpose

`RequestGraph` is an evidence-linked representation of the complete user-request contract.
It is not a bag of extracted solvable fragments. Every semantic claim must cite prompt
source spans, and unresolved meaning must remain explicit. A graph can authorize local
execution only after the independent whole-request acceptance contract passes.

## Root object

The root contains:

- `schema_version` and `prompt_sha256`;
- ordered `clauses` with exact source spans and semantic roles;
- `entities` and explicit/ambiguous `coreference_links`;
- `numbers`, `units`, `operations`, `conditions`, `negations`, `exceptions`, and
  `prohibitions`;
- `candidate_goals`, one or more `primary_goals`, and their dependencies;
- `required_outputs`, `forbidden_outputs`, and `format_constraints`;
- `span_accounting` assignments for every meaningful semantic token range;
- `unresolved_ambiguities`, `residual_meaning`, and support/confidence metadata.

## Evidence model

Every evidence-bearing object includes `evidence_spans`, each with zero-based character
`start`, exclusive `end`, exact `text`, and a stable `span_sha256`. The substring must
equal `prompt[start:end]`. Parser-generated entities, values, operations, constraints, or
goals without at least one valid evidence span are invalid. Inferred links must cite all
supporting spans and state `inference_rule`; accepted KB claims must include source and
record provenance.

## Clause roles

Allowed roles are `given`, `state_change`, `condition`, `exception`, `prohibition`,
`candidate_goal`, `primary_goal`, `quoted_question`, `hypothetical_question`,
`distractor_question`, `format_requirement`, `irrelevant_context`, and `unsupported`.
`irrelevant_context` requires a justification that is itself consistent with the graph.

## Typed nodes

- Entity: stable ID, surface forms, type, attributes, and evidence.
- Coreference: referring span, candidate entity IDs, selected entity if unique, support,
  and ambiguity state.
- Number: normalized exact value, original expression, semantic role (`operand`, entity
  identifier, date, unit quantity, format constraint, distractor, or justified irrelevant),
  attached entity/object/unit/timepoint, and evidence.
- Operation: allowlisted operation type, ordered inputs, output node, preconditions, and
  evidence. No unexplained constants are permitted.
- Condition/negation/exception/prohibition: operator, scope, targets, polarity, evidence.
- Goal: query type, requested outputs, target entities, dependency IDs, status, and evidence.
- Output: goal ID, atomic/composite shape, type, ordering/capitalization/length/explanation
  requirements, forbidden content, and evidence.
- Ambiguity: alternatives, affected nodes/goals, whether all interpretations converge, and
  required action (`abstain` unless verified convergence).

## Invariants

1. IDs are unique and all references resolve.
2. Source spans are valid, exact, and bound to the original prompt hash.
3. Every meaningful span has exactly one primary accounting role and may have explicit
   secondary links; conflicting primary roles invalidate the graph.
4. Every numeric expression and negation-like expression is conserved.
5. Every required output maps to a primary goal, and every primary goal reaches an output.
6. Dependency graphs are acyclic and closed over explicit facts, accepted KB facts, or
   verified prior outputs.
7. Every operation input retains entity, object, unit, and timepoint identity.
8. Forbidden goals/outputs cannot be dependencies of emitted answers except as explicitly
   represented negative constraints.
9. Unresolved ambiguity or residual meaning prevents local/parser-assisted acceptance.
10. Parser confidence never overrides a failed structural or semantic invariant.

## Parser boundary

Remote parsers must return strict JSON matching the frozen schema. They do not answer the
task. Schema repair may correct serialization only and may not invent missing semantics.
The critic receives the original prompt and graph, independently lists concrete defects,
and cannot silently mutate it. A repair pass produces a new version with provenance.

## Execution boundary

The deterministic executor consumes only an accepted graph and supports an explicit DSL
of bounded operations. Unsupported goal types, composite requests without a complete plan,
ambiguous coreference, unexplained numbers, or residual meaning trigger abstention/direct
remote fallback. Solvers never call Fireworks.
