# Tasks

Status values: `todo`, `doing`, `blocked`, `done`.

## Current sprint

| ID | Status | Priority | Owner | Task | Acceptance criteria |
|---|---|---:|---|---|---|
| TASK-001 | done | P0 | scaffold | Create runnable local-first router skeleton | `pytest` passes; example tasks produce results. |
| TASK-002 | done | P0 | Codex | Verify official participant guide IO contract | README and `io_contract.py` match guide; tests cover official `task_id`/`prompt` input and `task_id`/`answer` output. |
| TASK-003 | todo | P0 | Codex | Add `remote_all` baseline mode | Env/CLI switch exists; eval report compares remote_all vs routed. |
| TASK-004 | todo | P0 | Codex | Improve math solver for word problems | Covers arithmetic, percentages, units; regression tests added. |
| TASK-005 | todo | P0 | Codex | Add real local model backend hook | Backend selectable by env; no hard dependency unless documented. |
| TASK-006 | todo | P0 | Codex | Build local eval dataset by task type | At least 20 synthetic examples per major task type; eval report updated. |
| TASK-007 | todo | P1 | Codex | Add per-task threshold tuning report | Before/after table with accuracy and remote_call_rate. |
| TASK-008 | todo | P1 | Codex | Add code task sandbox verifier | Syntax compile, optional tests, forbidden import checks. |
| TASK-009 | todo | P1 | Codex | Add schema-constrained Fireworks response parser | Invalid JSON retry strategy documented and tested with mocked provider. |
| TASK-010 | todo | P1 | Codex | Add route log export | Debug-only JSONL log for route decisions and fallback reasons. |
| TASK-011 | todo | P2 | Codex | Train lightweight router classifier | Uses eval logs; disabled by default until it beats heuristic baseline. |
| TASK-012 | todo | P2 | Codex | Add semantic cache experiment | Must prove no accuracy regression before enabling. |

## Backlog notes

- Keep all tasks benchmark-general. Do not memorize public examples.
- Prefer adding verifiers before lowering thresholds.
- Every closed task should link to tests/eval evidence in `docs/EVAL_REPORT.md` or the PR summary.
