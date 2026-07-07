# PLANS.md — ExecPlans for long Codex tasks

Use this file for multi-step changes that touch multiple modules. Keep each plan concrete and executable.

## ExecPlan template

```md
## EP-YYYYMMDD-short-name

### Goal
One paragraph describing the outcome.

### Constraints
- Accuracy threshold must not regress.
- Remote calls must remain behind router gate.
- Output contract must remain compatible.

### Files to inspect first
- `tokentriage/router.py`
- `tokentriage/verifier.py`
- `docs/ARCHITECTURE.md`
- `docs/EVAL_REPORT.md`

### Steps
1. Add or adjust tests.
2. Implement minimal code change.
3. Run tests/eval.
4. Update docs/tasks/changelog.

### Validation commands
```bash
pytest
python -m tokentriage.eval.run_eval --input examples/tasks.json
```

### Risks
- ...

### Result
Fill in after completion.
```

## EP-20260707-initial-router-hardening

### Goal
Turn the scaffold into a robust Track 1 baseline by validating IO, keeping remote fallback optional, and recording route decisions for threshold tuning.

### Constraints
- No live Fireworks calls in tests.
- No benchmark-specific answer memorization.
- Debug metadata must be off by default.

### Steps
1. Confirm participant guide IO contract.
2. Add adapter tests for any newly discovered field names.
3. Run `remote_all` baseline if API key is available.
4. Add per-task-type eval table to `docs/EVAL_REPORT.md`.
5. Tune thresholds conservatively.

### Validation commands
```bash
pytest
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
python -m tokentriage.eval.run_eval --input examples/tasks.json
```

### Result
Pending.

## EP-20260707-extended-local-eval

### Goal
Complete TASK-006 by adding an extended synthetic fixture set and improving reliable deterministic solvers before any credentialed Fireworks evaluation.

### Constraints
- Preserve public `task_id`/`answer` output by default.
- Do not make live Fireworks calls in tests or dry-run evals.
- Do not hardcode answers by task id; only use prompt features, deterministic patterns, or tiny documented local facts.
- Prefer unavailable/fallback over hallucinated local answers.

### Files to inspect first
- `tokentriage/local_solvers/*`
- `tokentriage/features.py`
- `tokentriage/verifier.py`
- `tokentriage/eval/*`
- `examples/tasks.json`
- `tests/*`

### Steps
1. Add scoring support for `expected_answer` fixtures.
2. Add `examples/tasks_extended.json` with at least 30 synthetic labeled tasks.
3. Improve deterministic solvers for reliable math, formatting, sentiment, NER, summarization, code-debug/output, factual QA, and logic patterns.
4. Add direct solver tests plus router/eval/report contract tests.
5. Update README, runbook, architecture, decisions, eval report, tasks, and changelog.
6. Run pytest and router/local_only/remote_all dry-run evals on both fixture sets with Fireworks env blanked.

### Validation commands
```bash
.venv/bin/python -m pytest
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router --metrics-output output/router_metrics.json --decision-log-output output/router_decisions.jsonl --failure-report-output output/router_failures.json --calibration-output output/router_calibration.json
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode router --metrics-output output/router_extended_metrics.json --decision-log-output output/router_extended_decisions.jsonl --failure-report-output output/router_extended_failures.json --calibration-output output/router_extended_calibration.json
```

### Risks
- Synthetic fixtures can overstate real benchmark accuracy.
- Conservative deterministic patterns may leave some answerable tasks for remote fallback.
- Dry-run `remote_all` remains a credential/config check, not a remote quality baseline.

### Result
Completed TASK-006. Added `examples/tasks_extended.json` with 45 synthetic tasks;
expanded deterministic solvers for math, formatting, sentiment, NER, factual QA,
summarization, code_debug, and logic; added regression tests; updated docs and eval
reports. Validation: `.venv/bin/python -m pytest` passed with 48 tests; dry-run evals
on `examples/tasks.json` and `examples/tasks_extended.json` made zero real Fireworks
calls.
