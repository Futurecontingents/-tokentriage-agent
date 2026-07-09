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

## Hard Benchmark Suite

`benchmarks/hard_model_benchmark_tasks.json` is a harder validator-driven suite
with 80 tasks across eight categories:

- multi-step word problems;
- logic puzzles;
- code generation;
- code debugging;
- summarization with strict constraints;
- structured NER;
- formatting / JSON;
- unknown / mixed.

Two deterministic prefix subsets are checked in with the repository:

- `benchmarks/hard_model_benchmark_tasks_16.json`
- `benchmarks/hard_model_benchmark_tasks_32.json`

These subsets keep the category mix balanced for quick smoke checks while still
exercising the prompt and postprocessing path. They are calibration fixtures, not
hidden leaderboard claims.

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

The runner also accepts `--stop-sequence` overrides. It feeds the local GGUF
adapter an answer-only prompt and postprocesses selected answers to trim numeric,
label, JSON, code, and summary outputs into the expected benchmark shape.

Use the quick-suite wrapper for a compact multi-model hard-16 smoke run:

```bash
scripts/run_local_model_quick_suite.sh
```

The wrapper checks these model paths and skips missing files without failing:

- `QWEN15_MODEL_PATH`, default `models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf`;
- `QWEN3_MODEL_PATH`, default `models/Qwen2.5-3B-Instruct-Q4_K_M.gguf`;
- `PHI_MODEL_PATH`, default `models/Phi-3.5-mini-instruct-Q4_K_M.gguf`;
- `SMOLLM2_MODEL_PATH`, default `models/SmolLM2-1.7B-Instruct-Q4_K_M.gguf`.

Set `INCLUDE_SMOLLM2=1` to include SmolLM2. Other useful knobs are
`BENCHMARK_TASKS`, `OUTDIR`, `N_CTX`, `THREADS`, `MAX_TOKENS`,
`QWEN15_TIMEOUT_S`, `QWEN3_TIMEOUT_S`, `PHI_TIMEOUT_S`, and
`SMOLLM2_TIMEOUT_S`.

To compare several benchmark runs, summarize the generated JSON outputs:

```bash
python scripts/summarize_benchmark_results.py \
  output/local_model_quick_suite/deterministic_only_16.json \
  output/local_model_quick_suite/generic_one_shot_16.json \
  output/local_model_quick_suite/generic_majority_3_32.json
```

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
- hard-category score for the eight-category hard benchmark;
- format failure rate and disagreement rate for format-sensitive runs;
- valid output rate;
- p50/p95 latency;
- estimated max tasks in 10 minutes;
- recommendation: `viable`, `risky`, `too_slow`, `too_inaccurate`, or `format_unstable`.

## TASK-025 Calibration Summary

The first hard-suite calibration found that the deterministic-only old-agent
proxy scored 0/80 on the hard suite, while the hidden-style fixture scored 18/36.
This means the hard suite is a stress benchmark rather than a hidden-score proxy.

The local GGUF quick suite selected Phi-3.5 Mini as the current best candidate.
On hard-32, `phi_one_shot` and `phi_self_consistency_2` both scored 21/32, but
one-shot had lower p95 latency, 5.48s versus 9.69s. Keep GGUF disabled in the
runtime default unless `ENABLE_LOCAL_GGUF=1` and a guarded policy are explicitly
set. The normal no-model Docker image failed mounted-model stress before
inference because it lacks `llama-cpp-python`; use `Dockerfile.localmodel` for
real Docker GGUF stress.
