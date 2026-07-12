# AI-first workflow for Codex

## Principle

Codex should operate like a disciplined teammate: inspect context, make a small change, run validation, update docs, and leave the repo easier to continue.

## Suggested Codex prompt to start a session

```text
Read AGENTS.md, README.md, docs/ARCHITECTURE.md, docs/TASKS.md, docs/DECISIONS.md, and docs/EVAL_REPORT.md.
Treat the submitted A2 implementation as frozen. For maintenance, propose the smallest
change, preserve the Docker contract, run deterministic tests, and update required docs.
Do not call Fireworks in tests or change production behavior without explicit authorization.
```

## Suggested Codex prompt for a feature

```text
Implement TASK-XXX from docs/TASKS.md.
Follow AGENTS.md strictly.
Before editing, identify affected files and docs.
After editing, run pytest and local eval if routing behavior changed.
Update docs/TASKS.md, docs/EVAL_REPORT.md, docs/DECISIONS.md if needed, and CHANGELOG.md for user-visible changes.
```

## Suggested Codex prompt for a bug

```text
Fix the bug described below.
First add a regression test that fails on current code.
Then implement the smallest fix.
Do not modify remote provider behavior unless the bug is provider-specific.
Update CHANGELOG.md and docs/TASKS.md.
Bug: ...
```

## Reopening evaluation work

```text
Do not resume architecture, prompt, threshold, or model-role experiments from historical
TODOs. A new post-competition task must explicitly reopen implementation or evaluation
work and define a new evidence boundary.
```

## Documentation sync checklist

Before a Codex task is considered done:

- [ ] Tests pass or failure is documented.
- [ ] `docs/TASKS.md` status changed.
- [ ] `docs/EVAL_REPORT.md` updated if routing/eval behavior changed.
- [ ] `docs/DECISIONS.md` updated if architecture or dependencies changed.
- [ ] `README.md` updated if user-facing commands/config changed.
- [ ] `CHANGELOG.md` updated for user-visible behavior.
- [ ] No secrets or local model binaries committed.
