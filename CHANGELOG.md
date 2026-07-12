# Changelog

## Unreleased

- Added a 12-page scientific LaTeX paper, compiled PDF, claim/evidence and
  experiment registries, reproducible figures/tables, paired statistical
  analysis, source audit, and publication QA record for the frozen A6.1
  release. This documentation-only work does not alter production behavior or
  move the `post895-a61-3ac4e76` tag.

- Fixed prompt-only recognition of explicit code-generation requests so A6.1
  routes genuine implementation tasks to Kimi without broadening code-block,
  debugging, explanation, math, logic, NER, summary, or JSON classifications.

- Added prompt-derived C0-C12 completion caps and routed logic to Kimi K2P7
  Code while preserving P0, MiniMax general routing, one-call policy, and
  output safety. Fresh sealed evidence improved four net tasks and reduced
  provider tokens 8.4% versus the published rollback control.

- Enforced the official string-only `result.answer` contract at the single
  atomic results-file boundary. Structured provider and deterministic answers
  now retain their JSON semantics as compact JSON strings in every checkpoint
  and final `results.json` output.

- Selected the frozen `HYBRID_P0_GATE_V1` candidate after a new 96-task sealed
  comparison: 86/96 rubric passes versus 72/96 for the immutable control, with
  21 wrong-to-correct and seven correct-to-wrong changes. The candidate uses a
  minimal P0 instruction for MiniMax-general and Kimi-code calls, one 220-token
  attempt per unresolved task, no generative local model, and the existing
  proof-backed deterministic whitelist. This is local sealed evidence, not a
  hidden leaderboard claim.
- Added retired-public rubric calibration, difficulty/formulation suites,
  local/Python/code-generation screens, current Gemma probes, bounded
  long-context evidence, an append-only budget ledger, and a fresh finalist
  freeze. The long-context batch exceeded its 300k sub-budget because the
  provider counted 418,259 tokens; no further long-context calls were made.

- Rebuilt production authorization around runtime `ALLOWED_MODELS`, with exact
  ID preservation, conservative non-chat filtering, and only two directly
  proven short/full compatibility pairs for MiniMax M3 and Kimi K2P7 Code.
- Replaced the obsolete registry-driven model roles with the fresh sealed
  winner: proof-backed exact tools, MiniMax P0 for general/uncertain prompts,
  and Kimi P3 for prompt-classified code tasks.
- Added corrected independent nonsealed controls, staged prompt/model and
  architecture tournaments, a fresh 136-task seal, and append-only research
  accounting. The winner scored 119/136 versus 113/136 for direct Kimi.
- Added full-input explicit literal acceptance with scientific numeric
  validation; 24/24 nonsealed contract acceptances were correct.
- Raised the adaptive task allowance to cover measured Kimi tail latency while
  retaining the global finalization reserve and sub-30-second request bound.
- Removed obsolete secondary-model repair and historical registry files from
  the production image; Gemma remains `GEMMA_RUNTIME_BLOCKED` after short/full
  404 probes.

- Fixed M9 runtime allowlist normalization so supported evaluator list formats
  reach the existing closed production registry intersection instead of
  suppressing all remote calls.
- Finalize initialized pending rows as internal safe failures before normal
  exit, preserve duplicate task IDs in order, and emit only aggregate runtime
  diagnostics outside the public result schema.

- Fixed M9 batch deadline scheduling so primary remote coverage is reserved
  ahead of optional repair work while preserving atomic output checkpoints and
  the finalization reserve.

## 2026-07-11 — Endpoint-verified multi-model accuracy architecture

- Added authenticated endpoint catalog auditing and a versioned Fireworks model
  registry whose production candidates are intersected with `ALLOWED_MODELS`.
- Added domain-role selection for GLM 5.1 logic, Kimi K2P6 default solving, and
  one verifier-triggered DeepSeek V4 Pro constrained-summary repair.
- Added proof-backed explicit JSON extraction, expanded dilution/number-word
  coverage, structured-NER JSON contract inference, and dependency-order logic
  classification.
- Preserved every remote attempt's model/token telemetry and disabled broad
  repair after it rewrote externally correct NER and code answers.
- Added direct/reasoning tournaments and a transparent 64-task synthetic stress
  suite with external validators; no Gemma candidate is claimed.

## 2026-07-11 — Emergency prompt-only accuracy recovery

- Added label-blind classification for quantitative, Python-output, and
  relation-logic prompts supplied through the official `task_id`/`prompt` input.
- Added a seventh fully consumed quantity grammar with non-integral and overflow
  abstention.
- Added isolated, timeout-bounded Python-output execution behind an AST
  allowlist; unsafe code never runs and falls through to Fireworks.
- Corrected the research grader's literal dotted-key handling and added
  family-disjoint exact-tool fixtures.
- Recorded the unavailable Gemma allowlist state and kept the prize candidate
  disabled rather than calling an unauthorized public model.

## 2026-07-11 — C0 output-safe accuracy probe

- Added a separate direct C0 image profile: one generic strict-final,
  contract-native, no-reasoning, temperature-zero Kimi request per task.
- Disabled semantic/category/local-model/cache/retry/repair/committee paths and
  baked the profile so submission-specific feature flags are unnecessary.
- Preserve the sole nonempty remote candidate after recording failed coarse
  contract validation, without caching it; provider failures retain typed
  output-safe fallbacks.
- Added sanitized provider-token diagnostics and corrected-77 provenance,
  reproduction, configuration, failure-matrix, and release-handoff reports.

## 2026-07-11 — Output-safe runtime repair

- Write an ordered, valid fallback `/output/results.json` before router/model or
  network work and atomically checkpoint after every task.
- Isolate task failures, preserve typed answers and exact public keys, and keep
  optional diagnostics failures from blocking public output.
- Add strict production input validation, explicit input/output/runtime exit
  codes, global/per-task/provider deadlines, and a 30-second finalization reserve.
- Replace the broad research image with an explicit-entrypoint, runtime-only
  `linux/amd64` production image that enables the intended source-span semantic
  NER path without requiring optional feature flags or diagnostics.

All notable user-visible changes should be documented here.

## Unreleased

- Published the frozen local safe-token branch, annotated Git tag, and
  single-manifest linux/amd64 Docker image after a clean rebuild, corrected-77
  reproduction, complete output-safe failure matrix, leakage inspection, and
  fresh registry-pull smoke. No runtime architecture changed.

- Added a proof-backed deterministic quantity whitelist for six fully consumed
  math grammars. It accepts only numeric candidates carrying safe-proof and
  complete-input metadata; every unsupported prompt falls through to the
  existing one-shot C0 provider path.
- Added family-disjoint local-role/classification benchmarks and corrected the
  role RSS harness to stream GGUF hashing instead of allocating the whole
  weight file. No generative local-model route is enabled in production.

- Added an opt-in exact source-span semantic NER bypass/verifier for explicit,
  source-delimited JSON-array extraction requests. It is standard-library-only,
  records semantic provenance separately, and remains disabled pending an
  authorized paired gate and sealed evaluation.

- Added an opt-in N0 prompt-only specialist layer for the eight public semantic
  categories. It uses short category-native Kimi instructions, falls back to the
  generic prompt on ambiguity, records sanitized prompt provenance separately,
  and includes model/category/prompt version in cache identity. The authorized
  44-task Kimi A/B had a net strict gain of zero (`N0_GATE_FAILED`), so it
  remains disabled by default.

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
