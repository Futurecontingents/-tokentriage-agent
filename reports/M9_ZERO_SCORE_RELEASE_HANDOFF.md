# M9 Zero-Score Release Handoff

Status: `ZERO_SCORE_RELEASE_PUBLISHED`

## Exact submission values

Docker image:
`futurecontingents/tokentriage-agent:m9-zero-fix-49d5e5b-single-amd64`

Remote digest:
`sha256:593a770cb775466a145b70c92b7949bc3b1bae6677ee7ae95cf2e42011ead5ac`

GitHub:
`https://github.com/Futurecontingents/-tokentriage-agent/tree/codex/m9-zero-score-audit`

Git tag:
`m9-zero-fix-49d5e5b`

## Source release

- Branch: `codex/m9-zero-score-audit`
- Release commit: `49d5e5b562d52120635cf1a6c8c064e87d8ed4f2`
- Runtime repair commit contained by release: `3bcd29002db0c673d5092bb535bf55e53e16008c`
- Worktree was clean before publication; branch and annotated tag were pushed without force.

The repaired defect was `ALLOWLIST_PARSE_FAILURE`: the old parser handled only
comma-separated `ALLOWED_MODELS`, so JSON-array and whitespace-separated runner
values failed the production-model intersection and suppressed every remote
call. The repair normalizes the supported scalar/list representations before
the unchanged closed production registry intersection.

## Verification results

Source Kimi canary, with `RUN_MODE=remote_all` and exact public output schema:

| Allowlist form | Result |
| --- | --- |
| JSON array `['accounts/fireworks/models/kimi-k2p6']` | passed; one attempted/completed Kimi call |
| Plain scalar `accounts/fireworks/models/kimi-k2p6` | passed; one attempted/completed Kimi call |
| Space-separated Kimi plus GLM | passed; one attempted/completed Kimi call |

Clean Git-archive image validation passed under 4 GB RAM, 2 CPUs, and
`linux/amd64`: all three allowlist canaries completed with nonempty answers,
preserved task IDs, no pending rows, and public keys exactly `task_id` and
`answer`. The no-network output-safe smoke, forced task/parser/timeout cases,
forced-kill checkpoint, and six-task ordered alignment canary passed.

Tests and static checks:

- `306 passed` (`pytest -q -p no:cacheprovider`)
- Ruff passed for all Python files changed by the repair commit (`ruff 0.15.20`)
- `git diff --check` and `git diff --cached --check` passed
- The repository-wide Ruff scan still reports 21 pre-existing findings outside the repair scope; no unrelated files were changed.

## Docker and registry

- Local image ID: `sha256:593a770cb775466a145b70c92b7949bc3b1bae6677ee7ae95cf2e42011ead5ac`
- Remote digest: `sha256:593a770cb775466a145b70c92b7949bc3b1bae6677ee7ae95cf2e42011ead5ac`
- Platform: `linux/amd64`
- Size: `46,617,015` bytes
- Entrypoint: `["python", "-m", "tokentriage.main"]`
- Manifest: single OCI image manifest; no attestation child
- Anonymous pull with isolated `DOCKER_CONFIG`: passed; digest matched
- Registry-copy JSON-array, plain, space-separated, and alignment canaries: passed

The broader existing output matrix had one non-release-gate expectation
mismatch for duplicate task IDs: the runtime preserved the duplicate rows and
returned valid ordered output, while that older harness expected rejection.
All required release safety cases and the M9 canaries passed.

## Security audit

Passed. The image contains no `.env`, Git metadata, tests, benchmarks, reports,
research outputs, expected-answer artifacts, cached results, model weights,
raw provider responses, API-key values, or authorization headers. Runtime image
filesystem inspection found 40 application files and no forbidden paths.

Re-save the submission using the exact Docker image above.
