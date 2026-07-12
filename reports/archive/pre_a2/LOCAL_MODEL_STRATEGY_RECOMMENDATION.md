# Local Model Strategy Recommendation

Date: 2026-07-10

No Fireworks calls were made for these benchmark runs. All local GGUF results
are validator-based calibration signals, not hidden leaderboard claims.

## Hard-16 Quick Suite

| Rank | Strategy | Model | Correct | Accuracy | Valid output rate | Timeout rate | p95 latency | Accuracy/sec |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `phi_one_shot` | Phi-3.5 Mini | 10/16 | 0.6250 | 1.0000 | 0.0000 | 5.70s | 0.1820 |
| 2 | `phi_self_consistency_2` | Phi-3.5 Mini | 10/16 | 0.6250 | 1.0000 | 0.0000 | 8.71s | 0.1173 |
| 3 | `qwen3_self_consistency_2` | Qwen2.5 3B | 9/16 | 0.5625 | 1.0000 | 0.0000 | 7.29s | 0.1173 |
| 4 | `qwen15_majority_3` | Qwen2.5 1.5B | 8/16 | 0.5000 | 1.0000 | 0.0000 | 3.67s | 0.2593 |
| 5 | `qwen3_one_shot` | Qwen2.5 3B | 8/16 | 0.5000 | 1.0000 | 0.0000 | 4.66s | 0.1841 |
| 6 | `qwen15_one_shot` | Qwen2.5 1.5B | 6/16 | 0.3750 | 1.0000 | 0.0000 | 2.09s | 0.3775 |

SmolLM2 was not included in the default quick suite; set `INCLUDE_SMOLLM2=1` to
run it after placing the expected GGUF file under `models/`.

## Hard-32 Top Two

| Strategy | Correct | Accuracy | Valid output rate | Timeout rate | Avg latency | p95 latency | Estimated tasks / 10 min |
|---|---:|---:|---:|---:|---:|---:|---:|
| `phi_one_shot` | 21/32 | 0.6562 | 1.0000 | 0.0000 | 3.48s | 5.48s | 172 |
| `phi_self_consistency_2` | 21/32 | 0.6562 | 1.0000 | 0.0000 | 5.88s | 9.69s | 101 |

Self-consistency did not improve hard-32 accuracy and nearly doubled p95
latency. Use `phi_one_shot` as the preliminary local GGUF candidate.

## Category Policy

Phi one-shot on hard-32:

| Category | Correct | Policy recommendation |
|---|---:|---|
| logic_puzzle | 4/4 | Local candidate is useful with exact validation. |
| summarization_constraints | 4/4 | Local candidate is useful with constraint validation. |
| formatting_json | 4/4 | Local candidate is useful with JSON/schema validation. |
| unknown_mixed | 4/4 | Local only for regex/extractive tasks with strict validators. |
| code_debugging | 3/4 | Require sandbox/verifier before accepting. |
| code_generation | 2/4 | Require executable tests; otherwise route remote. |
| multi_step_word_problem | 0/4 | Prefer deterministic arithmetic or Fireworks. |
| structured_ner | 0/4 | Prefer deterministic extractor, schema repair, or Fireworks. |

## Recommendation

Keep runtime GGUF disabled by default. For local-model experiments, use Phi-3.5
Mini `phi_one_shot` with `n_ctx=1024`, `threads=2`, `max_tokens=64`, and
`timeout_s=20`. Do not enable self-consistency in the default route policy until
it shows a measurable accuracy gain on a larger benchmark or under Docker stress.

The normal no-model Docker image failed mounted-model stress before inference
for Phi, Qwen3, and Qwen1.5B because it does not include `llama-cpp-python`.
That does not invalidate the normal Fireworks-fallback image, but it means any
local-model submission candidate must use `Dockerfile.localmodel` and be stress
tested separately.

Next actions:

- Stress `futurecontingents/tokentriage-agent:v2-localmodel` after building it
  with exactly one selected GGUF.
- Add a hidden-failure-calibration fixture that puts the old-agent proxy closer
  to the 21.1% failed-score reference.
