# Changelog

All notable user-visible changes should be documented here.

## Unreleased

- Promoted frozen A2 as the production default: one runtime-selected semantic
  parser call, structured graph parsing, and deterministic local rendering.
- Fixed direct-JSON empty outputs, exact-label and sentiment-evidence formatting,
  safe arithmetic recomputation, non-empty failure rows, compact graph generation,
  and bounded alternate-runtime-model recovery for retryable provider failures.
- Certified and submitted `futurecontingents/tokentriage-agent:final` on linux/amd64 with 2 CPUs and
  4 GB RAM. The final container produced all official public rows with the exact
  public schema, zero empty answers, exit 0, and no baked credentials or models.
- Synchronized the public repository with the submitted A2 source, final architecture,
  Docker digest, evidence labels, and historical research archive.

## Historical development (pre-submission)

- Added separator- and case-tolerant MiniMax, Kimi, and Gemma family inference
  without exact model constants, plus independent runtime selection for direct,
  parser, critic, verifier, repair, and fallback roles.
- Added a budget-guarded research tournament that automatically covers every
  process-injected model and refuses missing evaluator configuration. It records
  actual usage and regressions and does not source a personal `.env` by default.
- Completed staged real inference: A2 Kimi semantic parsing beat stable A0 by nine
  raw Set C tasks while using 63% fewer tokens. It is selected as the architecture
  winner but blocked from submission pending narrow renderer integration and Docker
  certification.

- Replaced the static Fireworks registry, model-ID compatibility rewrites, and
  configured default/ranking/secondary model assumptions with an immutable
  registry built only from evaluator-injected `ALLOWED_MODELS`.
- Added runtime capability inference and deterministic selection for one, two,
  ten, unknown, reordered, empty, and duplicate model lists. No inference calls
  or benchmarks were made for this change.

- Added an isolated typed RequestGraph, fail-closed whole-request verifier, obligation-led
  exact arithmetic research tier, external evaluation harness, provenance manifests, and
  repeated constrained Docker/reproducibility tooling. The tier rejected all 1,500 unsafe
  adversarial traps but had zero source-native external coverage, so it was not promoted.
- Recorded `TOKENTRIAGE_NOT_READY`; no runtime defaults, stable image, release, or
  submission changed.

- Added the isolated proof-carrying local super router with prompt-only multi-label
  classification, rich contract inference, exact local engines, domain verification,
  calibrated abstention, and router-owned escalation behind explicit feature flags.
- Added a reproducible 98,309-canonical-fact SQLite knowledge database from seven
  licensed sources; canonical facts, aliases, entities, predicates, sources, and index
  rows are counted separately and raw dumps remain untracked.
- Added a 19,000-task family-disjoint benchmark, independent validators, integrity audit,
  acceptance calibration, and S0-S10 configuration framework. Generated validation
  reached 96.36% local coverage at 100% accepted precision and zero provider tokens;
  this is explicitly not hidden-evaluation evidence.

- Reconstructed the verified gate-optimized `53c4f85` runtime on `main`,
  restored the exact string-answer public contract, and documented the one-call
  MiniMax/Kimi release policy.
- Classified A6/A6.1 as post-release research. A6.1 failed the competition gate
  and was not promoted.
- Added evidence/experiment registries, stable and research-port audits, and a
  stable-centered scientific paper.
- Fixed GitHub Actions test collection by using `python -m pytest`.

- Added V4 benchmark-integrity fixtures, direct chat-template local-GGUF
  telemetry, and opt-in direct Fireworks sampling temperature. The V4 research
  reports record that final-only/no-reasoning removes Kimi truncation, but the
  generated-suite result does not transfer to the hard-80 stress suite; the V3
  production route is intentionally unchanged.

- Added a direct Kimi truncation experiment interface with opt-in token,
  prompt, response-mode, and reasoning controls; isolated sanitized per-variant
  artifacts now record provider finish reasons, usage, parse, contract, and
  strict-validation telemetry. The selected V3 A1 cap defaults raise completion
  limits without enabling a local model, ensemble, judge, or extra model. The
  completed matrix selected contract-native response mode with the A1 budget
  profile, baseline prompting, and default reasoning.

- Added the V3 accuracy-single route behind `ACCURACY_MODE=true`: proof-backed
  deterministic answers only, ranked allowlisted Fireworks selection, bounded
  retry/format repair, conservative response parsing, contract validation, and
  sanitized diagnostics outside the public output.
- Disabled local-model and Gemma execution in the primary Docker image; retained
  their existing code only for explicit non-primary experiments.
- Added canonical category aliases, model-aware cache identity, atomic public
  result writes, explicit remote-eval preflight, and a direct local-backend
  reality-check script.

- Added MIT licensing and v2 submission workflow docs, including checklist,
  security workflow, leaderboard baseline, Docker local-model image guide, Gemma
  ablation plan, and research draft.
