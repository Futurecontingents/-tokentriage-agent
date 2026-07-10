# V4 local backend comparison

## Measured fact

All five downloaded GGUF files loaded with their verified SHA-256 hashes in the
direct chat-template harness. The harness bypasses router, cache,
deterministic solvers, and Fireworks.

| Model | Dataset | Strict | Contract-valid | Truncated | Peak RSS | Load |
|---|---:|---:|---:|---:|---:|---:|
| Phi-3.5 Mini Q4 | hard-16 | 7/16 | 11/16 | 3/16 | 5.64 GB | 1.04 s |
| Qwen2.5 1.5B Q4 | hard-16 | 5/16 | 13/16 | 0/16 | 2.17 GB | 0.47 s |
| Qwen2.5 3B Q4 | hard-16 | 9/16 | 12/16 | 0/16 | 4.08 GB | 0.75 s |
| Qwen2.5 3B Q4 | V4 development | 70/88 | 73/88 | 0/88 | 4.07 GB | 0.90 s |
| Qwen2.5 Coder 7B Q4 | hard-16 | 8/16 | 13/16 | 0/16 | 7.42 GB | 4.87 s |
| Qwen2.5 Coder 7B Q4 | V4 development | 79/88 | 73/88 | 0/88 | 7.18 GB | 2.18 s |
| SmolLM2 1.7B Q4 | hard-16 | 5/16 | 10/16 | 0/16 | 2.62 GB | 0.41 s |

## Inference

Qwen2.5 Coder 7B has the best direct V4-development score but is not a viable
default evaluator image candidate at roughly 7.2 GB RSS. Qwen2.5 3B is the
best bounded-resource local candidate, but its 70/88 direct score is below the
selected remote configuration on the same easy synthetic set.

## Unresolved limitation

The V4 development tasks are intentionally simple generated fixtures; neither
their score nor the hard-16 smoke scores predict hidden leaderboard accuracy.
Raw per-call telemetry is in `output/v4/local/` and remains untracked.
