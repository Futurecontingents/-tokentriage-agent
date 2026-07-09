# TokenTriage Agent Submission

## Title

TokenTriage Agent: Router-First Token-Efficient Task Solving

License: MIT.

## Short Description

TokenTriage Agent is a router-first AI agent that solves structured tasks locally
when safe and escalates to Fireworks when remote inference is needed to protect
accuracy.

## Long Description

Remote LLMs are powerful, but many benchmark tasks are structured enough to solve locally with deterministic logic, exact caching, and validation. TokenTriage Agent places a routing layer in front of remote inference. The router classifies each task, assesses risk, tries safe local deterministic modules first, verifies candidate answers, and calls Fireworks when the local path cannot produce a sufficiently reliable answer.

TokenTriage is not claiming that deterministic solvers are generally stronger than LLMs. The project demonstrates that routing can avoid unnecessary remote inference for structured tasks while preserving accuracy on the provided fixture suite.

## Architecture Summary

```text
Task JSON
  -> IO normalization
  -> feature extraction
  -> task classification
  -> risk assessment
  -> route policy
  -> exact cache / deterministic solver / optional local GGUF / optional Gemma judge / Fireworks fallback
  -> verifier
  -> public result JSON
```

The public output contract stays minimal by default:

```json
[
  {"task_id": "example", "answer": "final answer"}
]
```

Metrics, route decisions, failure reports, and calibration reports are opt-in artifacts written separately from public result files.

## How to Run

Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

Run tests:

```bash
.venv/bin/python -m pytest
```

Run the router on the extended local fixture:

```bash
.venv/bin/python -m tokentriage.eval.run_eval \
  --input examples/tasks_extended.json \
  --mode router \
  --metrics-output output/router_final_metrics.json \
  --decision-log-output output/router_final_decisions.jsonl \
  --failure-report-output output/router_final_failures.json \
  --calibration-output output/router_final_calibration.json
```

Generate a public submission-shaped JSON file:

```bash
.venv/bin/python -m tokentriage.main \
  --input examples/tasks_extended.json \
  --output output/submission_router_extended.json \
  --mode router
```

Build and run the final Docker harness:

```bash
docker build --platform linux/amd64 -t futurecontingents/tokentriage-agent:v2 .
mkdir -p output
docker run --rm \
  --platform linux/amd64 \
  -v "$PWD/examples:/input:ro" \
  -v "$PWD/output:/output" \
  futurecontingents/tokentriage-agent:v2
```

The container reads `/input/tasks.json`, writes `/output/results.json`, and exits
0 on success. The submitted image does not require `.env`; Fireworks credentials,
base URL, and allowed models are read from environment variables when provided.
The image also remains valid in local-only / zero-Fireworks mode when those
variables are absent.

Run the Fireworks `remote_all` baseline when credentials are available:

```bash
.venv/bin/python -m tokentriage.eval.run_eval \
  --input examples/tasks.json \
  --mode remote_all \
  --metrics-output output/remote_all_real_metrics.json \
  --decision-log-output output/remote_all_real_decisions.jsonl \
  --failure-report-output output/remote_all_real_failures.json \
  --calibration-output output/remote_all_real_calibration.json
```

Required Fireworks environment variables:

- `FIREWORKS_API_KEY`
- `FIREWORKS_BASE_URL=https://api.fireworks.ai/inference/v1`
- `ALLOWED_MODELS`
- optional `FIREWORKS_MODEL`

For final scoring, no hardcoded model is required. If `FIREWORKS_MODEL` is empty,
the router chooses a task-appropriate model from `ALLOWED_MODELS` and falls back
to the first allowed model. If `FIREWORKS_MODEL` is set while `ALLOWED_MODELS` is
also set, the explicit model must appear in the allowed list. Do not commit `.env`.

Default router strategy:

- `ROUTER_STRATEGY=accuracy_first` for the submitted image.
- `ROUTER_STRATEGY=token_first` only for local token-thrift experiments.

Optional local GGUF env for a dedicated local-model image:

- `ENABLE_LOCAL_GGUF=1`
- `LOCAL_MODEL_PROVIDER=gguf`
- `LOCAL_MODEL_POLICY=phi_strong`
- `LOCAL_MODEL_PATH=/app/models/Phi-3.5-mini-instruct-Q4_K_M.gguf`
- `LOCAL_POLICY_CONFIG=/app/configs/local_model_policy.example.json`

The normal no-model image remains the safer baseline. The local-model image must
be built with exactly one selected GGUF using `scripts/build_local_model_image.sh`.

