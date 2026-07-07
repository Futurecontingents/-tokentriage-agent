# Codex prompt: run eval and tune

Read `AGENTS.md`, `docs/ARCHITECTURE.md`, and `docs/EVAL_REPORT.md`.

Goal: improve token efficiency without reducing accuracy.

Steps:

1. Run local eval.
2. Identify tasks routed remotely unnecessarily.
3. Add verifier checks or deterministic solvers before changing thresholds.
4. Re-run eval.
5. Record before/after metrics in `docs/EVAL_REPORT.md`.
6. Update `docs/TASKS.md` with completed and newly discovered tasks.

Never lower thresholds without failure analysis.
