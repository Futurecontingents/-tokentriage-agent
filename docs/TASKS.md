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
| TASK-026 | done | P1 | Codex | Wire local model policy selection into GGUF benchmarking | `LOCAL_MODEL_POLICY` resolves through `LOCAL_POLICY_CONFIG`; GGUF remains disabled by default and only runs behind `ENABLE_LOCAL_GGUF=1`, allowed medium-risk categories, and verifier gates. |
| TASK-027 | todo | P1 | Codex | Add hidden-failure calibration anchors | Add a small benchmark fixture whose deterministic-only proxy is closer to the 21.1% failed-score reference without weakening the hard stress suite. |
| TASK-028 | done | P1 | Codex | Docker stress-test selected Phi local policy | Normal no-model Docker image stress was run for Phi, Qwen3, and Qwen1.5B; all failed before inference due missing `llama-cpp-python`, so a dedicated local-model image is required. |
| TASK-029 | done | P0 | Codex | Prepare v2 submission workflow and guarded benchmark scripts | MIT license, submission checklist/security workflow, leaderboard baseline, Fireworks tiny benchmark dry-run script, Gemma ablation plan, Docker local-model image workflow, and v2 research draft exist. |
| TASK-030 | todo | P0 | Codex | Build and stress v2 local-model Docker image | Build `futurecontingents/tokentriage-agent:v2-localmodel` with exactly one Phi GGUF, run hard-32 under 4GB/2 vCPU, and record image size plus accuracy/latency. |
| TASK-031 | todo | P0 | Codex | Run budget-guarded Fireworks tiny benchmark | With `RUN_REAL_FIREWORKS_BENCH=1`, benchmark allowed Gemma/strong/first models on hard-16 with max 24 calls, 5000 tokens, and 1 USD estimated budget. |
| TASK-032 | done | P0 | Codex | Build V3 accuracy-single baseline | `ACCURACY_MODE=true` uses only the formal deterministic whitelist or a validated Fireworks answer; local/Gemma paths are disabled, retries are bounded to two, diagnostics are separate, and the V3 reports/tests document the uncredentialed validation state. |
| TASK-033 | done | P0 | Codex | Kimi truncation/contract experiment | Completed A0–A5 matrix selected A3: contract-native output with A1 budgets improved the frozen hard-12 result to 8/12 strict, 9/12 contract-valid, and 3/12 truncated; A4 removed truncation but regressed strict accuracy. |
| TASK-034 | blocked | P0 | Codex | V4 maximum-accuracy architecture search | Benchmark integrity audit and direct local/Kimi measurements are recorded. The near-perfect generated-suite result falls to 47/80 on hard stress, and the single-model allowlist does not support evidence-backed independent adjudication. A broader independent allowlist or a stronger manually authored holdout is required before a V4 production architecture is selected. |
| TASK-035 | done | P0 | Codex | Validate N0 prompt-only Kimi specialists | Authorized frozen 44-task Kimi A/B completed: generic and N0 each scored 36/44 strict-correct, for net zero and `N0_GATE_FAILED`. Default remains disabled; do not start Phase 2. See `reports/N0_SPECIALIST_AB_EVALUATION.md`. |
| TASK-036 | done | P0 | Codex | Add source-grounded semantic NER verifier | Disabled-by-default exact-span component, 24/16 manual development/validation fixtures, zero observed semantic false accepts, and owner-run sealed-final procedure are complete. No new credentialed A/B or sealed result exists; do not promote. |
| TASK-037 | done | P0 | Codex | Repair `OUTPUT_MISSING` runtime and harden release image | Initial ordered fallback output is written before router/network work; writes are atomic and checkpointed per task; task failures and deadlines preserve valid public output; malformed input and output permission failures are explicit; 19-case evaluator-like Docker matrix, reports, and local-only `linux/amd64` release preparation pass. |
| TASK-038 | done | P0 | Codex | Build output-safe C0 direct accuracy probe | Minimal official environment activates one generic strict-final/no-reasoning/contract-native Kimi request per task at temperature zero; corrected-77 reached 68/77 with 77 calls and 8,245 tokens; 195 tests and the 19-case Docker matrix pass; local commit/tag/image and reports are prepared without push or submission. |
| TASK-039 | done | P0 | Codex | Deep local-model architecture and selective-routing lab | H1 reached 69/77 with 73 calls and 7,846 Docker tokens; 208 tests, changed-path Ruff, diff check, linux/amd64 build, 4 GB/2 CPU smokes, and the 18-case output-safe matrix pass. Generative local routes are rejected. |
| TASK-040 | done | P0 | Codex | Publish the frozen local safe-token release | Clean-archive image, corrected-77 reproduction, 19-case output-safe matrix, route/schema probes, leakage audit, immutable Git refs, Docker push, remote manifest, and fresh-pull smoke pass; the competition website remains untouched. |
| TASK-041 | done | P0 | Codex | Emergency hidden-accuracy architecture recovery | Prompt-only exact quantity/Python plus Kimi reached 76/77 with 62 calls and 6,816 tokens on the consumed corrected diagnostic; family-disjoint gates, tests, linux/amd64 image, output-safe matrix, and release reports are complete without push or submission. |
| TASK-042 | blocked | P0 | Codex | Target Track 1 Gemma via Fireworks prize | Official prize wording is verified, but the authenticated endpoint exposes no Gemma ID and three public candidate IDs return 404; no compliant paired baseline can run until endpoint and runtime allowlist configuration changes. |
| TASK-043 | done | P0 | Codex | Discover endpoint models and assemble a policy-safe multi-model candidate | Authenticated catalog/probes, matched reasoning and corrected-77 tournaments, allowlist-intersected registry, fresh-64 stress/regression, 77/77 final Docker grade, tests, reports, and constrained validation are complete without push or submission. |
| TASK-044 | doing | P0 | Codex | Final M9 deadline recovery and release certification | Adaptive primary coverage scheduler is implemented and pre-cert Kimi-only/full image gates have zero deadline fallbacks; complete failure-matrix, security, archive, and publication gates remain. |
| TASK-045 | blocked | P0 | Codex | Repair M9 zero-score runtime integration | Code-level allowlist failure is reproduced and repaired; source and clean-image mocked canaries pass. Live Fireworks credentials, registry publication, anonymous pull, and registry-copy canary are unavailable and remain mandatory release gates. |

## Backlog notes

- Keep all tasks benchmark-general. Do not memorize public examples.
- Prefer adding verifiers before lowering thresholds.
- Every closed task should link to tests/eval evidence in `docs/EVAL_REPORT.md` or the PR summary.
