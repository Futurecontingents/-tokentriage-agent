# M9 Runtime Contract Audit

The repository's Track 1 guide and ADR-005 specify a top-level array of
`{"task_id": ..., "prompt": ...}` rows and a top-level array of
`{"task_id": ..., "answer": ...}` public rows. The production entrypoint
intentionally accepts only that exact top-level shape; local legacy aliases are
not enabled in `main.py`, so object wrappers and alternative prompt keys fail
explicitly rather than silently losing text.

Prompt integrity is covered by a mocked provider canary: the provider user
message ends with the exact supplied prompt. The test uses a non-local factual
canary and verifies the original case-sensitive/slashed ID, public row order,
and nonempty replacement. JSON answer parsing/serialization covers integer,
boolean, null, nested list, nested object, and dotted-key object values.

Duplicate IDs are retained in input order. This avoids dictionary collapse and
does not invent evaluator semantics; every input row produces one output row.
