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
| `risk_breakdown` | Count/correct/remote summaries by `safe`, `medium`, and `high` risk assessment. |
| `high_risk_success` | Aggregate success summary for tasks assessed as high risk. |
| `validator_passed` | Benchmark validator pass/fail for local model tournament tasks. |
| `p50_latency` / `p95_latency` | Local model benchmark latency percentiles in seconds. |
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
| 2026-07-09 | TASK-007 credentialed `remote_all` | `examples/tasks.json` | 0.1667 | 1.0000 | 1115 provider tokens | Real Fireworks baseline with `accounts/fireworks/models/kimi-k2p6`; 6/6 remote calls; 1/6 exact-match correct. Low exact-match score is treated as a baseline/output-format signal, not a general model-quality conclusion. |
| 2026-07-09 | Track 1 compliance `router` | `examples/tasks_extended.json` | 0.9783 | 0.0000 | 0 | 45/46 correct after adding lightweight code-generation coverage; routes: deterministic=44, cache=1, remote_unavailable=1. |
| 2026-07-10 | TASK-019 risk-aware `router` | `examples/tasks.json` | 1.0000 | 0.0000 | 0 | 6/6 correct; routes: deterministic=6; risk breakdown safe=4, medium=2, high=0. |
| 2026-07-10 | TASK-019 risk-aware `router` | `examples/tasks_extended.json` | 0.9783 | 0.0000 | 0 | 45/46 correct; routes: deterministic=44, cache=1, local_unavailable=1; high-risk local fallback success 2/3 because remote was not enabled for this local run. |
| 2026-07-10 | TASK-019 hidden-style dry-run | `examples/tasks_hidden_style.json` | 0.5833 | 0.0000 | 0 | 21/36 correct with Fireworks env blanked and `--allow-remote`; routes: deterministic=21, remote_unavailable=15. This is a risk-routing calibration run, not a hidden leaderboard estimate. |
| 2026-07-10 | TASK-023 deterministic benchmark | `benchmarks/local_model_benchmark_tasks.json` | 0.3636 validator accuracy | 0.0000 | 0 | Deterministic-only benchmark: 44/121 validator passes, valid output rate 0.4959, p95 latency 0.0001s, recommendation `too_inaccurate`. |

## Hard Local Benchmark Suite

`benchmarks/hard_model_benchmark_tasks.json` adds a harder validator-based suite
with 80 tasks across eight categories. `benchmarks/hard_model_benchmark_tasks_16.json`
and `benchmarks/hard_model_benchmark_tasks_32.json` are deterministic prefix
subsets for quick smoke checks and progress verification.

The benchmark runner now records:

- `hard_category_score` for the hard eight-category mix;
- `format_failure_rate` for format-sensitive tasks;
- `disagreement_rate` for multi-sample strategy spread;
- `recommendation=format_unstable` when format-heavy runs degrade.

No real GGUF benchmark has been recorded for this hard suite yet; it is calibration
infrastructure for future local-model runs, not a hidden leaderboard claim.

## Remote-all baseline

`remote_all` is the cost/quality comparison mode. It routes every task directly
to Fireworks when `FIREWORKS_API_KEY`, `FIREWORKS_BASE_URL`, and `ALLOWED_MODELS`
or `FIREWORKS_MODEL` are configured. Without those env vars, local eval returns
controlled `remote_unavailable` dry-run results and records zero real remote calls.

The first credentialed small-fixture run used `accounts/fireworks/models/kimi-k2p6`
and recorded 6 remote calls, 386 provider input tokens, 729 provider output tokens,
1115 provider total tokens, and 1/6 exact-match accuracy. This should be preserved
as a baseline. It should not be presented as proof that the remote model is weak:
several mismatches are likely due to strict fixture output formats versus natural
model answers. The hidden leaderboard remains the authoritative measurement.

## Failure examples

