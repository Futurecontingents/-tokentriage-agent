# V4 architecture ablations

| Architecture | Status | Evidence-based outcome |
|---|---|---|
| B0 — V3 A3 control | measured | 53/88 V4 development; default visible reasoning caused 39 truncations. |
| B1 — single-call final-only/no-reasoning | measured as a direct backend configuration | 87/88 development and 43/44 holdout, but only 47/80 hard stress. Not selected for production. |
| B2 — independent sampled second solve | measured as a backend ablation | temperature 0.7 reached 86/88, below the temperature-0 primary. No consensus architecture was justified. |
| B3 — solver/critic/revision | not expanded | No independent verifier or second model is available; the residual V4 miss was strict-normalization-only, and the hard-80 failures are broad task-quality failures. |
| B4 — three-sample self-consistency | not expanded | One sampled alternate already regressed; no evidence supports two more same-model calls. |
| B5/B6 — local-assisted | not selected | Local direct scores and RSS do not support allowing a local model to override Kimi. |
| B7/B8 — category hybrid / ensemble | not implemented | Would add unmeasured complexity without an independent strong component. |

## Decision

No V4 architecture is selected for the V3 production runtime. A high score on
the generated suite conflicts with the broad hard-80 stress result, so changing
the Docker default or building a `v4-maxacc-*` candidate would overstate the
evidence.
