# Local Model Benchmarking

TokenTriage uses a validator-based benchmark to compare deterministic routing,
local GGUF models, and future strategy variants without spending Fireworks
tokens. These local results are calibration signals, not hidden leaderboard
claims.

## Dataset

`benchmarks/local_model_benchmark_tasks.json` contains 121 synthetic tasks across:

- arithmetic;
- multi-step word problems;
- logic puzzles;
- factual QA;
- sentiment;
- NER;
- summarization;
- code debugging;
- code generation;
- formatting / JSON;
- unknown / mixed.

Each task has a validator instead of a single ambiguous expected string. Supported
validator types:

- `exact_string_normalized`
- `numeric_exact`
- `numeric_tolerance`
- `label_exact`
- `json_contains`
- `summary_constraints`
- `python_function_tests`
- `code_output_exact`
- `regex_match`
- `any_of`

## Local Strategy Tournament

Run deterministic-only first:

```bash
python scripts/benchmark_model_strategies.py \
  --tasks benchmarks/local_model_benchmark_tasks.json \
  --strategy deterministic_only \
  --output output/bench_deterministic_only.json
```

Run the known local Phi model after placing it in `models/`:

```bash
python scripts/benchmark_model_strategies.py \
  --tasks benchmarks/local_model_benchmark_tasks.json \
  --strategy phi_one_shot \
  --model-path models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
  --output output/bench_phi_one_shot.json \
  --n-ctx 2048 \
  --threads 2 \
  --max-tokens 96 \
  --timeout-s 18
```

Supported strategies:

- `deterministic_only`
- `phi_one_shot`
- `phi_self_consistency_2`
- `qwen15_one_shot`
- `qwen15_majority_3`
- `qwen3_one_shot`
- `qwen3_self_consistency_2`
- `generic_one_shot`
- `generic_majority_3`

Strategy names set sample counts and temperatures only. They do not prevent using
an arbitrary GGUF path.

Long runs should usually start with `--limit` and `--progress-every 1` (the
default) so you can see whether the model is loading, generating, or timing out.
Add `--verbose` for raw candidate details, and use `--no-continue-on-error`
only when you want a hard stop on the first model failure.

## Docker Benchmark Mode

Build the benchmark-capable image:

```bash
docker build --platform linux/amd64 -t tokentriage-agent:bench .
```

Run a volume-mounted model benchmark under the stress target:

```bash
docker run --rm \
  --platform linux/amd64 \
  --memory=4g \
  --cpus=2 \
  -v "$PWD/models:/app/models:ro" \
  -v "$PWD/benchmarks:/app/benchmarks:ro" \
  -v "$PWD/output:/app/output" \
  tokentriage-agent:bench \
  python scripts/benchmark_model_strategies.py \
    --tasks benchmarks/local_model_benchmark_tasks.json \
    --strategy generic_one_shot \
    --model-path /app/models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
    --output output/docker_bench_phi_one_shot.json \
    --n-ctx 2048 \
    --threads 2 \
    --max-tokens 96 \
    --timeout-s 18
```

## Final Image With One GGUF

The submitted image should not copy all of `models/`. For a final local-model
variant, explicitly copy exactly one selected GGUF into `/app/models` and document
the filename, benchmark result, and expected memory footprint.

Example Dockerfile fragment for a future opt-in variant:

```dockerfile
ARG ENABLE_LOCAL_GGUF=0
COPY models/Phi-3.5-mini-instruct-Q4_K_M.gguf /app/models/Phi-3.5-mini-instruct-Q4_K_M.gguf
ENV ENABLE_LOCAL_GGUF=${ENABLE_LOCAL_GGUF}
ENV LOCAL_MODEL_PATH=/app/models/Phi-3.5-mini-instruct-Q4_K_M.gguf
```

Do not copy the full `models/` directory into the submitted image.

## Interpreting Results

The benchmark script writes per-task records and aggregate metrics:

- validator pass/fail and reasons;
- raw candidate answers;
- selected answer;
- latency seconds;
- timeout/error flags;
- disagreement flag for multi-sample strategies;
- accuracy by category;
- valid output rate;
- p50/p95 latency;
- estimated max tasks in 10 minutes;
- recommendation: `viable`, `risky`, `too_slow`, or `too_inaccurate`.
