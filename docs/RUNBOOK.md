# Production Runbook

## Submitted artifact

```text
futurecontingents/tokentriage-agent:final
```

OCI index digest:

```text
sha256:7aa408f8e39d4559ca69ca71b83e75d04f3b4f01ab24ce38e2191004bd8909fc
```

Pull explicitly for the evaluator platform:

```bash
docker pull --platform linux/amd64 futurecontingents/tokentriage-agent:final
```

## Required runtime inputs

- readable task JSON at `/input/tasks.json`;
- writable `/output` directory;
- `FIREWORKS_API_KEY` injected at runtime;
- `FIREWORKS_BASE_URL` injected at runtime; and
- authoritative runtime `ALLOWED_MODELS` injected by the evaluator.

Never bake `.env`, a default model, a static allowlist, or credentials into the image.

## Evaluator-style run

```bash
mkdir -p input output

docker run --rm --platform linux/amd64 \
  --cpus=2 --memory=4g \
  --env-file .env \
  -v "$PWD/input/tasks.json:/input/tasks.json:ro" \
  -v "$PWD/output:/output" \
  futurecontingents/tokentriage-agent:final
```

Validate the public output:

```bash
python -m json.tool output/results.json
```

Each row must have exactly:

```json
{"task_id":"...","answer":"..."}
```

## Runtime behavior

- `PRODUCTION_ARCHITECTURE=a2` is the image default.
- The registry is reconstructed from `ALLOWED_MODELS` at process start.
- The primary model is selected by semantic-parser capability, not by exact name.
- Normal tasks make one Fireworks call.
- A retryable provider failure may make one additional A2 parser call.
- Direct JSON and safe arithmetic are executed locally.
- Every task starts with a durable non-empty fallback checkpoint.
- Public answers are atomically rewritten as strings.

## Failure behavior

- Invalid input fails before inference and does not leave corrupt output.
- Missing authorization produces controlled non-empty fallback rows.
- Provider exceptions are isolated per task.
- If another allowed model exists, a retry excludes the failed model ID.
- If no alternate exists, the same authorized model may be retried once.
- A double remote failure never removes a task ID or emits an empty answer.
- Finalization reserves 30 seconds to preserve a valid JSON file.

## Source verification

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m ruff check tokentriage tests scripts
python scripts/check_docs_sync.py
git diff --check
```

Unit tests never make live provider calls.

## Security verification

Before rebuilding or republishing:

```bash
git ls-files | grep -E '(^|/)(\.env|.*\.(pem|key))$' && exit 1 || true
docker image inspect futurecontingents/tokentriage-agent:final
```

The submitted image excludes tests, benchmark keys, reports, research datasets, generated
output, model files, local paths, credentials, and Git metadata.

## Research boundary

Do not enable historical A0/A1/A3/A4/A5/A6/M9, local GGUF, model judge, super-router, or
whole-request tournament profiles when reproducing the submitted image. Their records are
archived at [`reports/archive/`](../reports/archive/README.md).
