# Codex prompt: fix bug

Read `AGENTS.md` first.

Bug:

```text
<describe bug here>
```

Workflow:

1. Add a regression test that fails before the fix.
2. Implement the smallest fix.
3. Run `pytest`.
4. Run local smoke command if IO/routing changed.
5. Update `CHANGELOG.md` and `docs/TASKS.md`.
6. Update `docs/EVAL_REPORT.md` if route/accuracy behavior changed.