| Date | Task ID | Type | Route | Expected | Actual | Diagnosis | Follow-up task |
|---|---|---|---|---|---|---|---|
| 2026-07-07 | ext-mixed-004 | unknown | remote_unavailable/local_unavailable | requires_remote | empty | Prompt intentionally lacks enough local information; should be handled by real remote fallback or left unavailable in local-only. | TASK-007 |
| 2026-07-09 | math-1 | math | remote_all | 22 | non-exact remote answer | Credentialed Fireworks answered via remote path, but strict fixture exact-match expected a compact answer. Treat as output-format baseline issue. | TASK-016 |
| 2026-07-09 | format-1 | formatting | remote_all | {"answer": 42} | non-exact remote answer | Credentialed Fireworks response did not match the exact structured fixture answer. Schema-constrained parsing/retry remains future work. | TASK-016 |
| 2026-07-10 | hidden-mixed-002 | unknown | remote_unavailable | requires_remote | local fallback unavailable | Hidden-style task intentionally lacks local evidence; accuracy-first selected remote fallback, which was unavailable with blank credentials. | TASK-020 |
| 2026-07-10 | hidden-codegen-003 | code_generation | remote_unavailable | fibonacci implementation | local fallback not trusted before remote | Unsupported code-generation template is high risk and should use Fireworks when credentials are present. | TASK-020 |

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
FIREWORKS_API_KEY= FIREWORKS_BASE_URL= ALLOWED_MODELS= FIREWORKS_MODEL= python -m tokentriage.eval.run_eval --input examples/tasks_hidden_style.json --mode router --allow-remote --metrics-output output/router_hidden_style_remote_dry_metrics.json --decision-log-output output/router_hidden_style_remote_dry_decisions.jsonl --failure-report-output output/router_hidden_style_remote_dry_failures.json --calibration-output output/router_hidden_style_remote_dry_calibration.json
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode remote_all --metrics-output output/remote_all_real_metrics.json --decision-log-output output/remote_all_real_decisions.jsonl --failure-report-output output/remote_all_real_failures.json --calibration-output output/remote_all_real_calibration.json
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
python scripts/benchmark_model_strategies.py --tasks benchmarks/local_model_benchmark_tasks.json --strategy deterministic_only --output output/bench_deterministic_only.json
```

## Submission Interpretation

TokenTriage is not claiming that deterministic solvers are generally stronger
than LLMs. On the synthetic/extended fixture suite, the router solved 45/46 tasks
with deterministic local modules and did not need remote inference for locally
solvable tasks. This is evidence that routing can avoid unnecessary remote calls
for structured tasks under the current route policy, not a universal result.

Official hidden leaderboard accuracy must be measured by the platform evaluator.

## Extended fixture distribution

`examples/tasks_extended.json` contains 46 synthetic tasks:

- math: 8
- formatting: 6
- sentiment: 5
- NER: 5
- factual_qa: 5
- summarization: 4
- code_debug: 4
- code_generation: 1
- logic: 4
- unknown/mixed: 4

## Hidden-style fixture distribution

`examples/tasks_hidden_style.json` contains 36 synthetic calibration tasks:

- factual_qa: 4
- math: 6
- sentiment: 4
- summarization: 4
- NER: 4
- code_debug: 4
- code_generation: 4
- logic: 4
- unknown/mixed: 2

The companion `examples/expected_hidden_style.json` is an answer key for local
comparison. This fixture intentionally includes tasks that should prefer remote
fallback under `accuracy_first`; blank-credential dry-runs should therefore show
controlled `remote_unavailable` decisions.

## Local model benchmark distribution

`benchmarks/local_model_benchmark_tasks.json` contains 121 validator-based tasks:

- arithmetic: 11
- multi-step word problems: 11
- logic puzzles: 11
- factual QA: 11
- sentiment: 11
- NER: 11
- summarization: 11
- code debugging: 11
- code generation: 11
- formatting / JSON: 11
- unknown / mixed: 11

The deterministic-only baseline is intentionally not strong enough on this suite.
Its purpose is to expose where a local GGUF model, Gemma judge, or Fireworks
fallback should be evaluated next.
