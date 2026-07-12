# Architecture Decision Record

## ADR-032 — Recognize explicit code-generation imperatives

**Status:** accepted for A6.1 release
**Date:** 2026-07-12

Route clear prompt-only code creation/implementation requests to the existing
`code_generation` role and Kimi model. Preserve conservative negative boundaries
and every other A6 model, prompt, cap, solver, and one-call decision.

## ADR-031 — Route logic to Kimi and cap by output contract

**Status:** accepted for local release candidate
**Date:** 2026-07-12

The frozen seal improved from 115/128 to 119/128 and reduced provider tokens
from 25,798 to 23,634. Keep P0 and one call; use Kimi for logic/code, MiniMax
otherwise, and expanded caps where naive compression regressed.

## ADR-030 — Promote minimal P0 as the gate-optimized local candidate

**Status:** accepted for local release candidate
**Date:** 2026-07-12

Retired-public calibration showed that the immutable strict-final control can
omit requested explanations. After correcting and invalidating one defective
generated logic screen, minimal P0 led the corrected focused tournament. The
MiniMax-general/Kimi-code P0 router reached 58/64 independent validation and
86/96 on a fresh seal, versus 72/96 for the unchanged control, with 21
wrong-to-correct and seven correct-to-wrong changes.

The production candidate therefore uses `FIREWORKS_PROMPT_STYLE=ultimate_p0`
and a frozen 220-token cap for every category. It retains the current model
router and proof-backed deterministic whitelist. No generative local model,
Gemma, blind voting, or untriggered repair is added. Aggregate usage scales to
about 3,804 tokens per 19 tasks, but public-rubric-like mixes reached 4,584, so
the candidate is gate-optimized rather than uniformly <=4,000.

The 10-task long-context screen exceeded its 300,000-token sub-budget because
provider accounting reached 418,259 after a 222,200-token estimate. Further
long-context calls stopped; the incident is part of the release evidence.

## ADR-029 — Promote the MiniMax-general / Kimi-code actual-model router

**Status:** accepted for local release candidate
**Date:** 2026-07-12

Matched corrected nonsealed results selected MiniMax P0 and Kimi P3. Kimi was
the best single model at 247/254 versus MiniMax at 246/254. Proof-backed literal
handling improved the hybrid to 253/254, but its new sealed set had no matching
local acceptances and remained tied with Kimi.

Five configurations were frozen before a fresh 136-task seal. The prompt-only
MiniMax-general/Kimi-code router scored 119/136 versus direct Kimi's 113/136,
with eight wrong-to-correct and two correct-to-wrong changes. Objective
two-model selection and the maximum-accuracy ensemble tied the direct control.
The winner therefore uses one call, MiniMax P0 for general/uncertain prompts and
Kimi P3 only when prompt classification selects code. It uses plain text,
reasoning disabled, temperature zero, and a 512-token cap.

The first production reproduction exposed two Kimi calls beyond the former
6.75-second adaptive task allowance. Raising the bounded allowance to 18
seconds completed all 112 validation primaries and reproduced 110/112 without
weakening the global deadline or 30-second request boundary.

## ADR-028 — Make runtime ALLOWED_MODELS authoritative

**Status:** accepted
**Date:** 2026-07-12

The old historical registry intersection rejected the documented current Track
1 families. Runtime `ALLOWED_MODELS` now authorizes every conservatively
chat-eligible exact value; registries provide soft capability evidence only.
The parser continues to support scalar, quoted, comma/space/newline, JSON-array,
and Python-list representations with order-preserving deduplication.

Direct probes showed short MiniMax M3 and Kimi K2P7 Code IDs return 404 while
their full Fireworks paths succeed. A tested bijective compatibility map is
therefore allowed only for those two pairs. All Gemma 4 short/full probes
returned 404, so no Gemma mapping or production role is inferred.

## ADR-027 — Normalize the evaluator allowlist before registry intersection

**Status:** accepted
**Date:** 2026-07-11

The submitted M9 runtime split `ALLOWED_MODELS` on commas only. A valid
space-separated or JSON-array runner value therefore became one or more
noncanonical strings, producing an empty production-registry intersection and
preventing every remote call. The parser now accepts documented scalar/list
representations, removes null-like and duplicate entries, and preserves exact
IDs for the existing closed registry intersection. It adds no aliases and does
not broaden model authorization.