- Wired guarded local GGUF policy loading behind `ENABLE_LOCAL_GGUF=1`,
  `LOCAL_MODEL_POLICY`, and `LOCAL_POLICY_CONFIG`; default behavior remains
  no-GGUF.
- Added a budget-gated Fireworks tiny benchmark script with dry-run, limit,
  category, remote-call, token, cost, confirmation, and budget-stop controls.
- Added `Dockerfile.localmodel` and `scripts/build_local_model_image.sh` to build
  a one-GGUF v2 local-model image without sending all models in the Docker context.
- Recorded Docker mounted-model stress results showing the normal no-model image
  cannot run GGUF inference because it lacks `llama-cpp-python`.
- Added TASK-025 benchmark reports for hard-suite realism and local model
  strategy selection, including Qwen/Phi hard-16 results and Phi hard-32
  confirmation metrics.
- Updated the local model policy example with a disabled-by-default Phi one-shot
  candidate and category-level acceptance guidance.
- Added a harder local model benchmark suite with 80 validator-based tasks,
  deterministic 16/32 smoke subsets, and a summary CLI for comparing benchmark
  outputs.
- Added local GGUF prompt controls for answer-only output, stop-sequence
  overrides, and lightweight postprocessing for numeric, JSON, code, label,
  and summary answers.
- Added a quick-suite shell script plus `LOCAL_MODEL_POLICY`/policy example
  placeholders for future GGUF selection experiments.
- Added a validator-based local model benchmark with 121 synthetic tasks and a model-strategy tournament CLI.
- Added an optional GGUF local model adapter that is disabled by default and fails gracefully when models or dependencies are absent.
- Added a Gemma-via-Fireworks judge/repair/arbitration layer for uncertain medium-risk answers, using only Gemma model IDs from `ALLOWED_MODELS`.
- Added GGUF download helper scripts and local model candidate documentation without downloading weights during tests or Docker builds.
- Added risk-aware `accuracy_first` routing with safe/medium/high task assessment and `ROUTER_STRATEGY=token_first` as an experimental fallback mode.
- Added Fireworks allowed-model selection by task type while rejecting explicit `FIREWORKS_MODEL` values that are not in `ALLOWED_MODELS`.
- Added bounded task-type-specific Fireworks prompts that still return JSON answer-only content.
- Added risk breakdown and high-risk success fields to eval metrics and calibration reports.
- Added `examples/tasks_hidden_style.json` and `examples/expected_hidden_style.json` for hidden-eval-style local calibration.
- Hardened simple word-problem math so percent/discount/relative prompts are not guessed by the local fallback.
- Added Track 1 Docker harness compliance notes: reads `/input/tasks.json`, writes `/output/results.json`, exits 0 on success, and keeps public output to `task_id`/`answer`.
- Added `.dockerignore` to exclude `.env`, virtualenvs, caches, tests, and generated output from Docker build context.
- Added lightweight deterministic code-generation coverage for simple Python function specs.
- Hardened Fireworks configuration so `FIREWORKS_BASE_URL` must come from the runtime environment before remote calls are attempted.
- Rewrote submission-facing documentation in English and added `docs/SUBMISSION.md`.
- Documented the credentialed Fireworks `remote_all` baseline on `examples/tasks.json`: model `accounts/fireworks/models/kimi-k2p6`, 6 remote calls, 1115 provider tokens, 1/6 exact-match accuracy.
- Clarified that local fixture results are not hidden leaderboard results and should not be used to claim deterministic solvers are generally stronger than LLMs.
- Added `examples/tasks_extended.json` with 46 synthetic local eval tasks.
- Expanded deterministic solver coverage for percentages, same-unit math, simple word problems, formatting transforms, sentiment negation, NER spans, extractive summaries, constrained Python diagnostics/output, tiny known-fact QA, and simple logic patterns.
- Added eval support for `expected_answer` fixture labels.
- Added centralized route policy defaults with optional JSON override.
- Added failure analysis and calibration eval reports.
- Added optional eval metrics JSON and per-task decision JSONL outputs.
- Added deterministic token accounting with provider usage parsing when remote usage is available.
- Added `router`, `local_only`, and `remote_all` runtime/eval modes.
- Hardened Fireworks provider configuration, model selection, JSON-only prompting, and missing-env errors.
- Aligned public Track 1 result JSON with the official `task_id`/`answer` output contract.
- Updated example tasks to use official `task_id` identifiers while preserving legacy input aliases for local fixtures.

## 0.1.0 — Initial scaffold

- Added local-first routing architecture.
- Added deterministic solvers for simple math, sentiment, NER, summarization, and formatting tasks.
- Added verifier/confidence gate.
- Added Fireworks OpenAI-compatible provider wrapper.
- Added Dockerfile, tests, examples, and AI-first Codex documentation.
