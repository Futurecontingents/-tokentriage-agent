# AGENTS.md — Instructions for Codex and AI coding agents

This repository is AI-first. Codex should treat documentation, tasks, evaluation notes, and architecture records as part of the product, not as optional extras.

## Mission

Maintain the submitted Track 1 A2 agent:

```text
runtime registry -> semantic parser -> deterministic execution -> verification -> output
```

The competition implementation is frozen. Documentation and maintenance must describe the
submitted image exactly; do not redesign prompts, routing, thresholds, model roles, or runtime
behavior unless a later task explicitly reopens implementation work.

## Read these files before any code change

1. `README.md`
2. `docs/PROJECT_BRIEF.md`
3. `docs/ARCHITECTURE.md`
4. `docs/TASKS.md`
5. `docs/DECISIONS.md`
6. `docs/EVAL_REPORT.md`
7. This `AGENTS.md`

For long tasks, create or update an ExecPlan in `PLANS.md` before broad edits.

## Non-negotiable architecture rules

1. **A2 is production.** Use the runtime-selected semantic parser followed by deterministic local execution.
2. **Centralize remote access.** Remote calls must go through `tokentriage/providers/fireworks.py` and the router.
3. **No hidden hardcoding of benchmark answers.** Generalize by task type and validation logic.
4. **No direct API calls from solvers.** Solvers return candidates; router decides escalation.
5. **No API keys in code, docs, tests, examples, or git history.** Use env vars only.
6. **Every output must pass IO normalization.** Keep `/input/tasks.json` and `/output/results.json` support intact.
7. **Keep final output minimal by default.** Debug metadata is allowed only behind `--debug` or `INCLUDE_DEBUG_METADATA=true`.
8. **Prefer measurable changes.** Every router/verifier change should include a before/after eval note.
9. **Do not add heavy dependencies without a documented reason.** If a model/runtime dependency is required, update `docs/DECISIONS.md` and `Dockerfile`.
10. **Accuracy beats token thrift until thresholds are proven.** When uncertain, route to remote and log why.

## Required documentation updates

When changing code, update these files as applicable:

| Change type | Required docs |
|---|---|
| Router policy, thresholds, escalation logic | `docs/ARCHITECTURE.md`, `docs/DECISIONS.md`, `docs/EVAL_REPORT.md` |
| New solver or verifier | `docs/ARCHITECTURE.md`, `docs/TASKS.md`, tests |
| Fireworks/local model integration | `README.md`, `docs/RUNBOOK.md`, `docs/DECISIONS.md`, `.env.example` |
| CLI/env/input/output behavior | `README.md`, `docs/RUNBOOK.md`, tests |
| Evaluation dataset or metric | `docs/EVAL_REPORT.md`, `docs/TASKS.md` |
| Bug fix | `CHANGELOG.md`, regression test, `docs/TASKS.md` if task-linked |
| Breaking behavior | `CHANGELOG.md`, `README.md`, `docs/DECISIONS.md` |

A task is not done until docs, tests, and changelog/eval notes are consistent.

## Task workflow

For each Codex task:

1. Restate the goal in one paragraph.
2. Identify affected modules and docs.
3. Check `docs/TASKS.md` for existing task IDs. If none exists, add one.
4. Make the smallest coherent code change.
5. Add or update tests.
6. Run the most relevant commands:
   - `pytest` for logic changes;
   - `python -m tokentriage.eval.run_eval --input examples/tasks.json` for routing behavior;
   - `python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug` for IO smoke tests.
7. Update `docs/EVAL_REPORT.md` with observed results if routing behavior changed.
8. Mark the task status in `docs/TASKS.md`.
9. Add a `CHANGELOG.md` entry for user-visible behavior.
10. Summarize what changed and what remains risky.

## Coding standards

- Python 3.11+.
- Type hints for public functions.
- Dataclasses or typed dictionaries for shared structures.
- Deterministic tests. No live API calls in unit tests.
- Use dependency injection for model providers.
- Keep prompts short and schema-constrained.
- Avoid global mutable state except explicit cache objects.
- Avoid broad exception swallowing; include a route reason when falling back.

## Router design constraints

The router owns all decisions. The submitted flow is:

```text
normalize task
classify task
build runtime ALLOWED_MODELS registry
select semantic parser by capability
request structured A2 graph
execute safe deterministic operations
normalize explicit output contracts
verify and write result
retry one parser only after retryable provider failure
```

Never let a solver call Fireworks directly.

## Verifier design constraints

A verifier must produce:

- numeric score from 0.0 to 1.0;
- boolean `is_valid`;
- reasons list;
- optional metadata;
- no side effects.

Thresholds belong in `config.py` or a documented policy file, not scattered across solvers.

## Prompting rules

Remote prompts must be short:

```text
Return only JSON matching: {"answer": ...}
```

Do not ask the remote model for long chain-of-thought. If reasoning is required, ask for concise private reasoning only if the benchmark allows it, but final answer must remain compact.

## Security and secrets

- Never commit `.env`.
- Never print `FIREWORKS_API_KEY`.
- Redact provider errors that contain credentials.
- Keep sample data synthetic and safe.

## When to update this file

Update `AGENTS.md` when Codex repeats a mistake, when architecture rules change, or when the project adds a new mandatory workflow. Keep this file concise; move long details into `docs/*.md` and link them here.
