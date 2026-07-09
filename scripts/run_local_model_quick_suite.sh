#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON_BIN="${PYTHON_BIN:-$ROOT/.venv/bin/python}"
BENCHMARK_TASKS="${BENCHMARK_TASKS:-$ROOT/benchmarks/hard_model_benchmark_tasks_16.json}"
OUTDIR="${OUTDIR:-$ROOT/output/local_model_quick_suite}"

QWEN15_MODEL_PATH="${QWEN15_MODEL_PATH:-$ROOT/models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf}"
QWEN3_MODEL_PATH="${QWEN3_MODEL_PATH:-$ROOT/models/Qwen2.5-3B-Instruct-Q4_K_M.gguf}"
PHI_MODEL_PATH="${PHI_MODEL_PATH:-$ROOT/models/Phi-3.5-mini-instruct-Q4_K_M.gguf}"
SMOLLM2_MODEL_PATH="${SMOLLM2_MODEL_PATH:-$ROOT/models/SmolLM2-1.7B-Instruct-Q4_K_M.gguf}"

N_CTX="${N_CTX:-1024}"
THREADS="${THREADS:-2}"
MAX_TOKENS="${MAX_TOKENS:-64}"
QWEN15_TIMEOUT_S="${QWEN15_TIMEOUT_S:-12}"
QWEN3_TIMEOUT_S="${QWEN3_TIMEOUT_S:-16}"
PHI_TIMEOUT_S="${PHI_TIMEOUT_S:-20}"
SMOLLM2_TIMEOUT_S="${SMOLLM2_TIMEOUT_S:-12}"
INCLUDE_SMOLLM2="${INCLUDE_SMOLLM2:-0}"

mkdir -p "$OUTDIR"

outputs=()

run_benchmark() {
  local label="$1"
  local model_path="$2"
  local strategy="$3"
  local timeout_s="$4"
  local output="$OUTDIR/${label}_${strategy}_hard16.json"

  if [[ ! -f "$model_path" ]]; then
    echo "Skipping ${label} ${strategy}: model not found at ${model_path}" >&2
    return 0
  fi

  echo "Running ${label} ${strategy} on $(basename "$BENCHMARK_TASKS")" >&2
  "$PYTHON_BIN" scripts/benchmark_model_strategies.py \
    --tasks "$BENCHMARK_TASKS" \
    --strategy "$strategy" \
    --model-path "$model_path" \
    --output "$output" \
    --n-ctx "$N_CTX" \
    --threads "$THREADS" \
    --max-tokens "$MAX_TOKENS" \
    --timeout-s "$timeout_s" \
    --progress-every 1
  outputs+=("$output")
}

run_benchmark "qwen15" "$QWEN15_MODEL_PATH" qwen15_one_shot "$QWEN15_TIMEOUT_S"
run_benchmark "qwen15" "$QWEN15_MODEL_PATH" qwen15_majority_3 "$QWEN15_TIMEOUT_S"
run_benchmark "qwen3" "$QWEN3_MODEL_PATH" qwen3_one_shot "$QWEN3_TIMEOUT_S"
run_benchmark "qwen3" "$QWEN3_MODEL_PATH" qwen3_self_consistency_2 "$QWEN3_TIMEOUT_S"
run_benchmark "phi" "$PHI_MODEL_PATH" phi_one_shot "$PHI_TIMEOUT_S"
run_benchmark "phi" "$PHI_MODEL_PATH" phi_self_consistency_2 "$PHI_TIMEOUT_S"

if [[ "$INCLUDE_SMOLLM2" == "1" ]]; then
  run_benchmark "smollm2" "$SMOLLM2_MODEL_PATH" generic_one_shot "$SMOLLM2_TIMEOUT_S"
  run_benchmark "smollm2" "$SMOLLM2_MODEL_PATH" generic_majority_3 "$SMOLLM2_TIMEOUT_S"
else
  echo "Skipping SmolLM2; set INCLUDE_SMOLLM2=1 to include it." >&2
fi

if [[ "${#outputs[@]}" -eq 0 ]]; then
  echo "No benchmark outputs were produced." >&2
  exit 0
fi

"$PYTHON_BIN" scripts/summarize_benchmark_results.py "${outputs[@]}"
