# Local Model Strategy Recommendation

Date: 2026-07-10

No Fireworks calls were made for these benchmark runs. All local GGUF results
are validator-based calibration signals, not hidden leaderboard claims.

## Hard-16 Quick Suite

| Rank | Strategy | Model | Correct | Accuracy | Valid output rate | Timeout rate | p95 latency | Accuracy/sec |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `phi_one_shot` | Phi-3.5 Mini | 10/16 | 0.6250 | 1.0000 | 0.0000 | 5.76s | 0.1793 |
| 2 | `phi_self_consistency_2` | Phi-3.5 Mini | 10/16 | 0.6250 | 1.0000 | 0.0000 | 9.45s | 0.1099 |
| 3 | `qwen3_self_consistency_2` | Qwen2.5 3B | 9/16 | 0.5625 | 1.0000 | 0.0000 | 7.59s | 0.1143 |
| 4 | `qwen15_majority_3` | Qwen2.5 1.5B | 8/16 | 0.5000 | 1.0000 | 0.0000 | 3.51s | 0.2659 |
| 5 | `qwen3_one_shot` | Qwen2.5 3B | 8/16 | 0.5000 | 1.0000 | 0.0000 | 4.03s | 0.1788 |
| 6 | `qwen15_one_shot` | Qwen2.5 1.5B | 6/16 | 0.3750 | 1.0000 | 0.0000 | 1.81s | 0.4027 |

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

Next actions:

- Wire `configs/local_model_policy.example.json` only after TASK-026 adds a
  guarded loader and route-level verification.
- Run the selected Phi one-shot policy inside linux/amd64 Docker with 4GB RAM
  and 2 vCPU before considering a bundled local-model image.
- Add a hidden-failure-calibration fixture that puts the old-agent proxy closer
  to the 21.1% failed-score reference.