The runtime also finalizes every initialized `PENDING` row as an internal
`SAFE_FAILURE` before a normal exit. Aggregate diagnostics are separate from
the public output and contain no task IDs, prompts, answers, headers, or keys.

## ADR-026 — Reserve primary coverage before optional M9 repair

**Status:** accepted
**Date:** 2026-07-11

The M9 scheduler preserves its 30-second atomic-output finalization reserve,
but no longer allocates the full 50-second provider timeout to every remaining
task. It starts from a bounded measured primary-call estimate, reserves a small
minimum opportunity for future primaries, and disables optional repair first.
This changes scheduling only; model assignments, prompt templates, solvers,
parsing, repair eligibility, and public schema remain frozen.

## ADR-025 — Use an allowlist-intersected model registry and narrow heterogeneous roles

**Status:** accepted for local maximum-accuracy candidate
**Date:** 2026-07-11

Authenticated discovery exposed multiple chat-capable endpoint models, so the
Kimi-only architecture assumption was rejected. Endpoint visibility does not
establish evaluator permission: runtime selection is the intersection of the
versioned endpoint registry and injected `ALLOWED_MODELS`, with a closed failure
when the intersection is empty.

Direct corrected-77 results were Kimi 68, DeepSeek 67, GLM 5.1 67, and GLM 5.2
66. Complementarity justified GLM 5.1 for unresolved logic and DeepSeek only
after an objective Kimi summary failure. GLM 5.2's raw math advantage was not
promoted because exact interception removed its winning cases and it missed the
remaining dilution case. Default reasoning was rejected after the matched-12
experiment introduced 32 truncations and increased provider tokens from 4,510
to 16,390.

The M6 assembled host diagnostic reached 77/77 with 52 calls. After explicit
summary-phrase verification and grounded-summary prompting, the final container
reached 77/77 with 53 calls and 6,143 provider tokens. Fresh synthetic stress
was 55/64 before general fixes and 61/64 afterward; the latter is explicitly a
post-stress regression, not independent evidence. No Gemma candidate is built
because the current endpoint lists no Gemma and three candidate IDs return 404.

## ADR-024 — Do not target the Gemma prize without an approved model

**Status:** accepted
**Date:** 2026-07-11

The Track 1 partner prize is officially “Best Use of Gemma via Fireworks.” The
authenticated competition endpoint returned seven IDs and no Gemma model; three
public candidate IDs returned 404. The ignored local `.env` contains only Kimi,
but participant state is not official evaluator policy. Public Fireworks model
pages and endpoint visibility are not production authorization. No Gemma
inference, benchmark, candidate, or prize claim is made until the exact model is
both callable and present in runtime `ALLOWED_MODELS`.

## ADR-023 — Promote label-blind exact quantity and Python-output tools

**Status:** accepted for local emergency release candidate
**Date:** 2026-07-11

The public 63.2% result invalidates the corrected-77 suite as a hidden-score
predictor, but it remains useful for paired failure diagnosis. The prompt-only
emergency candidate reached 76/77 with 62 calls and 6,816 tokens versus fresh C0
at 68/77, 77 calls, and 8,198 tokens. All 15 local acceptances were correct;
32 family-disjoint development/validation decisions across quantity and Python
output paths had no false accepts or false rejects.

Global Kimi reasoning is rejected: it reached 67/77 with 48,463 tokens and ten
truncations. A domain-adaptive counterfactual reached 72/77 at 26,058 tokens and
is dominated. Constraint-repair retries did not fix the remaining summary and
remain disabled. The promoted route adds only narrow prompt classification,
one fully consumed quantity grammar, and bounded child-process Python execution.

## ADR-022 — Promote exact quantity bypass; reject generative local acceptance

**Status:** accepted for local safe-token candidate
**Date:** 2026-07-11

Official compact-model discovery and family-disjoint role benchmarks selected
Granite 4.0 1B as the best local typed component, but its validation results
were only 5/9 category, 3/5 contract, 3/8 tool selection, 6/8 sentiment, 0/3
math formalization, and 2/2 NER formalization. Model confidence produced a
semantic false accept at the 0.8 threshold, and exact NER spans still cannot
prove type/completeness at runtime. No generative local answer is promoted.

