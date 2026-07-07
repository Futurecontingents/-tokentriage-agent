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

## Baseline table

| Date | Version | Dataset | Accuracy | Remote call rate | Remote tokens est. | Notes |
|---|---|---|---:|---:|---:|---|
| 2026-07-07 | 0.1.0 scaffold | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Local-only run: 5/6 correct; factual QA needs Fireworks or real local model. |
| 2026-07-07 | TASK-002 IO contract | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Re-run after official `task_id` fixture/output alignment; routing metrics unchanged. |

## Failure examples

| Date | Task ID | Type | Route | Expected | Actual | Diagnosis | Follow-up task |
|---|---|---|---|---|---|---|---|
| 2026-07-07 | qa-1 | factual_qa | no_answer | Jane Austen | empty | Remote disabled/no model configured; expected to pass when Fireworks fallback or local model is enabled. | TASK-003/TASK-005 |

## Threshold changes

| Date | Task type | Old | New | Evidence | Decision |
|---|---|---:|---:|---|---|
| 2026-07-07 | all | — | defaults | Conservative initial policy. | accepted |

## Eval commands

```bash
pytest
python -m tokentriage.eval.run_eval --input examples/tasks.json
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
```
