#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-$ROOT/.venv/bin/python}"
MODEL_PATH="${MODEL_PATH:-$ROOT/models/Phi-3.5-mini-instruct-Q4_K_M.gguf}"
OUTDIR="${OUTDIR:-$ROOT/output/local_model_quick_suite}"

mkdir -p "$OUTDIR"

if [[ ! -f "$MODEL_PATH" ]]; then
  echo "MODEL_PATH not found: $MODEL_PATH" >&2
  exit 1
fi

run_benchmark() {
  local tasks="$1"
  local strategy="$2"
  local output="$3"

  echo "Running ${strategy} on $(basename "$tasks")" >&2
  "$PYTHON_BIN" scripts/benchmark_model_strategies.py \
    --tasks "$tasks" \
    --strategy "$strategy" \
    --model-path "$MODEL_PATH" \
    --output "$output" \
    --progress-every 1
}

run_benchmark "$ROOT/benchmarks/hard_model_benchmark_tasks_16.json" deterministic_only "$OUTDIR/deterministic_only_16.json"
run_benchmark "$ROOT/benchmarks/hard_model_benchmark_tasks_16.json" generic_one_shot "$OUTDIR/generic_one_shot_16.json"
run_benchmark "$ROOT/benchmarks/hard_model_benchmark_tasks_32.json" generic_majority_3 "$OUTDIR/generic_majority_3_32.json"

"$PYTHON_BIN" scripts/summarize_benchmark_results.py \
  "$OUTDIR/deterministic_only_16.json" \
  "$OUTDIR/generic_one_shot_16.json" \
  "$OUTDIR/generic_majority_3_32.json"
