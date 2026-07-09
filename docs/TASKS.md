# Tasks

Status values: `todo`, `doing`, `blocked`, `done`.

## Current sprint

| ID | Status | Priority | Owner | Task | Acceptance criteria |
|---|---|---:|---|---|---|
| TASK-001 | done | P0 | scaffold | Create runnable local-first router skeleton | `pytest` passes; example tasks produce results. |
| TASK-002 | done | P0 | Codex | Verify official participant guide IO contract | README and `io_contract.py` match guide; tests cover official `task_id`/`prompt` input and `task_id`/`answer` output. |
| TASK-003 | done | P0 | Codex | Add `remote_all` baseline mode | `--mode` supports `router`, `local_only`, `remote_all`; mocked tests cover provider behavior; eval report records dry-run baseline status. |
| TASK-004 | done | P0 | Codex | Add token accounting and route decision logs | `--metrics-output` and `--decision-log-output` write aggregate JSON and per-task JSONL; tests cover estimator, dry-run remote tokens, provider usage, and public output contract. |
| TASK-005 | done | P0 | Codex | Route threshold calibration | Central route policy exists; eval can write failure and calibration reports; examples report current dry-run suggestions without claiming real remote quality. |
| TASK-006 | done | P0 | Codex | Deterministic solver improvements | `examples/tasks_extended.json` has 46 synthetic tasks; deterministic solvers improved for math, formatting, sentiment, NER, factual QA, summarization, code_debug, code_generation, and logic; tests/evals pass. |
| TASK-007 | done | P0 | Codex | Real Fireworks credentialed eval | Credentialed `remote_all` small-fixture baseline recorded: model `accounts/fireworks/models/kimi-k2p6`, 6 remote calls, 1115 provider tokens, 1/6 exact-match accuracy. |
| TASK-008 | todo | P0 | Codex | Local LLM backend adapter | Add selectable local model backend without hard dependency unless documented. |
| TASK-009 | todo | P1 | Codex | Threshold tuning using real `remote_all` baseline | Compare credentialed `router` vs `remote_all`, then tune route policy thresholds from real quality/cost data. |
| TASK-010 | done | P1 | Codex | Add route log export | Completed via TASK-004 decision JSONL output. |
| TASK-011 | todo | P2 | Codex | Train lightweight router classifier | Uses eval logs; disabled by default until it beats heuristic baseline. |
| TASK-012 | todo | P2 | Codex | Add semantic cache experiment | Must prove no accuracy regression before enabling. |
| TASK-013 | done | P1 | Codex | Add provider token accounting from Fireworks usage | Completed via TASK-004 metrics and decision records. |
| TASK-014 | done | P1 | Codex | Add structured route decision logs | Completed via TASK-004 decision JSONL output. |
| TASK-015 | todo | P1 | Codex | Add code task sandbox verifier | Syntax compile, optional tests, forbidden import checks. |
| TASK-016 | todo | P1 | Codex | Add schema-constrained Fireworks response parser | Invalid JSON retry strategy documented and tested with mocked provider. |
| TASK-017 | done | P0 | Codex | Prepare English submission docs | README, runbook, eval report, ADRs, changelog, and `docs/SUBMISSION.md` use English and avoid over-strong local-vs-remote claims. |
| TASK-018 | done | P0 | Codex | Verify Track 1 Docker harness compliance | Dockerfile reads `/input/tasks.json`, writes `/output/results.json`, excludes secrets from build context, and covers all 8 requested categories including code generation; local harness smoke passed. |
| TASK-019 | done | P0 | Codex | Add risk-aware accuracy-first routing | Risk classifier exists; `ROUTER_STRATEGY=accuracy_first` prefers Fireworks for uncertain high-risk tasks; safe deterministic tasks remain zero-token; tests and hidden-style fixtures cover the behavior. |
| TASK-020 | todo | P0 | Codex | Credentialed `accuracy_first` router calibration | Run router with Fireworks credentials on `examples/tasks_hidden_style.json` and compare high-risk accuracy/token use against dry-run and `remote_all`. |
| TASK-021 | todo | P1 | Codex | Improve remote answer parsing and schema retry | Add schema-constrained Fireworks response parser/retry for JSON and compact final answers; mocked tests cover invalid JSON and no network calls. |
| TASK-022 | todo | P1 | Codex | Strengthen verifier for risky numeric and code outputs | Add semantic checks for multi-step word problems and unsupported code-generation templates so wrong-but-shaped local answers do not look high-confidence. |
| TASK-023 | done | P0 | Codex | Add local model benchmark and Gemma judge framework | Validator-based benchmark dataset exists; local GGUF backend is optional/off by default; Gemma judge uses only allowed Fireworks models; tests require no real GGUF or network; Docker harness smoke passes. |
| TASK-024 | done | P0 | Codex | Add hard local benchmark and output controls | Hard benchmark datasets cover 8 categories with 16/32 subsets; benchmark progress, stop sequences, postprocessing, summary tooling, docs, and tests are updated. |
| TASK-025 | done | P1 | Codex | Benchmark candidate GGUF models on the hard suite | Qwen 1.5B, Qwen 3B, and Phi hard-16 results plus Phi top-two hard-32 results are recorded in the eval report and local strategy report. |
| TASK-026 | todo | P1 | Codex | Wire local model policy selection into GGUF benchmarking | Use `LOCAL_MODEL_POLICY` plus the example policy file to choose candidate models and benchmark presets. |
| TASK-027 | todo | P1 | Codex | Add hidden-failure calibration anchors | Add a small benchmark fixture whose deterministic-only proxy is closer to the 21.1% failed-score reference without weakening the hard stress suite. |
| TASK-028 | todo | P1 | Codex | Docker stress-test selected Phi local policy | Run `phi_one_shot` under linux/amd64 Docker with 4GB RAM and 2 vCPU before enabling any bundled local-model image variant. |

## Backlog notes

- Keep all tasks benchmark-general. Do not memorize public examples.
- Prefer adding verifiers before lowering thresholds.
- Every closed task should link to tests/eval evidence in `docs/EVAL_REPORT.md` or the PR summary.