The proof-backed quantity whitelist accepted four corrected-77 tasks and was
strictly correct on all four. Integrated before one-shot C0 fallback, it reached
69/77 with 73 calls and 7,859 tokens versus fresh C0's 68/77, 77 calls, and
8,245 tokens. The candidate therefore promotes only this deterministic
component. The production image does not bundle model weights.

## ADR-021 — Package C0 as a one-shot direct candidate

**Status:** accepted for separate release probe
**Date:** 2026-07-11

The corrected hard77 evidence showed generic strict-final Kimi with reasoning
disabled outperforming the integrated V6 route. The C0 image therefore uses
`remote_all`, one request, contract-native parsing, temperature zero, and no
semantic/category/local/repair/adjudication/cache path. It retains the repaired
durable output runtime unchanged.

The historical direct harness graded every parsed nonempty answer externally,
even when the generic contract validator rejected it. C0 records that validation
but preserves the one available remote candidate and never caches an invalid
candidate. A new `PRESERVE_REMOTE_CANDIDATE` switch is required because no
existing setting represented that behavior; it is baked into this image, not
required from the submission UI. The fresh frozen reproduction was 68/77, versus
historical C0 70/77 and same-suite V6 50/77. This is a separate accuracy probe,
not a replacement for or overwrite of the V6 image.

## ADR-020 — Make the public output a durable runtime checkpoint

**Status:** accepted
**Date:** 2026-07-11

Submission 333 returned `OUTPUT_MISSING` even though its image passed a local
happy path. The submitted runner wrote `/output/results.json` only after every
task completed. A reproduced slow-provider termination after one completed task
left diagnostics but no public file; malformed JSON and a diagnostics/output
permission failure also reproduced uncaught pre-write exits.

The production runner now validates the official top-level task list and unique
non-empty IDs, initializes ordered contract-shaped fallback rows, and durably
writes them before router construction or network access. It atomically replaces
the public file after every task and once at finalization. Task exceptions keep
their existing fallback row and do not block later tasks. A monotonic 570-second
global budget reserves the final 30 seconds; remote calls use explicit 5-second
connect and 45-second read bounds and do not start without the full call budget.
Malformed input exits 2 without corrupted JSON; output failures exit 3 and name
the real filesystem error; unexpected top-level failures exit 1 while the last
completed atomic checkpoint remains intact.

The production image uses an explicit Python module entrypoint and contains only
runtime package files plus its dependency manifest. Semantic NER remains enabled
for this intended candidate because it is standard-library-only, performs no
startup model initialization, and is enclosed by the task failure boundary.

## ADR-019 — Keep exact source-span semantic NER opt-in pending paired evidence

**Status:** accepted — do not promote yet
**Date:** 2026-07-11

Post-N0 evidence identifies NER as the largest objectively checkable failure:
structured NER was 0/10 on hard-80 and 0/2 in the credentialed hard-16 control.
`ENABLE_SEMANTIC_NER=true` therefore adds a single standard-library semantic
tool, restricted to explicit source-delimited extraction of exact entity
families. Its local candidate is accepted only after source-order, completeness,
offset/type, and normal answer-contract verification. Unsupported semantic types
fall through safely; the component never calls Fireworks directly.

The reviewed development/validation fixtures have zero observed semantic false
accepts, but there is no sealed final or new authorized generic-Kimi paired A/B.
The default remains false, N0 remains false, and no accuracy promotion is made.
See `reports/SEMANTIC_NER_SOURCE_SPANS_IMPLEMENTATION.md` and
`reports/SEMANTIC_NER_SOURCE_SPANS_PAIRED_EVALUATION.md`.

## ADR-018 — Gate prompt-only Kimi specialists behind paired validation

**Status:** accepted — do not promote N0
**Date:** 2026-07-11

The N0 candidate adds one short, category-native instruction when prompt text
selects exactly one of the eight public semantic categories. Input category
labels are not required. Formatting remains a cross-cutting answer contract,
and ambiguous prompts use the generic Kimi prompt. Prompt selection and version
are included in cache identity and separate diagnostics.

`ENABLE_CATEGORY_PROMPTS=false` remains the default. Promotion requires an
authorized frozen A/B evaluation with at least two net additional correct tasks
and no category regression. The authorized 44-task Kimi A/B recorded 36/44
strict-correct in both variants, or a net gain of zero, so `N0_GATE_FAILED`.
This preserves the accepted V3 production decision and does not authorize N1
or later N8 components. See `reports/N0_SPECIALIST_AB_EVALUATION.md`.

