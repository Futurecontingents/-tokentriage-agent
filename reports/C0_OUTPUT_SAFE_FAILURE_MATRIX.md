# C0 output-safe failure matrix

The code-level runtime gates and the final clean-archive Docker matrix are the
release authority. All normal container cases use `linux/amd64`, 4 GB, and two
CPUs unless the case intentionally changes those limits.

## Code and runtime evidence

- Full pytest: 195 passed.
- Changed-path Ruff: passed.
- `git diff --check`: passed.
- Corrected-77: 77/77 tasks checkpointed; exact public schema; one call each;
  no deadline fallback; 82.99 s wall time.

## Docker matrix

Image: `futurecontingents/tokentriage-agent:c0-output-safe-d2fa608-single-amd64`
(`sha256:cf4f60b4ec05593e0614a7356506da936c0d437e7313fe40dc34a0721fe20d54`,
46,605,972 bytes). The build used the clean Git archive of `d2fa608` with
`--platform linux/amd64 --provenance=false --sbom=false --load`.

| Case | Exit | Wall | Result | Valid | Rows | OOM | Exact schema |
|---|---:|---:|---|---|---:|---|---|
| No network | 0 | 0.588 s | yes | yes | 2 | no | yes |
| Missing credentials | 0 | 0.563 s | yes | yes | 2 | no | yes |
| Invalid credentials | 0 | 1.114 s | yes | yes | 2 | no | yes |
| Missing base URL | 0 | 0.539 s | yes | yes | 2 | no | yes |
| Unreachable endpoint | 0 | 0.566 s | yes | yes | 2 | no | yes |
| Minimal official credential env | 0 | 1.870 s | yes | yes | 2 | no | yes |
| Forced task exception | 0 | 0.560 s | yes | yes | 2 | no | yes |
| Forced parser failure | 0 | 0.544 s | yes | yes | 2 | no | yes |
| Forced provider timeout | 0 | 0.536 s | yes | yes | 2 | no | yes |
| Empty input | 0 | 0.544 s | yes | yes | 0 | no | yes |
| Malformed JSON | 2 | 0.547 s | no | n/a | n/a | no | n/a |
| Top-level object | 2 | 0.551 s | no | n/a | n/a | no | n/a |
| Missing task ID | 2 | 0.545 s | no | n/a | n/a | no | n/a |
| Duplicate task ID | 2 | 0.550 s | no | n/a | n/a | no | n/a |
| Invalid task structure | 2 | 0.620 s | no | n/a | n/a | no | n/a |
| Missing output parent | 0 | 0.632 s | yes | yes | 2 | no | yes |
| Read-only output | 3 | 0.559 s | no | n/a | n/a | no | n/a |
| Reduced memory (`48m`) | 0 | 0.562 s | yes | yes | 2 | no | yes |
| Forced termination | 137 | 2.655 s | yes | yes | 2 | no | yes |

Harness verdict: 19 cases, zero failed expectations. The credential file used
by the minimal case contains only the four official Fireworks variables. The
two credentialed answers were nonempty; the no-network and failure cases kept
ordered typed fallbacks. The kill case retained a valid two-row checkpoint.

## Image/security inspection

- `linux/amd64`, `/app`, default user, entrypoint exactly
  `python -m tokentriage.main`, null command.
- Filesystem contains only `requirements.txt`, production `tokentriage` modules,
  prompts, providers, and lightweight local-solver modules required by imports.
- No benchmark, expected answer, report, test, script, research output, `.env`,
  model weight, cache, or Git metadata path was found.
- Content scan found no credential value, embedded bearer token, corrected-suite
  marker, or `expected_answer` marker.

`C0_OUTPUT_SAFE_PASSED`.
