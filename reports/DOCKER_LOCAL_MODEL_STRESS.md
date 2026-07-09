# Docker Local Model Stress

Date: 2026-07-10

## Command Shape

The requested linux/amd64 Docker stress run used the normal no-model image and
mounted local GGUF files under `/app/models`.

## Results

| Model | Strategy | Benchmark | Accuracy | Valid output rate | Avg latency | p95 latency | Timeout rate | Estimated max tasks / 10 min | Result |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Phi-3.5 Mini | `phi_one_shot` | hard-32 | 0/32 | 0.0000 | 0.0003s | 0.0008s | 0.0000 | not meaningful | Failed before inference. |
| Qwen2.5 3B | `qwen3_one_shot` | hard-32 | 0/32 | 0.0000 | 0.0003s | 0.0007s | 0.0000 | not meaningful | Failed before inference. |
| Qwen2.5 1.5B | `qwen15_one_shot` | hard-32 | 0/32 | 0.0000 | 0.0003s | 0.0007s | 0.0000 | not meaningful | Failed before inference. |

All three runs failed with `local_gguf_error:RuntimeError` during model load.
This is expected for the normal Docker image because it intentionally does not
install `llama-cpp-python` or bundle model weights.

## Viability

The normal no-model submission image is still valid for the Track 1 harness and
Fireworks fallback. It is not a valid local GGUF image.

Selected local model for v2 local-model image experiments remains:

- Model: `models/Phi-3.5-mini-instruct-Q4_K_M.gguf`
- Policy: `phi_strong`
- Strategy: `phi_one_shot`
- Reason: macOS hard-16 stayed 10/16 and hard-32 prior result was 21/32, tied
  with self-consistency but faster.

Next step: build the dedicated local-model image with
`scripts/build_local_model_image.sh`, then repeat the hard-32 stress on that
image before submitting any local-model variant.
