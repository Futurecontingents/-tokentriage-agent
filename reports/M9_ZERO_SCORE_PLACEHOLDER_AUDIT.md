# M9 Placeholder and Fallback Audit

Initialization writes one ordered contract-shaped public row before router or
network construction: `""` for scalar answers, `[]` for arrays, and `{}` for
objects. The internal state is `PENDING` at initialization.

Successful local and remote results transition to `LOCAL_FINAL` and
`REMOTE_FINAL`. A provider/configuration/parser/deadline/task failure uses
`SAFE_FAILURE` internally. Immediately before normal completion, every
remaining `PENDING` result is explicitly finalized as `safe_failure`; no normal
exit can silently retain a pending placeholder. These states never appear in
`results.json`.

Runtime diagnostics are a single sanitized aggregate outside public output:
counts, prompt-length buckets, parsed/intersected model counts, calls, routes,
answer types, checkpoints, pending rows, and safe failures. They contain no
prompt text, answer text, task IDs, payloads, headers, or credentials.
