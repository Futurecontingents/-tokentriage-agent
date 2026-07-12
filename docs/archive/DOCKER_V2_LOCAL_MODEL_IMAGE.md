# Docker V2 Local Model Image

The default Docker image stays small and does not include GGUF weights or
`llama-cpp-python`. Use the dedicated local-model workflow only when preparing a
v2 candidate that intentionally bundles one selected model.

## Selected Model

Current selected candidate:

```text
models/Phi-3.5-mini-instruct-Q4_K_M.gguf
```

Reason: Phi `phi_one_shot` tied Phi self-consistency on hard-16 and prior hard-32
accuracy while staying faster.

## Build

```bash
SELECTED_LOCAL_MODEL_PATH=models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
IMAGE_TAG=futurecontingents/tokentriage-agent:v2-localmodel \
scripts/build_local_model_image.sh
```

The script:

1. requires `SELECTED_LOCAL_MODEL_PATH`;
2. creates a temporary build context under `.docker_build_localmodel_tmp`;
3. copies source files while excluding `.env`, caches, `output/`, and all model files;
4. copies exactly the selected GGUF into `models/`;
5. builds with `Dockerfile.localmodel`;
6. removes the temporary context unless `KEEP_TEMP_CONTEXT=1`.

## Stress Test

```bash
docker run --rm \
  --platform linux/amd64 \
  --memory=4g \
  --cpus=2 \
  -v "$PWD/benchmarks:/app/benchmarks:ro" \
  -v "$PWD/output:/app/output" \
  futurecontingents/tokentriage-agent:v2-localmodel \
  python scripts/benchmark_model_strategies.py \
    --tasks benchmarks/hard_model_benchmark_tasks_32.json \
    --strategy phi_one_shot \
    --model-path /app/models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
    --output output/docker_v2_phi_one_shot_hard32.json \
    --n-ctx 1024 \
    --threads 2 \
    --max-tokens 64 \
    --timeout-s 20 \
    --progress-every 1
```

## Push

Do not push automatically from Codex. After local validation:

```bash
docker push futurecontingents/tokentriage-agent:v2-localmodel
```

Record the exact git commit, git tag, Docker tag, image size, local stress result,
and leaderboard result.
