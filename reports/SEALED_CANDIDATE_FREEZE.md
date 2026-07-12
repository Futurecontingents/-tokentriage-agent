# Sealed Candidate Freeze

Frozen source commit: `c4778e8`

Frozen finalists: `S1`, `S2`

Sealed runtime SHA-256: `41afe235fc02c7270d6204367879334d972c2ff49f9d025eb8253d02a235ba4c`

Sealed key SHA-256: `b9318fc021756c7fe2100c4b030228752cebc3d8b31a95b439b9fc7a416a8225`

S1 is exact engines without the knowledge database. S2 adds the frozen normalized
database with SHA-256
`5d811156d563c6903178541f74cf40b23d570a677d69fe3a7428981e0a899363`.

S3-S10 are frozen as unavailable because this worktree has no injected Fireworks
credential, base URL, or runtime `ALLOWED_MODELS`; S7/S8 additionally have no promoted
local-model role. No model substitution is permitted.

The dedicated runner must write both finalist outputs from runtime-visible
`task_id`/`prompt` rows before loading the external key. It must refuse a second run once
the sealed ledger exists. After aggregate grading, no candidate may be changed and rerun.
