# Codex prompt: implement feature

Read `AGENTS.md`, `docs/ARCHITECTURE.md`, `docs/TASKS.md`, and `docs/EVAL_REPORT.md`.

Implement `<TASK-ID>`.

Requirements:

1. Make the smallest coherent code change.
2. Add or update tests.
3. Run `pytest`.
4. If routing behavior changes, run `python -m tokentriage.eval.run_eval --input examples/tasks.json`.
5. Update `docs/TASKS.md`.
6. Update `docs/EVAL_REPORT.md` if metrics/routes changed.
7. Update `docs/DECISIONS.md` if architecture/dependencies changed.
8. Update `README.md` and `docs/RUNBOOK.md` if commands/config changed.
9. Update `CHANGELOG.md` if behavior changed.

Do not call Fireworks in tests. Do not commit secrets.