## Track 1 Compliance Notes

- `/input/tasks.json` is read on startup and `/output/results.json` is written on success.
- Public output stays exactly `[{\"task_id\": \"...\", \"answer\": \"...\"}]`.
- The container exits `0` on success.
- No `.env` file is required in the submission image.
- Fireworks credentials are read only from environment variables.
- All remote calls use `FIREWORKS_BASE_URL`.
- Allowed models are read from `ALLOWED_MODELS`, and no hardcoded final-scoring model is required.
- There is no hardcoded task-answer or `task_id` branch.
- The runtime is intended to fit the 10-minute / 4GB RAM / 2 vCPU envelope.
- Local-only operation remains valid when Fireworks is unavailable.
- Model weights, `.env`, generated outputs, and caches are not committed.
- Local benchmark reports are proxy benchmarks, not hidden leaderboard claims.

## Docker Tags

Use explicit tags:

```bash
git tag submission-v2
docker build --platform linux/amd64 -t futurecontingents/tokentriage-agent:v2 .
docker push futurecontingents/tokentriage-agent:v2
```

For the local-model candidate:

```bash
SELECTED_LOCAL_MODEL_PATH=models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
IMAGE_TAG=futurecontingents/tokentriage-agent:v2-localmodel \
scripts/build_local_model_image.sh
docker push futurecontingents/tokentriage-agent:v2-localmodel
```

Do not submit or push `latest` without also recording the immutable tag used for
that scoring attempt.

## Gemma Judge Story

Gemma-via-Fireworks is used only as an optional judge/repair/arbitration layer
when an allowed Gemma model is present in `ALLOWED_MODELS`. It can verify a local
candidate, repair compact output format, or arbitrate multiple local candidates.
If Gemma is unavailable or malformed, the router skips it and continues to the
regular Fireworks fallback path.

## lablab Fields To Update

- GitHub repository URL.
- Exact Docker image tag.
- Project title.
- Short description.
- Long description.
- License: MIT.
- Video demo.
- Cover image.
- Pitch deck if required.
- Post-score notes: accuracy, token count, Docker tag, and git tag.

## Evaluation Summary

Local fixture results:

- `examples/tasks.json`, `router`/`local_only`: 6/6 exact-match accuracy, 0 remote calls.
- `examples/tasks_extended.json`, `router`: 45/46 exact-match accuracy, 0 successful remote calls.
- `examples/tasks_hidden_style.json`, `router --allow-remote` with blank Fireworks env: 21/36 exact-match accuracy, 15 controlled `remote_unavailable` decisions.
- The unresolved extended fixture item is an intentionally unknown/mixed task that lacks enough local information.

Capability coverage:

1. factual knowledge;
2. math reasoning;
3. sentiment classification;
4. summarization;
5. named entity recognition;
6. code debugging;
7. logical reasoning;
8. code generation.

Credentialed Fireworks baseline:

- Dataset: `examples/tasks.json`
- Mode: `remote_all`
- Model: `accounts/fireworks/models/kimi-k2p6`
- Remote calls: 6
- Provider-reported total tokens: 1115
- Exact-match accuracy: 1/6 = 16.67%

The Fireworks exact-match baseline should be read as a cost and formatting baseline, not a final conclusion about model quality. Some remote answers can be semantically useful while still failing strict fixture exact-match checks.

Official hidden leaderboard accuracy must be measured by the platform evaluator.

## Honest Limitations

- The local fixture suite is synthetic and not a substitute for hidden benchmark evaluation.
- Deterministic solvers cover structured patterns; they are not general reasoning engines.
- The current remote parser is intentionally compact and needs stronger schema-constrained retry behavior.
- Optional local GGUF inference is available, but it is disabled by default and should be enabled only after benchmark evidence shows it fits the 4GB/2 vCPU/10 minute target.
- Threshold tuning should wait for more credentialed and platform-evaluator evidence.
- Hidden-style local fixture results are calibration signals, not hidden leaderboard claims.

## Future Work

- Add schema-constrained Fireworks response parsing and retry logic.
- Benchmark the dedicated local-model Docker image and enable at most one proven
  model in a final image variant.
- Calibrate the optional Gemma judge/repair layer against credentialed eval runs.
- Tune route policy thresholds using the credentialed `remote_all` baseline and platform feedback.
- Add more hidden-like synthetic and adversarial fixtures.
- Train a lightweight router classifier from route decision logs.

## Links

- GitHub repo URL: TODO
- Pitch deck: TODO
- Video demo: TODO
