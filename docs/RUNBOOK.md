# Runbook

## Stable image

Use `futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64`
on `linux/amd64`. It is tied to commit `53c4f85` and uses one remote attempt,
reasoning disabled, plain text, a universal 220-token cap, disabled cache, and
no repair/resampling/adjudication.

## Required runtime inputs

- mount a readable JSON task list at `/input/tasks.json`;
- mount a writable directory at `/output`;
- inject `FIREWORKS_API_KEY` and the authoritative competition
  `ALLOWED_MODELS` at runtime;
- never bake credentials or a local `.env` into the image.

```bash
mkdir -p input output
docker run --rm --platform linux/amd64 \
  --env-file .env \
  -v "$PWD/input:/input:ro" \
  -v "$PWD/output:/output" \
  futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64
```

Successful public output is an ordered JSON array with exactly `task_id` and a
string `answer`. Debug and decision records must use separate explicit paths.

## Source checks

```bash
python -m pip install -r requirements-dev.txt
PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider
ruff check tokentriage tests scripts paper/scripts
python scripts/check_docs_sync.py
python paper/scripts/validate_claims.py
git diff --check
```

## Local IO smoke

```bash
python -m tokentriage.main \
  --input examples/tasks.json \
  --output /tmp/tokentriage-results.json \
  --debug
```

Without credentials, remote-required rows remain schema-valid fallbacks; this
smoke checks IO and failure behavior, not remote accuracy.

## Failure handling

- Missing or malformed input fails before inference.
- A per-task failure leaves its initialized fallback row and allows later tasks
  to continue.
- Atomic checkpoints prevent partial JSON files.
- Deadline checks reserve 30 seconds for finalization.
- Provider errors are sanitized; never log authorization headers or credentials.

## Research profiles

A6, A6.1, M9, local GGUF, Gemma probes, dynamic caps, and multi-call candidates
are research records only. Do not enable or describe them as the stable release.

## Local super-router research workflow

Builds must keep upstream raw data out of Git and Docker:

```bash
python3 scripts/build_knowledge_base.py --download --verify
python3 scripts/generate_super_router_benchmarks.py --verify
python3 scripts/audit_benchmark_integrity.py
python3 scripts/calibrate_local_acceptance.py
python3 scripts/evaluate_super_router.py
```

Runtime flags are:

```text
SUPER_ROUTER_ENABLED=true
SUPER_ROUTER_EXACT_ENABLED=true
SUPER_ROUTER_KNOWLEDGE_ENABLED=true
SUPER_ROUTER_KNOWLEDGE_PATH=/app/knowledge/normalized/super_router.sqlite
```

The research Dockerfile includes only the normalized SQLite file, source manifest,
license notices, attribution, and runtime code. It excludes raw data, benchmarks,
expected answers, tests, reports, output, Git metadata, and credentials.

Do not run sealed evaluation with `scripts/evaluate_super_router.py`. The sealed bundle
requires a frozen candidate manifest and the dedicated one-pass runner. If credentials or
`ALLOWED_MODELS` are absent, record remote candidates as unavailable; never substitute an
endpoint-visible or hard-coded model.

## Generalization tournament research workflow

This workflow is isolated from production and does not run a consumed seal:

```bash
python3 scripts/run_generalization_tournament.py audit
python3 scripts/run_generalization_tournament.py validate-manifest
python3 scripts/run_generalization_tournament.py local-eval
python3 -m pytest -q -p no:cacheprovider
```

External `local-eval` runs must pass runtime-only `task_id`/`prompt` rows to the candidate;
keys stay in the external controller. Never rerun the consumed corrected 110-task seal.
Remote role experiments require a nonempty exact runtime `ALLOWED_MODELS` intersection and
returned usage metadata. See `reports/GENERALIZATION_TOURNAMENT_PLAN.md` for freeze and stop
rules.
