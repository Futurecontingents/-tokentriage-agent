#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ -z "${SELECTED_LOCAL_MODEL_PATH:-}" ]]; then
  echo "SELECTED_LOCAL_MODEL_PATH is required and must point to exactly one GGUF file." >&2
  exit 2
fi

MODEL_PATH="$SELECTED_LOCAL_MODEL_PATH"
if [[ ! -f "$MODEL_PATH" ]]; then
  echo "Selected local model does not exist: $MODEL_PATH" >&2
  exit 2
fi
if [[ "$MODEL_PATH" != *.gguf ]]; then
  echo "Selected local model must be a .gguf file: $MODEL_PATH" >&2
  exit 2
fi

IMAGE_TAG="${IMAGE_TAG:-futurecontingents/tokentriage-agent:v2-localmodel}"
LOCAL_MODEL_POLICY="${LOCAL_MODEL_POLICY:-auto}"
HYBRID_MODE="${HYBRID_MODE:-verifier_gate}"
HYBRID_LOCAL_SAMPLES="${HYBRID_LOCAL_SAMPLES:-1}"
HYBRID_ENABLE_LOCAL_REPAIR="${HYBRID_ENABLE_LOCAL_REPAIR:-false}"
HYBRID_ACCEPT_CHECKED_LOCAL="${HYBRID_ACCEPT_CHECKED_LOCAL:-false}"
DOCKER_BIN="${DOCKER_BIN:-docker}"
PYTHON_BIN="${PYTHON_BIN:-python3}"
BUILD_CONTEXT="${LOCAL_MODEL_BUILD_CONTEXT:-$ROOT/.docker_build_localmodel_tmp}"
MODEL_BASENAME="$(basename "$MODEL_PATH")"
KEEP_TEMP_CONTEXT="${KEEP_TEMP_CONTEXT:-0}"
PREPARE_ONLY="${PREPARE_ONLY:-0}"

rm -rf "$BUILD_CONTEXT"
mkdir -p "$BUILD_CONTEXT/models"

cleanup() {
  if [[ "$KEEP_TEMP_CONTEXT" != "1" ]]; then
    rm -rf "$BUILD_CONTEXT"
  fi
}
trap cleanup EXIT

"$PYTHON_BIN" - "$ROOT" "$BUILD_CONTEXT" <<'PY'
from __future__ import annotations

import shutil
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
target = Path(sys.argv[2]).resolve()
excluded_root_dirs = {
    ".git",
    ".venv",
    ".pytest_cache",
    ".docker_build_localmodel_tmp",
    "__pycache__",
    "input",
    "models",
    "output",
}
excluded_suffixes = {".gguf", ".safetensors", ".pt", ".bin", ".pyc"}

for path in root.rglob("*"):
    relative = path.relative_to(root)
    if relative.parts and relative.parts[0] in excluded_root_dirs:
        continue
    if "__pycache__" in relative.parts:
        continue
    if path.is_dir():
        continue
    if path.suffix in excluded_suffixes:
        continue
    destination = target / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)
PY

cp "$MODEL_PATH" "$BUILD_CONTEXT/models/$MODEL_BASENAME"
cat > "$BUILD_CONTEXT/.dockerignore" <<EOF
.env
.env.*
.git
.pytest_cache
.venv
__pycache__
*.pyc
output
tests
.codex
models/*
!models/$MODEL_BASENAME
benchmarks/tmp/
*.safetensors
*.pt
*.bin
EOF

echo "Prepared local-model build context: $BUILD_CONTEXT" >&2
echo "Selected model: $MODEL_BASENAME" >&2
echo "Local policy: $LOCAL_MODEL_POLICY" >&2
echo "Hybrid mode: $HYBRID_MODE (samples=$HYBRID_LOCAL_SAMPLES, repair=$HYBRID_ENABLE_LOCAL_REPAIR, checked=$HYBRID_ACCEPT_CHECKED_LOCAL)" >&2

if [[ "$PREPARE_ONLY" == "1" ]]; then
  echo "PREPARE_ONLY=1 set; skipping docker build." >&2
  exit 0
fi

"$DOCKER_BIN" build \
  --platform linux/amd64 \
  -f "$BUILD_CONTEXT/Dockerfile.localmodel" \
  --build-arg "LOCAL_MODEL_FILE=$MODEL_BASENAME" \
  --build-arg "LOCAL_MODEL_POLICY=$LOCAL_MODEL_POLICY" \
  --build-arg "HYBRID_MODE=$HYBRID_MODE" \
  --build-arg "HYBRID_LOCAL_SAMPLES=$HYBRID_LOCAL_SAMPLES" \
  --build-arg "HYBRID_ENABLE_LOCAL_REPAIR=$HYBRID_ENABLE_LOCAL_REPAIR" \
  --build-arg "HYBRID_ACCEPT_CHECKED_LOCAL=$HYBRID_ACCEPT_CHECKED_LOCAL" \
  -t "$IMAGE_TAG" \
  "$BUILD_CONTEXT"