## ADR-017 — V3 accuracy-single Fireworks baseline

**Status:** accepted
**Date:** 2026-07-10

`ACCURACY_MODE=true` is the production baseline. It disables local model and
Gemma use, permits only a proof-backed deterministic whitelist, selects the
first ranked model that appears in `ALLOWED_MODELS`, and accepts/caches remote
answers only after conservative parsing and structural validation. Remote work
is limited to two attempts: one initial request and one retry for a transient
failure, truncation, or invalid format. This prioritizes accuracy evidence over
token optimization. The first authorized 12-task Kimi budget experiment selected
the A3 profile: A1 caps (`256` simple, `1024` default/reasoning, `1536` code,
and `512` structured/summarization), contract-native response mode, baseline
prompt, and default reasoning. It reached 8/12 strict hard-suite passes, 9/12
contract-valid answers, and 3/12 truncations. This is single-model benchmark
evidence, not a hidden-score estimate.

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
- Heavy model runtimes remain opt-in rather than required by the default image.
- ADR-012 adds the current optional GGUF benchmark path and Gemma-via-Fireworks
  judge layer without changing this lightweight default.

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

## ADR-018 — Persist every Track 1 answer as a string

**Status:** accepted
**Date:** 2026-07-12

### Decision

The final atomic results-file boundary preserves existing string answers and
serializes every other JSON-compatible value with compact Unicode-preserving
JSON. This applies to initial fallbacks, successful routes, errors, and final
checkpoint recovery.

### Consequences

- `/output/results.json` always satisfies the required string `answer` schema.
- Structured answer semantics remain available to consumers as a JSON string.
- Routing, parsing, verification, prompts, and model policy are unchanged.

## ADR-006 — Add `remote_all` as explicit baseline mode

**Status:** accepted
**Date:** 2026-07-07

### Context

Router improvements need a quality and token-cost comparison point. A direct
Fireworks baseline provides the expected upper-bound cost and a useful quality target.

### Decision

Add three runtime/eval modes: `router`, `local_only`, and `remote_all`. `router` remains
the default local-first cascade. `local_only` disables remote calls. `remote_all` bypasses
cache/local tiers and routes every task through the centralized Fireworks provider.
When Fireworks credentials or model configuration are missing, `remote_all` returns
controlled `remote_unavailable` dry-run results without network calls.

### Consequences

- Eval reports can compare routed behavior against remote-all once credentials are available.
- Local development can safely exercise the mode without accidental Fireworks calls.
- Dry-run remote metrics must not be reported as real accuracy or token-cost baselines.

## ADR-007 — Separate public results from metrics and route logs

**Status:** accepted
**Date:** 2026-07-07

### Context

Track 1 scoring expects compact public answers, but router development needs per-task
evidence for route choice, fallback reasons, and token cost.

### Decision

Keep public result files minimal (`task_id`, `answer`) unless debug mode is explicitly
enabled. Add opt-in eval artifacts: `--metrics-output` for aggregate JSON and
`--decision-log-output` for per-task JSONL records. Token accounting uses a deterministic
local estimator by default and Fireworks provider usage fields when present.

### Consequences

- Benchmark output stays schema-safe by default.
- Eval runs can compare route quality, availability failures, and token usage by mode.
- Estimated token counts remain approximate until a credentialed Fireworks run provides usage.

## ADR-008 — Centralize route policy before tuning thresholds

**Status:** accepted
**Date:** 2026-07-07

### Context

Threshold tuning should be measurable and reversible. Scattered numeric checks make it
hard to compare candidate routes and understand when local answers should escalate.

### Decision

Define route policy in `tokentriage/route_policy.py` with per-task-type entries for
minimum confidence, verifier score, local tier permissions, and remote fallback
permission. Keep defaults in code and support optional JSON overrides through
`--route-policy`.

### Consequences

- Router acceptance decisions use a single policy surface.
- Eval calibration can recommend threshold or fallback changes without immediately
  changing defaults.
- Policy overrides are explicit artifacts, not hidden code edits.

## ADR-009 — Build extended synthetic local fixtures before real remote eval

**Status:** accepted
**Date:** 2026-07-07

### Context

