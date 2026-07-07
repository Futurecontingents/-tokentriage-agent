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
