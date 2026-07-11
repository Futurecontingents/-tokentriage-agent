# M9 Release Handoff

## Decision

Classification: **`certified_with_documented_accuracy_drift`**.

The scheduler-fix candidate `43443be489b7894668e6166dba3c163ba16d588f` passed
the complete frozen 25-case matrix (25/25), clean-image boundary audit,
forced-kill checkpoint test, deterministic scheduler simulations, full 277-test
suite, changed-path Ruff, and `git diff --check`. The local candidate image is
`futurecontingents/tokentriage-agent:m9-multi-model-accuracy-43443be-single-amd64`
with ID/local digest
`sha256:7abd3d5a29ca1b5de6563c4c1601789476e5df6dc19817e012f81d87a52945ca`.

## Measured runtime evidence

| Profile | Public rows | Remote calls | Deadline fallbacks | Tokens | Memory | Strict grade |
|---|---:|---|---:|---:|---:|---:|
| Kimi-only 77-task constrained run | 77/77 | Kimi 51 | 0 | 5,774 | 55.33 MiB sampled peak | 75/77 |
| Full-M9 77-task constrained run | 77/77 | recorded in retained pre-cert artifact | 0 | 5,597 | 39.98 MiB sampled peak | 75/77 |

The two strict misses are provider-answer drift, not task-coverage or output
safety failures. This release must not be described as 100% accurate. The
preserved endpoint refresh confirmed minimal successful requests and usage for
Kimi K2P6, GLM 5.1, and DeepSeek V4 Pro; the final allowlist matrix additionally
proves runtime selection stays inside the supplied intersection.

## Safety and publication status

- Image: linux/amd64, 46,615,948 bytes, correct Python entrypoint, clean
  runtime-only filesystem, no `.env`, credentials, Git data, benchmarks,
  reports, tests, outputs, weights, or hidden benchmark data.
- Output: every successful/fallback matrix result used only `task_id` and
  `answer`; malformed input and read-only output have their documented
  nonzero exits; the forced-kill checkpoint was valid after exit 137.
- Resource: all certification cases used the 2 CPU / 4 GB profile unless the
  explicit 48 MiB initialization case was being tested; no OOM state occurred.
- Publication: no annotated tag, Git push, Docker push, registry digest, or
  external submission was created. The local digest above is not a published
  Docker registry digest.

## INFRA_ERROR recovery

The previously cited local-only candidate tag was not present in Docker Hub.
It has been replaced by the remote-verified immutable image
`futurecontingents/tokentriage-agent:m9-infrafix-43443be-single-amd64` at
`sha256:7abd3d5a29ca1b5de6563c4c1601789476e5df6dc19817e012f81d87a52945ca`.
See `reports/M9_INFRA_ERROR_ROOT_CAUSE.md` and
`reports/M9_INFRA_ERROR_HANDOFF.md` for the anonymous-pull and registry-smoke
evidence. The competition website remains untouched.
