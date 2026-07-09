# Local LLM Candidates

Local tokens are free for Fireworks Track 1 scoring, but local inference still
costs wall-clock time and RAM. Candidate models must be benchmarked under the
target budget before being included in the final route.

Target envelope:

- 4GB RAM;
- 2 vCPU;
- about 10 minutes total runtime;
- linux/amd64 Docker compatibility.

## Candidate GGUF Models

| Candidate | Expected file | Intended use | Risk |
|---|---|---|---|
| Phi-3.5 Mini Instruct Q4_K_M | `Phi-3.5-mini-instruct-Q4_K_M.gguf` | Fast local one-shot or self-consistency baseline. | May be weak on logic/code edge cases. |
| Qwen2.5 1.5B Instruct Q4_K_M | `Qwen2.5-1.5B-Instruct-Q4_K_M.gguf` | Small general local model candidate. | Quality may lag larger models. |
| Qwen2.5 3B Instruct Q4_K_M | `Qwen2.5-3B-Instruct-Q4_K_M.gguf` | Stronger local candidate if RAM/time allows. | May exceed stress budget. |
| SmolLM2 1.7B Instruct Q4_K_M | `SmolLM2-1.7B-Instruct-Q4_K_M.gguf` | Lightweight fallback candidate. | Needs validation on structured tasks. |

Known local models used during TASK-025 calibration:

```text
models/Phi-3.5-mini-instruct-Q4_K_M.gguf
models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf
models/Qwen2.5-3B-Instruct-Q4_K_M.gguf
models/SmolLM2-1.7B-Instruct-Q4_K_M.gguf
```

## Download Helpers

Download scripts are explicit utilities and never run during tests or Docker
builds:

```bash
python scripts/download_phi35mini_gguf.py
python scripts/download_qwen25_15b_gguf.py
python scripts/download_qwen25_3b_gguf.py
python scripts/download_smollm2_17b_gguf.py
```

If an expected filename is unavailable, the helper prints available `.gguf`
files from the model repository and exits without guessing.

## Routing Use

Runtime GGUF use is opt-in:

```bash
ENABLE_LOCAL_GGUF=1
LOCAL_MODEL_PROVIDER=gguf
LOCAL_MODEL_PATH=models/Phi-3.5-mini-instruct-Q4_K_M.gguf
LOCAL_MODEL_POLICY=phi_strong
LOCAL_GGUF_N_CTX=2048
LOCAL_GGUF_THREADS=2
LOCAL_GGUF_MAX_TOKENS=96
LOCAL_GGUF_TIMEOUT_S=18
LOCAL_GGUF_TEMPERATURE=0
LOCAL_GGUF_STOP_SEQUENCES='["\\n\\nTask type:", "\\nTask:", "\\nAnswer:"]'
```

Normal tests and Docker builds do not require `llama-cpp-python` or any model
file. If the dependency, model file, memory, or timeout fails, the local GGUF tier
returns no candidate and the router continues.

`LOCAL_MODEL_POLICY` is now a guarded runtime selector. It remains disabled by
default and requires `ENABLE_LOCAL_GGUF=1`. The repository includes an example
policy file at `configs/local_model_policy.example.json`, selected by
`LOCAL_POLICY_CONFIG`.

TASK-025 benchmark signal: Phi-3.5 Mini `phi_one_shot` is the preliminary
candidate because it tied Phi self-consistency on hard-32 accuracy, 21/32, while
remaining faster. Keep it disabled by default and accept local answers only when
a task-type verifier can prove the output shape and content.

The normal Docker image does not include the GGUF runtime. The v2 local-model
image must be built separately with `scripts/build_local_model_image.sh`.

The GGUF prompt is intentionally answer-only, with no few-shot examples. The
local postprocessor then trims numeric, label, JSON, code, and summary outputs
back to the expected benchmark shape when the model over-generates.

## Gemma Judge

Gemma-via-Fireworks is used as a quality-control layer, not a naive fallback. It
can verify uncertain medium-risk local answers, arbitrate between local
candidates, or repair output format. It uses only Gemma model IDs present in
`ALLOWED_MODELS`; otherwise it skips and the router falls back safely.
