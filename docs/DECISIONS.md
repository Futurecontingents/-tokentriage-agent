# Architecture Decision Record

## ADR-001 — Use local-first cascade

**Status:** accepted  
**Date:** 2026-07-07

### Context

Track 1 rewards low remote token usage while preserving accuracy. Local computation is treated as free relative to remote tokens.

### Decision

Use a cascade:

1. deterministic solvers;
2. local LLM/heuristics;
3. verifier/confidence gate;
4. Fireworks fallback.

### Consequences

- Router and verifier become central components.
- More engineering effort goes into validation than prompting.
- Remote fallback protects accuracy while we tune local behavior.

## ADR-002 — Keep remote provider centralized

**Status:** accepted  
**Date:** 2026-07-07

### Decision

Only `tokentriage/providers/fireworks.py` may make Fireworks requests. Solvers must never make remote calls.

### Consequences

- Token accounting is easier.
- Tests can mock one provider interface.
- Accidental remote usage is easier to detect.

## ADR-003 — Debug metadata disabled by default

**Status:** accepted  
**Date:** 2026-07-07

### Decision

Final output includes only `task_id` and `answer` unless debug mode is enabled.

### Consequences

- Safer for unknown benchmark runner schemas.
- Debug remains available locally.

## ADR-004 — No heavy local model dependency in scaffold

**Status:** accepted  
**Date:** 2026-07-07

### Decision

The initial ZIP includes an interface for local LLM backends but not a bundled model runtime.

### Consequences

- The scaffold is small and runnable everywhere.
- Actual Gemma/ROCm integration must be added once hardware and allowed model constraints are confirmed.

## ADR-005 — Use official Track 1 `task_id` output contract

**Status:** accepted  
**Date:** 2026-07-07

### Context

The official Participant Guide for Track 1 shows `/input/tasks.json` as a JSON array
of `{ "task_id": ..., "prompt": ... }` objects and `/output/results.json` as a JSON
array of `{ "task_id": ..., "answer": ... }` objects.

### Decision

Public output always emits `task_id`, not `id`. The input adapter keeps legacy local
aliases such as `id`, `uid`, and `name` for fixtures, but `task_id` has priority when
multiple identifier keys are present.

### Consequences

- The scaffold matches the judging harness contract.
- Existing local fixtures that used `id` still load.
- Downstream consumers should read `task_id` from public result files.
