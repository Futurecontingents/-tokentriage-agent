# V3 Fireworks Model Benchmark

Date: 2026-07-10

## Repository and configuration

- Repository state: uncommitted V3 worktree based on `main` / `1a244e9`.
- Configuration source: repository-local `.env` (loaded into the benchmark
  shell; secrets were neither printed nor recorded).
- `ALLOWED_MODELS`: `accounts/fireworks/models/kimi-k2p6`.
- The benchmark directly instantiates `FireworksProvider` and calls
  `chat_completion`; it does not instantiate the router, cache, deterministic
  solvers, local model, or fallback path.

## Command and call proof

The first authorized 12-call run proved provider reachability. A second 12-call
run used the same command after a telemetry-only benchmark fix added persisted
parser/nonempty fields:

```bash
set -a && source .env && set +a
RUN_REAL_FIREWORKS_BENCH=1 .venv/bin/python scripts/benchmark_fireworks_models.py \
  --output output/v3_fireworks_real_benchmark.json
```

The reported comparison run contains 12 records with `provider_called=true`,
all HTTP `2xx`. Across both authorized benchmark invocations, 24 real provider
calls occurred. No remote result is fabricated.

## Dataset

The compact benchmark used 12 hard-suite tasks:

| Category | Tasks |
|---|---:|
| multi-step word problem | 2 |
| logic puzzle | 2 |
| code generation | 2 |
| code debugging | 2 |
| summarization constraints | 1 |
| structured NER | 1 |
| formatting JSON | 1 |
| unknown/mixed | 1 |

## Per-model result

`validator` below means the task-specific benchmark validator; it is the
available strict exact/contract measurement for this hard suite.

| Model | Available | Attempted / successful / failed | Strict validator accuracy | Validator validity | Nonempty | Parse failures | Truncation | p50 / p95 latency | Prompt / completion / total tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `accounts/fireworks/models/kimi-k2p6` | yes | 12 / 12 / 0 | 3/12 (25.0%) | 3/12 (25.0%) | 12/12 (100.0%) | 0/12 | 6/12 (50.0%) | 3.0394s / 5.7413s | 1,072 / 3,114 / 4,186 |

Finish reasons were `stop=6`, `length=6`; HTTP/error categories were
`2xx=12`, with no provider error. The 50% length termination is the dominant
failure signal. The benchmark parser saw no parse errors, but well-formed output
was often semantically/contract-invalid under the strict task validators.

## Per-category comparison

Only one model is allowlisted, so this is performance by category rather than a
cross-model comparison.

| Category | Tasks | Strict accuracy | Validator validity | Nonempty | Parse failures |
|---|---:|---:|---:|---:|---:|
| multi-step word problem | 2 | 0/2 | 0/2 | 2/2 | 0/2 |
| logic puzzle | 2 | 1/2 | 1/2 | 2/2 | 0/2 |
| code generation | 2 | 1/2 | 1/2 | 2/2 | 0/2 |
| code debugging | 2 | 0/2 | 0/2 | 2/2 | 0/2 |
| summarization constraints | 1 | 0/1 | 0/1 | 1/1 | 0/1 |
| structured NER | 1 | 0/1 | 0/1 | 1/1 | 0/1 |
| formatting JSON | 1 | 1/1 | 1/1 | 1/1 | 0/1 |
| unknown/mixed | 1 | 0/1 | 0/1 | 1/1 | 0/1 |

## Selection

- Selected primary: `accounts/fireworks/models/kimi-k2p6`.
- Recommended `FIREWORKS_MODEL_RANKING`:
  `accounts/fireworks/models/kimi-k2p6`.
- Secondary model: none; no other allowed model is available for a meaningful
  complementary or availability fallback.

This selection is forced by the one-model allowlist, not a claim that Kimi is
the strongest Fireworks model generally. Confidence in allowlist selection is
high; confidence in its broad benchmark quality is low because the sample is
small, covers eight categories only, and has a high truncation rate.

## Remaining limitations

- The benchmark is a 12-task stress sample, not a hidden-leaderboard estimate.
- No competing allowed model was available to compare.
- The single-model result is weak on this strict suite; do not infer submission
  readiness from availability alone.
- No prompt/router/validator changes were made during the comparison.

## Kimi A1 budget follow-up

The completed truncation experiment retained the same model and frozen task set.
A3—A1 caps plus contract-native response mode—won at 8/12 strict passes, 9/12
structural contract-valid answers, and 3/12 `length` terminations, with 12/12
successful provider calls. A4 removed truncation but regressed strict accuracy;
A5’s larger targeted caps also regressed. See
`V3_KIMI_TRUNCATION_EXPERIMENT.md` for the task-level evidence and limits.
