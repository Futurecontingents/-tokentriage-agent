# Output-safe failure matrix

All timestamps and wall times are local observations. Provider secrets are never
printed. The pre-repair evidence used the exact failed image. Candidate and final
image rows are completed from the clean-archive `linux/amd64` runs.

## Pre-repair exact-image reproduction

| Test | Command summary | Exit | Wall | Result | Valid | Rows | Notes |
|---|---|---:|---:|---|---|---:|---|
| Missing API key | 4 GB, 2 CPU, no network, official example tasks | 0 | <1 s | yes | yes | 6 | controlled fallbacks; not root cause alone |
| Empty list | 4 GB, 2 CPU, no network, `[]` | 0 | <1 s | yes | yes | 0 | exact `[]` |
| Malformed JSON | 4 GB, 2 CPU, no network, `{invalid` | 1 | 1 s | no | n/a | n/a | uncaught `JSONDecodeError` traceback |
| Read-only output | 4 GB, 2 CPU, no network, mode `0555` host output | 1 | <1 s | no | n/a | n/a | diagnostic append failed before public write |
| Forced termination during slow provider | 4 GB, 2 CPU, held second provider request, stop after 3 s | 137 | 4 s | no | n/a | n/a | `OOMKilled=false`; diagnostics existed |

## Code-level repair gates

| Test | Command | Exit | Wall | Result | Valid | Rows | Notes |
|---|---|---:|---:|---|---|---:|---|
| Focused lifecycle/failure tests | `.venv/bin/python -m pytest ... runtime/io/router/provider/config` | 0 | <1 s | fixture-dependent | yes | ordered | 49 passed |
| Full regression | `PYTHONDONTWRITEBYTECODE=1 ... -m pytest -q -p no:cacheprovider` | 0 | <1 s | fixture-dependent | yes | ordered | 189 passed |
| Changed-path Ruff | `.venv/bin/python -m ruff check <changed Python paths>` | 0 | <1 s | n/a | n/a | n/a | passed |
| Whitespace | `git diff --check` | 0 | <1 s | n/a | n/a | n/a | passed |

## Candidate evaluator-like matrix

The final candidate run used
`futurecontingents/tokentriage-agent:v6-output-safe-candidate-single-amd64`,
image ID/digest
`sha256:f667a93bfd80a08e1b2d88bdd09606db4604231d1cac05a693f58d2e404146f1`,
46,605,198 bytes. Every normal run used `linux/amd64`, 2 CPUs, and 4 GB RAM
unless noted. The full redacted commands, UTC timestamps, output listings,
modification times, states, and stderr tails are in the local uncommitted test
artifact `/tmp/tokentriage-output-safe-matrix.json`; it contains no API key.

| Test | Exit | Wall | Result | Valid | Rows | OOM | Notes |
|---|---:|---:|---|---|---:|---|---|
| No network | 0 | 0.570 s | yes | yes | 2 | no | exact public schema |
| Missing credentials | 0 | 0.568 s | yes | yes | 2 | no | controlled fallback |
| Invalid credentials | 0 | 0.888 s | yes | yes | 2 | no | provider failure isolated |
| Missing base URL | 0 | 0.554 s | yes | yes | 2 | no | configuration isolated |
| Unreachable endpoint | 0 | 0.573 s | yes | yes | 2 | no | bounded connection failure |
| Minimal official credential env | 0 | 3.083 s | yes | yes | 2 | no | only four official variables; no feature flags |
| Forced task exception | 0 | 0.555 s | yes | yes | 2 | no | failed row kept fallback; later row completed |
| Forced parser failure | 0 | 0.566 s | yes | yes | 2 | no | malformed provider path isolated |
| Forced provider timeout | 0 | 0.545 s | yes | yes | 2 | no | bounded attempts; output retained |
| Empty input | 0 | 0.565 s | yes | yes | 0 | no | exact `[]` |
| Malformed JSON | 2 | 0.552 s | no | n/a | n/a | no | concise line/column error; no corrupted file |
| Top-level object | 2 | 0.544 s | no | n/a | n/a | no | production requires list |
| Missing task ID | 2 | 0.561 s | no | n/a | n/a | no | clear task-index error |
| Duplicate task ID | 2 | 0.563 s | no | n/a | n/a | no | duplicate named |
| Invalid task structure | 2 | 0.569 s | no | n/a | n/a | no | invalid row rejected |
| Missing output parent | 0 | 0.555 s | yes | yes | 2 | no | parent created through mounted path |
| Read-only output | 3 | 0.536 s | no | n/a | n/a | no | true read-only filesystem error, not provider error |
| Reduced memory (`48m`) | 0 | 0.535 s | yes | yes | 2 | no | early initialization precedes heavier work |
| Forced termination | 137 | 2.629 s | yes | yes | 2 | no | latest checkpoint survived; exact keys/order |

Harness verdict: 19 cases, zero failed expectations.

## Image and security inspection

- `Architecture=amd64`, `OS=linux`, working directory `/app`, default user.
- Entrypoint is exactly `python -m tokentriage.main`; `Cmd` is null.
- Build used `--platform linux/amd64 --provenance=false --sbom=false --load`.
- Final package allowlist contains required runtime modules only. It contains no
  eval package, benchmark validators, expected-answer data, docs, reports,
  scripts, tests, configs, model downloads, caches, `.env`, or Git metadata.
- A saved-image filename scan found no `.env`, benchmark, expected-answer,
  report, script, test, Git, authorization, or credential path match.
- An in-container content scan found no embedded API key assignment,
  authorization bearer header value, or `expected_answer` marker.
