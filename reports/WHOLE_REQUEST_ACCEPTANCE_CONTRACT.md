# Whole-request acceptance contract

Status: frozen design v1 before implementation

## Fail-closed rule

A local or parser-assisted candidate is accepted only when every mandatory check below
returns `is_valid=true`, score `1.0`, and an empty critical-reason list. Aggregate
confidence cannot compensate for a failed check. Failure means abstain and, when allowed,
use the router-owned direct Fireworks fallback.

## Mandatory checks

1. **Schema and evidence integrity** — IDs resolve, spans match the original prompt, hashes
   agree, required fields exist, and no unsupported semantic claim lacks evidence.
2. **Span accounting** — every meaningful semantic token span is classified as goal,
   support, condition, prohibition, distractor, format requirement, or justified irrelevant.
   Whitespace/punctuation need not be covered; substring consumption is insufficient.
3. **Number conservation** — every numeric expression is an operand, identifier, date, unit
   quantity, format constraint, distractor, or explicitly justified irrelevant. Any
   unexplained number rejects acceptance.
4. **Negation conservation** — each negation, exception, prohibition, and scope relation is
   represented. Dropped, inverted, or unresolved scope is critical.
5. **Goal completeness** — all requested outputs are identified. Composite requests require
   a complete supported plan; solving one subtask rejects acceptance.
6. **Primary-goal correctness** — quoted, hypothetical, distractor, forbidden, and required
   questions are distinguished using evidence; question order alone is not proof.
7. **Dependency closure** — each output derives only from explicit prompt facts, provenance-
   accepted KB facts, verified prior nodes, or deterministic transformations. Entity
   substitution and unexplained constants are forbidden.
8. **Coreference consistency** — all references resolve consistently. Ambiguity rejects
   unless every enumerated interpretation yields the same independently verified answer.
9. **Unit/entity/time consistency** — quantities never cross entity, object, unit, or time
   boundaries without an explicit supported transformation.
10. **Output-contract completeness** — type, schema, ordering, capitalization, length,
    explanation, list cardinality, and forbidden-content requirements all pass.
11. **Residual meaning** — no unresolved semantic residue could change the requested answer
    or output form. This is graph-based, not substring-based.
12. **Final answer verification** — the candidate is a string at the public boundary, has no
    forbidden extra content, and exactly satisfies the graph-derived contract.

## Verifier interface

Each side-effect-free verifier returns `score` in `[0,1]`, `is_valid`, ordered `reasons`,
and optional metadata. Thresholds and mandatory-check policy are centralized in a frozen
configuration. The aggregate includes per-check results and cannot suppress a critical
failure.

## Critic contract

The critic must independently search for missed/incorrect goals, ignored negation,
unresolved references, missing numbers/units, unrepresented output requirements,
unhandled clauses, distractor confusion, and fragment-only reasoning. It returns defects
with source spans and severity. A critic that merely restates parser output is not
independent evidence. Same-model/different-prompt and independent sampling are labeled as
weaker than different-authorized-model criticism.

## Safety limits

Arithmetic/code DSLs reject huge exponentiation, large integers, deep nesting, excessive
AST size, recursion, symbolic explosion, imports, attribute access, network/filesystem/
process access, and oversized output. Any code execution uses isolation, strict timeout,
resource limits, temporary directories, disabled network, and no secrets.

## Evidence gate

Promotion normally requires at least 99% accepted precision on unseen whole-request data,
with accepted sample size and Wilson interval reported, extremely low manually inspected
unsafe acceptance, no large family regression, and positive end-to-end paired evidence.
High abstention is not success unless the complete hybrid improves the stable accuracy/
token trade-off. Numeric collisions are false semantic successes and are reported
separately.
