# Evaluation Report

Use this file to record every meaningful router/verifier change.

## Metrics

| Metric | Meaning |
|---|---|
| `accuracy` | Fraction of tasks matching expected answers in local eval. |
| `remote_call_rate` | Remote calls / total tasks. |
| `remote_input_tokens_est` | Approximate input tokens sent to Fireworks. |
| `remote_output_tokens_est` | Approximate output tokens returned by Fireworks. |
| `invalid_output_rate` | Outputs rejected by schema/format checks. |
| `tokens_per_correct_answer` | Remote tokens divided by correct answers. |
| `estimated_total_tokens` | Local heuristic estimate for prompt + answer volume. |
| `remote_total_tokens` | Provider-reported remote tokens when available; zero for dry-run unavailable tasks. |
| `controlled_unavailable_count` | Tasks that returned a controlled unavailable result instead of crashing. |
| `routes_breakdown` | Count of selected route categories from decision logs. |
| `calibration.suggested_next_actions` | Heuristic next action per task type; not proof of remote quality. |

Eval fixtures may use `expected_answer`, `expected`, or `answer` as local-only
labels. Public output remains `task_id` and `answer`.

## Baseline table

| Date | Version | Dataset | Accuracy | Remote call rate | Remote tokens est. | Notes |
|---|---|---|---:|---:|---:|---|
| 2026-07-07 | 0.1.0 scaffold | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Local-only run: 5/6 correct; factual QA needs Fireworks or real local model. |
| 2026-07-07 | TASK-002 IO contract | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Re-run after official `task_id` fixture/output alignment; routing metrics unchanged. |
| 2026-07-07 | TASK-003 `router` mode | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | 5/6 correct; no remote fallback because no Fireworks credentials/model configured. |
| 2026-07-07 | TASK-003 `local_only` mode | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | 5/6 correct; Fireworks provider is skipped. |
| 2026-07-07 | TASK-003 `remote_all` dry-run | `examples/tasks.json` | 0.0000 | 0.0000 | 0 | No Fireworks credentials/model used; 6/6 controlled `remote_unavailable`; real remote_all baseline pending API-backed eval. |
| 2026-07-07 | TASK-004 `router` metrics | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Estimated total tokens 138; routes: deterministic=5, remote_unavailable=1. |
| 2026-07-07 | TASK-004 `local_only` metrics | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Estimated total tokens 138; routes: deterministic=5, local_unavailable=1. |
| 2026-07-07 | TASK-004 `remote_all` dry-run metrics | `examples/tasks.json` | 0.0000 | 0.0000 | 0 | Estimated input tokens 103; 6/6 controlled `remote_unavailable`; real remote usage pending credentialed eval. |
| 2026-07-07 | TASK-005 `router` calibration | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Unavailable rate 0.1667; factual_qa suggested action: force remote fallback; other local-covered types: keep deterministic; all need more fixtures. |
| 2026-07-07 | TASK-005 `local_only` calibration | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Same accuracy as router; factual_qa remains local_unavailable and candidate for fallback. |
| 2026-07-07 | TASK-005 `remote_all` dry-run calibration | `examples/tasks.json` | 0.0000 | 0.0000 | 0 | 6/6 unavailable because Fireworks env was intentionally blank; suggested action is configure Fireworks credentials, not a real quality claim. |
| 2026-07-07 | TASK-006 `router` local solver pass | `examples/tasks.json` | 1.0000 | 0.0000 | 0 | 6/6 correct; routes: deterministic=6. Jane Austen factual QA now answered by tiny local known-facts fixture. |
| 2026-07-07 | TASK-006 `local_only` local solver pass | `examples/tasks.json` | 1.0000 | 0.0000 | 0 | 6/6 correct; routes: deterministic=6; no Fireworks call. |
| 2026-07-07 | TASK-006 `remote_all` dry-run | `examples/tasks.json` | 0.0000 | 0.0000 | 0 | Fireworks env intentionally blank; 6/6 controlled `remote_unavailable`; no real provider quality claim. |
| 2026-07-07 | TASK-006 `router` extended calibration | `examples/tasks_extended.json` | 0.9778 | 0.0000 | 0 | 44/45 correct; routes: deterministic=43, cache=1, remote_unavailable=1. Unknown mixed task remains remote candidate. |
| 2026-07-07 | TASK-006 `local_only` extended calibration | `examples/tasks_extended.json` | 0.9778 | 0.0000 | 0 | 44/45 correct; routes: deterministic=43, cache=1, local_unavailable=1. |
| 2026-07-07 | TASK-006 `remote_all` extended dry-run | `examples/tasks_extended.json` | 0.0000 | 0.0000 | 0 | Fireworks env intentionally blank; 45/45 controlled `remote_unavailable`; no network call. |

## Remote-all baseline

`remote_all` is the cost/quality upper-bound comparison mode. It routes every task
directly to Fireworks when `FIREWORKS_API_KEY`, `FIREWORKS_BASE_URL`, and
`ALLOWED_MODELS` or `FIREWORKS_MODEL` are configured. Without those env vars, local
eval returns controlled `remote_unavailable` dry-run results and records zero real
remote calls. Actual remote accuracy and token cost are pending a credentialed run.

## Failure examples

| Date | Task ID | Type | Route | Expected | Actual | Diagnosis | Follow-up task |
|---|---|---|---|---|---|---|---|
| 2026-07-07 | ext-mixed-004 | unknown | remote_unavailable/local_unavailable | requires_remote | empty | Prompt intentionally lacks enough local information; should be handled by real remote fallback or left unavailable in local-only. | TASK-007 |

## Threshold changes

| Date | Task type | Old | New | Evidence | Decision |
|---|---|---:|---:|---|---|
| 2026-07-07 | all | — | defaults | Conservative initial policy. | accepted |

## Eval commands

```bash
pytest
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode local_only
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode remote_all
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router --metrics-output output/router_metrics.json --decision-log-output output/router_decisions.jsonl
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router --metrics-output output/router_metrics.json --decision-log-output output/router_decisions.jsonl --failure-report-output output/router_failures.json --calibration-output output/router_calibration.json
python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode router --metrics-output output/router_extended_metrics.json --decision-log-output output/router_extended_decisions.jsonl --failure-report-output output/router_extended_failures.json --calibration-output output/router_extended_calibration.json
python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode local_only --metrics-output output/local_only_extended_metrics.json --decision-log-output output/local_only_extended_decisions.jsonl --failure-report-output output/local_only_extended_failures.json --calibration-output output/local_only_extended_calibration.json
python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode remote_all --metrics-output output/remote_all_extended_metrics.json --decision-log-output output/remote_all_extended_decisions.jsonl --failure-report-output output/remote_all_extended_failures.json --calibration-output output/remote_all_extended_calibration.json
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
```

## Extended fixture distribution

`examples/tasks_extended.json` contains 45 synthetic tasks:

- math: 8
- formatting: 6
- sentiment: 5
- NER: 5
- factual_qa: 5
- summarization: 4
- code_debug: 4
- logic: 4
- unknown/mixed: 4
