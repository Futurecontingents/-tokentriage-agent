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
Completed. README and submission-facing docs are English; `docs/SUBMISSION.md`
was added; the credentialed Fireworks small-fixture baseline is documented as
6 remote calls, 1115 provider tokens, and 1/6 exact-match accuracy; and local
fixture claims were reframed as fixture evidence rather than hidden leaderboard
performance. Generated `output/submission_router_extended.json` locally and
validated that it contains 45 public rows with only `task_id` and `answer`.
Validation: `.venv/bin/python -m pytest` passed with 48 tests, `git diff --check`
passed, and final router eval on `examples/tasks_extended.json` remained 44/45
with route breakdown `deterministic=43`, `cache=1`, `remote_unavailable=1`.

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

## EP-20260709-submission-readiness

### Goal
Prepare TokenTriage Agent for hackathon submission by making repository-facing
documentation English, correcting over-strong local-vs-remote claims, documenting
the real Fireworks baseline honestly, and generating a public submission-shaped
JSON artifact locally.

### Constraints
- Do not read, print, stage, or commit `.env` or secrets.
- Do not commit ignored output artifacts unless explicitly required.
- Preserve the public `task_id` and `answer` output contract.
- Treat local fixture metrics as regression evidence, not hidden leaderboard results.

### Files to inspect first
- `README.md`
- `docs/EVAL_REPORT.md`
- `docs/RUNBOOK.md`
- `docs/TASKS.md`
- `docs/DECISIONS.md`
- `docs/ARCHITECTURE.md`
- `CHANGELOG.md`
- `examples/tasks_extended.json`
- `tokentriage/main.py`
- `tokentriage/eval/run_eval.py`

### Steps
1. Search for Cyrillic text and remove or translate it.
2. Rewrite README and add `docs/SUBMISSION.md`.
3. Record the credentialed Fireworks baseline and honest interpretation.
4. Generate and validate `output/submission_router_extended.json` without committing it.
5. Run pytest, final router eval, and whitespace checks.
6. Stage only intended tracked docs/code changes and commit.

### Validation commands
```bash
.venv/bin/python -m pytest
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode router --metrics-output output/router_final_metrics.json --decision-log-output output/router_final_decisions.jsonl --failure-report-output output/router_final_failures.json --calibration-output output/router_final_calibration.json
git diff --check
```

### Risks
- Local fixtures can overstate hidden leaderboard performance.
- The small Fireworks exact-match baseline may understate semantic remote quality
  because fixture answers are strict and compact.

### Result
Pending.
