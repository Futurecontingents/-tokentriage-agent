# Fireworks Tiny Benchmark Plan

Date: 2026-07-10

No real Fireworks benchmark was run in this pass because real calls require
`RUN_REAL_FIREWORKS_BENCH=1` plus `FIREWORKS_API_KEY`, `FIREWORKS_BASE_URL`, and
`ALLOWED_MODELS`.

The safe dry-run command is:

```bash
RUN_REAL_FIREWORKS_BENCH= \
.venv/bin/python scripts/benchmark_fireworks_models.py \
  --dry-run \
  --tasks benchmarks/hard_model_benchmark_tasks_16.json \
  --limit 8 \
  --max-remote-calls 24 \
  --max-total-tokens 5000 \
  --max-estimated-cost-usd 1 \
  --output output/fireworks_tiny_benchmark_dry_run.json
```

The real benchmark command, after checking budget and env presence, is:

```bash
RUN_REAL_FIREWORKS_BENCH=1 \
.venv/bin/python scripts/benchmark_fireworks_models.py \
  --tasks benchmarks/hard_model_benchmark_tasks_16.json \
  --limit 8 \
  --max-remote-calls 24 \
  --max-total-tokens 5000 \
  --max-estimated-cost-usd 1 \
  --require-confirmation \
  --fail-on-budget-stop \
  --output output/fireworks_tiny_benchmark.json
```

The script chooses, from `ALLOWED_MODELS`, a Gemma model if present, the strongest
recognizable allowed model if present, and the first allowed model as fallback.
It never benchmarks a model outside `ALLOWED_MODELS`.

Commit only a markdown summary of results. Do not commit
`output/fireworks_tiny_benchmark.json`.
