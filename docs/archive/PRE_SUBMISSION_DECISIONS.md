# Architecture Decision Record

> Current production decision: ADR-026. Earlier ADRs are retained as historical design
> context and do not override the submitted A2 architecture.

## ADR-025 — Select architecture roles independently from runtime models

**Status:** accepted for research
**Date:** 2026-07-13

Keep evaluator-injected `ALLOWED_MODELS` as the sole authorization source. Detect
MiniMax, Kimi, Gemma, and generic capabilities without exact model constants. Build
provisional direct/parser/critic/verifier/repair/fallback assignments from capabilities,
then let measured tournament accuracy, failures, actual provider tokens, and latency
select each role independently. A local `.env` is never evaluator evidence.

Every injected model is included automatically in the pilot and role screen. A present
Gemma is tested in every role but is not forced to answer directly. Unknown future
families remain eligible. No final quality or role claim exists until an evaluator-style
runtime supplies exact IDs and credentials for a measured run.

## ADR-024 — Make evaluator `ALLOWED_MODELS` the complete runtime registry

**Status:** accepted
**Date:** 2026-07-13

### Context

The repository inherited a static Fireworks capability file, exact compatibility
rewrites for selected short/full IDs, local default/ranking/secondary model
overrides, and family-specific routing prompts. Those mechanisms could narrow or
alter the evaluator's injected model set and made locally observed configuration
look more authoritative than it was.

### Decision

Build an immutable registry only from `Settings.allowed_models`, which is parsed
from runtime `ALLOWED_MODELS`. Preserve each unique nonempty ID exactly. Infer
soft capabilities from ID tokens and select by task capability with deterministic
ID tie-breaking. Unknown future IDs remain general-purpose candidates. Dynamic
alternates, when enabled, must be distinct members of the same runtime list.

Delete the static Fireworks registry and compatibility map. Ignore legacy local
model-selection variables rather than letting them add, rewrite, rank, or override
runtime IDs. Keep historical model-specific results as evidence only.

### Consequences

- one, two, ten, reordered, duplicate, and unknown runtime IDs are supported;
- an empty allowlist fails closed before a network request;
- no model family is required for normal routing or optional quality control;
- capability inference is heuristic and cannot prove quality or endpoint support;
- no accuracy claim is made until a separately authorized benchmark is run.

## ADR-023 — Reject tournament promotion; retain stable control

**Status:** rejected for promotion; research evidence retained
**Date:** 2026-07-13

The architecture tournament froze an evidence-linked RequestGraph and fail-closed
whole-request acceptance contract before implementation. Its narrow obligation-led local
tier accepted 100/100 safe arithmetic controls and 0/1,500 unsafe adversarial tasks, but
accepted 0/3,500 tasks on a separate source-native external suite. High abstention without
end-to-end gain is not a promotion result.

Current Fireworks credentials, base URL, and `ALLOWED_MODELS` were absent, so direct remote,
parser, critic, decomposition, repair, and hybrid end-to-end comparisons were unavailable.
Historical Kimi-only finalists had already tied 77/110 on the consumed seal, which was not
rerun.

Consequences:

- final decision is `TOKENTRIAGE_NOT_READY`;
- stable `53c4f85` remains the best-supported control and is unchanged;
- the research RequestGraph/verifier stays out of production and the runtime image;
- no new sealed run, merge, image push, release, or submission is justified;
- future work requires exact runtime authorization and new untouched external evidence.

## ADR-021 — Isolate the proof-carrying local super router

**Status:** accepted for research; not production-promoted
**Date:** 2026-07-12

The local super router is implemented behind explicit feature flags on an isolated
branch. It uses prompt-only classification, immutable candidates with enumerated proof
levels, full-input-consumption evidence, side-effect-free domain verification, and exact
SQLite retrieval. The router remains the only escalation owner.

The knowledge release gate is at least 25,000 valid provenance-complete canonical facts
from at least five licensed sources. The current build contains 98,309 canonical facts
from seven sources, plus 60,210 separately counted aliases and 98,309 FTS rows. Missing
science/chemistry breadth is reported rather than filled synthetically.

Generated development/validation evidence can promote a local route only at at least 99%
accepted precision with no severe false accepts. It cannot promote the overall release
without remote candidate comparison, a frozen one-pass seal, and Docker certification.
The stable `53c4f85` source/image remain the rollback and production identity.

Consequences:

- source defaults keep the super router disabled; the research Docker profile enables it;
- public output remains exactly `task_id` plus string `answer`;
- benchmark keys, raw data, reports, and tests remain outside the runtime image;
- local model roles remain disabled until positive paired evidence and resource gates exist;
- absent credentials or a runtime allowlist block remote S3-S10 evidence rather than
  authorizing a substitute model.

## ADR-019 — Stable gate-optimized release remains production

**Status:** accepted
**Date:** 2026-07-12

The public production source is reconstructed from commit `53c4f85` and the
published `gate-optimized-53c4f85-single-amd64` image. A6 and A6.1 remain
post-release research because A6.1 did not pass the competition evaluation gate.
Local sealed improvement is insufficient evidence for production promotion.

Consequences:

- stable runtime files remain byte-equivalent to `53c4f85`;
- A6/A6.1 metrics use sealed/opened-seal labels and are not official results;
- the research branch and tags remain preserved but PR #1 is not merged;
- future promotion requires a fresh competition-compatible gate.

## ADR-020 — Evidence classes are part of the public contract

**Status:** accepted
**Date:** 2026-07-12

Every public numerical claim maps to `research/data/evidence_registry.csv`.
Cross-suite tables show suite and evidence type. Missing competition scores
remain unavailable rather than being converted to zero.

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
## ADR-026 — Promote frozen A2 to the final production candidate

**Status:** accepted
**Date:** 2026-07-13

### Context

The staged tournament selected A2 over stable A0 with statistically significant paired
Set C evidence and materially lower provider usage. Promotion was previously blocked by
four empty direct-JSON outputs and the absence of a certified production image.

### Decision

Make A2 the default production architecture. Select the semantic-parser model only from
the evaluator-injected runtime registry, request one compact structured graph, execute
safe arithmetic locally, normalize explicit output contracts deterministically, and
write a nonempty answer for every task. Retry only retryable provider failures once; when
multiple runtime models exist, the retry excludes the failed model and dynamically uses
the next parser-capable runtime model. Do not add a critic, verifier model, repair model,
static allowlist, or exact model ID.

### Consequences

- The previous direct-JSON empty-output blocker is closed.
- Normal tasks remain one remote call; transient recovery can add one bounded call.
- Unknown, single-model, and multi-model runtime allowlists remain compatible.
- The final public image is `futurecontingents/tokentriage-agent:final` at OCI index
  digest `sha256:7aa408f8e39d4559ca69ca71b83e75d04f3b4f01ab24ce38e2191004bd8909fc`.
- Leaderboard transfer remains uncertain.
