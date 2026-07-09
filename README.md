# TokenTriage Agent

A router-first AI agent that solves structured tasks locally and escalates to Fireworks only when remote inference is needed.

TokenTriage Agent is a Track 1 hybrid token-efficient routing project for the AMD Developer Hackathon: ACT II. It is designed as a routing architecture, not as a claim that deterministic local solvers are generally stronger than remote LLMs.

## Problem

Remote LLM calls are powerful, but they can be unnecessary, slow, and costly for structured tasks such as arithmetic, formatting, entity extraction, sentiment labels, and small schema-bound outputs. A benchmark runner that sends every task to a remote model can spend tokens on work that local deterministic modules can already solve safely.

## Solution

TokenTriage adds a routing layer in front of remote inference:

```text
user task
  -> IO normalization
  -> feature extraction and task classification
  -> route policy
  -> exact cache, deterministic solver, or Fireworks fallback
  -> final answer
```

The intended default is local-first:

1. Normalize the task and infer task type.
2. Check the exact cache.
3. Try deterministic local solvers when the task is structured and verifiable.
4. Verify the candidate answer with task-type-specific checks.
5. Escalate to Fireworks only when local confidence is too low or no safe local answer exists.

## Modes

`router` is the normal local-first cascade. It uses cache and deterministic solvers first, then falls back to Fireworks when remote inference is enabled and needed.

```bash
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --mode router
```

`local_only` disables Fireworks and is useful for zero-remote-token development checks.

```bash
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --mode local_only
```

`remote_all` sends every task directly to Fireworks through the centralized provider. This is a cost and quality baseline for comparison with the router, not a token-saving mode.

```bash
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode remote_all
```

## Official Output Contract

Public output JSON contains only `task_id` and `answer` unless debug/report outputs are explicitly requested:

```json
[
  {"task_id": "t1", "answer": "4"}
]
```

Debug metadata is opt-in with `--debug` or `INCLUDE_DEBUG_METADATA=true`. Eval diagnostics are written to separate requested files such as metrics JSON, decision JSONL, failure reports, and calibration reports.

## Fireworks Setup

Create a local `.env` if needed, but do not commit it.

```bash
cp .env.example .env
```

Variables for credentialed Fireworks runs:

| Variable | Example |
|---|---|
| `FIREWORKS_API_KEY` | Set in local environment or runner secret. |
| `FIREWORKS_BASE_URL` | `https://api.fireworks.ai/inference/v1` |
| `ALLOWED_MODELS` | Comma-separated model list supplied by the runner. |
| `FIREWORKS_MODEL` | Optional explicit override, for example `accounts/fireworks/models/kimi-k2p6`. |

For final scoring, no hardcoded model is required. If `FIREWORKS_MODEL` is empty
and `ALLOWED_MODELS` is set, TokenTriage uses the first allowed model. If remote
env vars are absent, the router still runs locally and returns controlled
unavailable results for tasks that need remote fallback.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

Run the router locally:

```bash
.venv/bin/python -m tokentriage.eval.run_eval \
  --input examples/tasks_extended.json \
  --mode router \
  --metrics-output output/router_final_metrics.json \
  --decision-log-output output/router_final_decisions.jsonl \
  --failure-report-output output/router_final_failures.json \
  --calibration-output output/router_final_calibration.json
```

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

Generate a public submission-shaped output file from the extended fixture:

```bash
.venv/bin/python -m tokentriage.main \
  --input examples/tasks_extended.json \
  --output output/submission_router_extended.json \
  --mode router
```

## Results

These are local fixture results, not hidden leaderboard results. Official accuracy must be measured by the platform evaluator.

| Dataset | Mode | Accuracy | Remote calls | Notes |
|---|---|---:|---:|---|
| `examples/tasks.json` | `router` / `local_only` | 6/6 = 100.00% | 0 | Small synthetic fixture, all tasks locally solvable after TASK-006. |
| `examples/tasks_extended.json` | `router` | 45/46 = 97.83% | 0 successful calls | Extended synthetic fixture; one unknown/mixed task remained unresolved when remote inference was unavailable. |
| `examples/tasks.json` | `remote_all` with Fireworks | 1/6 = 16.67% | 6 | Real baseline with `accounts/fireworks/models/kimi-k2p6`; provider-reported total tokens: 1115. |

The `remote_all` exact-match score should be interpreted carefully. The low local exact-match accuracy in this small fixture is largely an output-contract and formatting mismatch signal, not proof that the remote model is weak. The router's result shows that structured tasks can often avoid unnecessary remote inference when local deterministic answers are safe and verifiable.

Correct positioning:

> On our synthetic/extended fixture suite, the router solved 45/46 tasks with deterministic local modules and did not need remote inference for locally solvable tasks.

TokenTriage is not claiming that deterministic solvers are generally stronger than LLMs. The project demonstrates that routing can avoid unnecessary remote inference for structured tasks while preserving accuracy on the provided fixture suite.

## Repository Artifacts

Eval runs can produce:

- aggregate metrics JSON with accuracy, routes, and token counters;
- route decision JSONL records with solver, route, model, and token usage fields;
- failure analysis JSON with incorrect and unavailable task IDs;
- calibration JSON with task-type and route-level summaries;
- public result JSON with only `task_id` and `answer`.

The `output/` directory is ignored by git. Generated eval artifacts and submission-shaped JSON files should be regenerated from commands instead of committed unless the competition explicitly asks for them.

## Docker

Final harness behavior:

- the container reads `/input/tasks.json` on startup;
- the container writes `/output/results.json`;
- the output schema is exactly a JSON array of `{"task_id": "...", "answer": "..."}` objects by default;
- success exits with code 0;
- no `.env` file is required in the submitted image;
- Fireworks credentials and model lists are read only from environment variables;
- local-only / zero-Fireworks-call operation remains valid when credentials are absent.

```bash
docker build -t tokentriage-agent .
mkdir -p output
docker run --rm \
  -v "$PWD/examples:/input:ro" \
  -v "$PWD/output:/output" \
  tokentriage-agent
```

By default, the container reads `/input/tasks.json` and writes `/output/results.json`.

To run with Fireworks in an environment that provides credentials:

```bash
docker run --rm \
  -v "$PWD/examples:/input:ro" \
  -v "$PWD/output:/output" \
  -e FIREWORKS_API_KEY \
  -e FIREWORKS_BASE_URL \
  -e ALLOWED_MODELS \
  tokentriage-agent
```

## Capability Coverage

The repository includes local/router coverage for the eight Track 1 categories:

1. factual knowledge;
2. math reasoning;
3. sentiment classification;
4. summarization;
5. named entity recognition;
6. code debugging;
7. logical reasoning;
8. code generation.

## Development Workflow

Before meaningful code or behavior changes, read:

1. `AGENTS.md`
2. `docs/PROJECT_BRIEF.md`
3. `docs/ARCHITECTURE.md`
4. `docs/TASKS.md`
5. `docs/DECISIONS.md`
6. `docs/EVAL_REPORT.md`

Useful commands:

```bash
make test
make lint
make eval
.venv/bin/python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
```

## Submission Notes

The hidden leaderboard is the authoritative measurement. Local fixtures are useful for regression testing and route calibration, but they should not be presented as hidden benchmark performance.