The original six-task fixture was too small for route calibration. Running a
credentialed Fireworks baseline before expanding local fixtures would make it
hard to separate weak local coverage from remote quality and token-cost behavior.

### Decision

Add `examples/tasks_extended.json` with synthetic, safe, labeled tasks across
math, formatting, sentiment, NER, factual QA, summarization, code debugging,
logic, and unknown/mixed prompts. Improve only deterministic solvers that can be
verified locally and leave risky unknown tasks for remote fallback.

### Consequences

- Local calibration has enough examples to surface task-type gaps before paid eval.
- `expected_answer` is supported as an eval-only fixture key.
- Synthetic accuracy must not be treated as hidden benchmark accuracy.
- TASK-007 should run real `remote_all` once credentials are available, and TASK-009
  should tune thresholds against that baseline.

## ADR-010 — Report credentialed remote baseline without over-claiming

**Status:** accepted
**Date:** 2026-07-09

### Context

The first credentialed `remote_all` run on `examples/tasks.json` used
`accounts/fireworks/models/kimi-k2p6`. It made 6 successful remote calls and
reported 1115 provider tokens, but only 1/6 answers matched the synthetic fixture
exactly.

### Decision

Record the run as a real Fireworks cost and exact-match baseline. Do not frame the
result as proof that deterministic solvers are generally stronger than the remote
model. Treat the low exact-match score as evidence that schema-constrained response
parsing and output-format alignment need more work before threshold tuning.

### Consequences

- The router's extended-fixture result remains a local fixture result, not a
  hidden leaderboard claim.
- TASK-009 threshold tuning should use the credentialed baseline plus any platform
  evaluator feedback.
- TASK-016 schema-constrained parsing remains important before drawing broad remote
  quality conclusions.

## ADR-011 — Default to accuracy-first risk-aware routing

**Status:** accepted
**Date:** 2026-07-10

### Context

Track 1 ranks token efficiency only after the submission clears an accuracy gate.
The deterministic-heavy baseline is strong on synthetic structured fixtures, but
hidden-eval-style tasks can include constraint logic, multi-step word problems,
unseen facts, strict summaries, semantic NER, and nontrivial code requests where
a locally plausible answer can be worse than spending Fireworks tokens.

### Decision

Add `tokentriage/risk.py` and default `ROUTER_STRATEGY=accuracy_first`. The router
still accepts safe verified deterministic answers immediately. For high-risk
tasks, local candidates can be kept as fallbacks, but they do not block a
Fireworks attempt when remote is allowed and configured. `ROUTER_STRATEGY=token_first`
remains available for experiments that prioritize token thrift after accuracy is
known.

Fireworks model selection must choose only from `ALLOWED_MODELS` when present,
with task-type preferences and first-allowed fallback. Bounded prompts stay
JSON-answer-only and task-type-specific.

### Consequences

- Hidden-eval accuracy should be protected better when credentials are present.
- Fireworks token usage can increase moderately under `accuracy_first`.
- Local dry-runs with blank credentials expose high-risk tasks as controlled
  `remote_unavailable` rows instead of claiming they were solved.
- Risk rules need future calibration against real leaderboard or credentialed
  router eval feedback.

## ADR-012 — Benchmark local GGUF strategies before enabling them

**Status:** accepted
**Date:** 2026-07-10

### Context

Local tokens are free for Fireworks scoring, but local inference can consume the
10-minute/4GB/2 vCPU runtime budget. Picking a local model by intuition risks
either slow execution or weak accuracy.

### Decision

Add a validator-based local model benchmark and strategy tournament before
enabling any GGUF model in the final router. Keep GGUF inference optional and
disabled in normal tests and Docker builds. Add Gemma-via-Fireworks as a
token-bounded judge/repair/arbitration layer for uncertain medium-risk local
answers, selecting only Gemma model IDs from `ALLOWED_MODELS`.

### Consequences

- Local model choices can be compared by validator accuracy, latency, timeout
  rate, and category failures.
- The submitted image remains lightweight unless a final one-model GGUF variant
  is explicitly built.
- Gemma judge usage can support quality control and prize positioning, but it
  must be calibrated because it spends Fireworks tokens.
- Validators are synthetic benchmark tooling and must not be reported as hidden
  leaderboard results.

## ADR-013 — Add hard local benchmark suite and answer-only GGUF controls

