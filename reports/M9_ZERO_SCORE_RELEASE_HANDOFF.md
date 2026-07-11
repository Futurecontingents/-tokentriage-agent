# M9 Zero-Score Release Handoff

Status: `ZERO_SCORE_RUNTIME_NOT_FIXED` for publication purposes.

The code-level allowlist defect is reproduced and repaired in commit
`3bcd29002db0c673d5092bb535bf55e53e16008c`. A clean Git-archive linux/amd64
image was built locally as
`futurecontingents/tokentriage-agent:m9-zero-fix-3bcd290-single-amd64` with
local image ID
`sha256:593a770cb775466a145b70c92b7949bc3b1bae6677ee7ae95cf2e42011ead5ac`.
It passed the 4 GB/2 CPU no-network output smoke plus mocked-Kimi JSON-array
and space-separated allowlist canaries.

Publication is blocked because this environment has no `FIREWORKS_API_KEY`,
`FIREWORKS_BASE_URL`, or injected `ALLOWED_MODELS`; therefore the required live
credentialed Kimi call cannot be proved. Do not tag, push, or submit this local
image. After credentials are supplied, rerun the live canary, force-kill check,
registry push, anonymous pull, and registry-copy canary, then create the tag
`m9-zero-fix-3bcd290` only if every gate passes.
