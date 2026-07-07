# Runbook

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

## Run example

```bash
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
cat /tmp/results.json
```

## Track 1 IO contract

The official harness reads a JSON array from `/input/tasks.json`:

```json
[
  {"task_id": "t1", "prompt": "Summarise this in one sentence: ..."}
]
```

TokenTriage writes a JSON array to `/output/results.json`:

```json
[
  {"task_id": "t1", "answer": "..."}
]
```

Local fixtures may still use wrapper objects such as `{ "tasks": [...] }` and legacy
identifier keys such as `id`, but `task_id` wins when present and all public results
emit `task_id`.

## Run eval

```bash
python -m tokentriage.eval.run_eval --input examples/tasks.json
```

## Docker

```bash
docker build -t tokentriage-agent .
mkdir -p output
docker run --rm \
  -v "$PWD/examples:/input:ro" \
  -v "$PWD/output:/output" \
  --env-file .env.example \
  tokentriage-agent
cat output/results.json
```

## Fireworks setup

1. Set `FIREWORKS_API_KEY` in `.env` or runner secrets.
2. Set `ALLOWED_MODELS` if the hackathon runner provides it.
3. Keep `ALLOW_REMOTE=true` for scoring.
4. Use debug mode locally to inspect routes, but disable debug metadata for final submission unless allowed.

## Troubleshooting

### Output file is missing

Check that the output directory exists and is writable:

```bash
mkdir -p output
```

### Remote calls are not happening

Check:

```bash
echo "$ALLOW_REMOTE"
echo "$FIREWORKS_API_KEY" | wc -c
echo "$ALLOWED_MODELS"
```

Do not print the full API key.

### Accuracy dropped after threshold tuning

Revert threshold changes, add failure examples to `docs/EVAL_REPORT.md`, and add verifier checks before trying lower thresholds again.