**Status:** accepted
**Date:** 2026-07-10

### Context

The original validator benchmark was useful but still relatively soft. Local GGUF
iteration also needed clearer terminal progress, stop-sequence control, and a
single place to compare multiple benchmark outputs without re-running the world.

### Decision

Add a harder validator suite at `benchmarks/hard_model_benchmark_tasks.json`
with deterministic `16` and `32` prefix subsets for quick smoke checks. Keep the
local GGUF prompt answer-only, allow stop sequences from `LOCAL_GGUF_STOP_SEQUENCES`,
and postprocess numeric, label, JSON, code, and summary outputs before validation.
Add `scripts/summarize_benchmark_results.py` plus a small quick-suite shell
wrapper for reproducible local benchmarking. Reserve `LOCAL_MODEL_POLICY` as a
documented placeholder for future policy-driven GGUF selection.

### Consequences

- Local GGUF benchmarking is easier to inspect while it runs.
- Format instability becomes visible in aggregate metrics instead of being hidden
  inside raw model text.
- The hard benchmark remains calibration infrastructure, not hidden leaderboard
  evidence.

## ADR-014 — Treat Phi one-shot as the preliminary local GGUF candidate

**Status:** accepted
**Date:** 2026-07-10

### Context

TASK-025 compared Qwen2.5 1.5B, Qwen2.5 3B, and Phi-3.5 Mini on the hard-16
subset, then ran the top two strategies on hard-32. The deterministic-only
old-agent proxy scored 0/80 on the hard suite, so the hard suite is stricter
than the 21.1% failed-score reference and should be treated as stress testing.

### Decision

Use Phi-3.5 Mini `phi_one_shot` as the preliminary GGUF candidate for future
policy experiments. Keep runtime GGUF disabled by default. Only consider local
answers in categories with strict validators, and keep multi-step word problems
and structured NER on deterministic-or-remote paths until better local
verification or repair exists.

### Consequences

- Self-consistency is not enabled by default because it tied one-shot accuracy
  on hard-32 while increasing p95 latency.
- `configs/local_model_policy.example.json` records the preliminary category
  policy and is now read by the guarded local policy loader when explicitly
  enabled.
- A Docker stress run under 4GB RAM and 2 vCPU remains required before bundling
  any local model into a submission image.

## ADR-015 — Gate v2 local GGUF behind explicit policy and separate image

**Status:** accepted
**Date:** 2026-07-10

### Context

The previous submission failed the hidden accuracy gate at 21.1%, while visible
passing leaderboard entries are near 84.2% accuracy with several thousand
Fireworks tokens. V2 should not chase zero tokens at the expense of accuracy.
Local GGUF can still help medium-risk tasks, but only if the image includes the
runtime and exactly one validated model.

### Decision

Wire `LOCAL_MODEL_POLICY` as a real guarded loader, but keep it disabled by
default. Require `ENABLE_LOCAL_GGUF=1` before any GGUF solver is built. Allow
GGUF only for configured medium-risk categories, then verify before accepting.
Keep the normal Docker image no-model. Use `Dockerfile.localmodel` and
`scripts/build_local_model_image.sh` for a separate one-GGUF v2 image candidate.

### Consequences

- Default tests and Docker harness remain lightweight and credential-free.
- `LOCAL_MODEL_PROVIDER=gguf` alone no longer loads a model.
- The normal no-model image cannot perform mounted-model GGUF stress because it
  lacks `llama-cpp-python`; that is expected and documented.
- A real local-model submission requires a separate build and hard-32 stress run.

## ADR-016 — Add budget-gated Fireworks tiny benchmark

**Status:** accepted
**Date:** 2026-07-10

### Context

The user has a small Fireworks budget, so model comparisons must be tiny,
explicit, and impossible to run accidentally.

### Decision

Add `scripts/benchmark_fireworks_models.py` with dry-run support, category and
limit controls, max remote calls, max estimated tokens, max estimated cost,
confirmation, and optional fail-on-budget-stop. Real calls require
`RUN_REAL_FIREWORKS_BENCH=1` plus Fireworks env vars.

### Consequences

- Unit tests can exercise the dry-run path without network.
- Real Fireworks comparisons are repeatable and budget-bounded.
- Benchmark raw JSON remains ignored under `output/`; committed docs record only
  plans or summaries.
