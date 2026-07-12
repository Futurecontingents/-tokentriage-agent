# PLANS.md — ExecPlans for long Codex tasks

Use this file for multi-step changes that touch multiple modules. Keep each plan concrete and executable.

> Release note: `EP-20260713-public-release-sync` records the final repository-sync work.
> Every earlier experiment plan retained below is historical evidence, not current runtime or
> submission guidance. In particular, model-specific constraints in those entries describe the
> local environment observed at that time and do not override runtime `ALLOWED_MODELS` discovery.

## EP-20260713-public-release-sync

### Goal
Publish one accurate post-submission repository state whose source, landing page,
architecture, Docker reference, evidence labels, and historical archive match the
already-submitted A2 image.

### Constraints
- Do not modify runtime code, prompts, routing, thresholds, or the submitted image.
- Preserve the frozen A2 implementation exactly as built and submitted.
- Separate measured, estimated, and historical evidence.
- Preserve useful research history while removing it from the release landing path.
- Commit once, fast-forward `main`, and push through the configured SSH remote.

### Steps
1. Rewrite the README and final architecture/runbook/submission docs around A2.
2. Add a final reports index and archive obsolete root-level research reports.
3. Audit links, Docker references, runtime constraints, licenses, requirements, secrets,
   and the source-to-image file set.
4. Stage the frozen implementation and documentation explicitly, commit once, fast-forward
   `main`, push, and verify the public repository URL and commit.

### Result
Completed documentation and archival synchronization without changing the frozen runtime.
The final consistency audit covers the submitted Docker tag/digest, public pull, source
tests, links, secrets, license, requirements, runtime limits, and source-to-image file set.


## EP-20260713-a2-final-production

### Goal
Promote the frozen A2 tournament winner, close all output blockers, and certify one final
submission image without further architecture research.

### Result
Completed. A2 is the Docker default; direct JSON, nonempty fallbacks, exact label/evidence
formatting, safe arithmetic execution, compact generation, and bounded dynamic retry are
implemented. The suite passes 378 tests and Ruff. The local linux/amd64 image
`tokentriage-agent:a2-final-20260713` passed the official public container smoke under
2 CPUs and 4 GB RAM with ten exact-schema nonempty rows, exit 0, no OOM, no hardcoded
model IDs, and no baked credentials or allowlist. No merge, push, deployment, or
submission was performed.


## EP-20260713-final-submission-architecture-tournament

### Goal
Select exactly one final-submission architecture using organizer-retired public controls,
a new independent 64-task development set, and a separately generated 64-task internal
seal, while preserving the frozen runtime registry and production router.

### Constraints
- Work only on `codex/generalization-tournament`; do not modify production routing or the
  runtime model registry, deploy models, submit, merge, push, or expose credentials.
- Use only exact IDs supplied by the active `ALLOWED_MODELS`; endpoint visibility is not
  authorization. Every remote call goes through `FireworksProvider`.
- Freeze candidate prompts, role selection, datasets, graders, budgets, and hashes before
  inference. Set C is graded only after the finalist decision is written and hashed.
- Keep public task inputs separate from keys and diagnostics. Record actual provider usage,
  latency, failures, retries, parser graphs, final answers, and every regression.
- Hard-stop before 500 calls, 300,000 provider tokens, or a conservative $3.00 estimate,
  leaving at least half of the user-reported approximately $6 balance untouched.

### Steps
1. Archive and hash the 10 organizer-retired public controls as Set A.
2. Generate and integrity-audit balanced, non-overlapping 64-task Sets B and C using
   distinct template families and deterministic seeds.
3. Freeze A0 stable, A1 direct, A2 semantic graph plus deterministic renderer, A3 graph
   plus independent critic plus renderer, and A4 verified-local/direct hybrid.
4. Run Set A and a 16-task balanced Set B pilot across all five candidates; eliminate
   candidates that are clearly dominated on accuracy, failures, and token use.
5. Run surviving candidates on all Set B tasks and repeat a balanced stability slice.
6. Write and hash the finalist freeze, then execute Set C exactly once for the frozen
   finalist without using its failures for tuning.
7. Produce paired metrics, actual-token/cost ledgers, regression records, risks, and one
   submission recommendation; run deterministic tests and containment checks.

### Result
Completed. Real access preflight eliminated unreachable Gemma variants without
deployment. Staged development eliminated A1, A3, A4, MiniMax A2, and the discovered A5.
The frozen Set C run selected A2 Kimi semantic parsing over A0 by 50/64 versus 41/64 raw
correct, with 63.18% fewer provider tokens and exact paired p=0.0352. Final decision is
`DO_NOT_SUBMIT`: the research winner is not packaged and four formatting tasks exposed
an empty-output renderer failure. No further architecture research is authorized.

## EP-20260713-runtime-allowed-model-registry

### Goal
Replace every executable static Fireworks model assumption with a dynamic registry built
only from evaluator-injected `ALLOWED_MODELS`, while preserving routing, IO, failure, and
resource behavior.

### Constraints
- Work only on `codex/generalization-tournament`; do not change the stable image, deploy,
  benchmark, call Fireworks, spend credits, submit, merge, push, or expose secrets.
- Never add, rewrite, or authorize a model ID outside the parsed runtime allowlist.
- Infer only soft capabilities from ID tokens. Unknown future IDs remain eligible.
- Keep one-model, two-model, many-model, empty, duplicate, and reordered inputs safe.
- Preserve historical evidence as historical; remove it from executable selection logic.

### Steps
1. Remove the static JSON registry, compatibility ID rewrites, ranked/default model
   overrides, configured secondary model, and family-specific prompt branch.
2. Build an immutable runtime registry with general, reasoning, code, cheap, strong, and
   family capability labels inferred from exact runtime IDs.
3. Select primary and alternate models by required capability with deterministic
   order-independent tie-breaking and exact-ID enforcement.
4. Generalize the optional quality-control layer so it does not require one family.
5. Add mocked/no-network tests for every required allowlist shape and unknown IDs.
6. Update architecture, runbook, environment example, decisions, evaluation notes,
   changelog, task queue, and the two requested reports.
7. Run focused/full tests, lint, IO/eval smokes, documentation sync, and secret checks.

### Result
Completed without network calls, deployments, benchmarks, or submission. The static
Fireworks registry and ID rewrite map were removed; model selection is built only from
runtime `ALLOWED_MODELS` and uses soft capability inference with exact-ID enforcement.
The full suite passed 348 tests; repository-wide Ruff, docs sync, whitespace, and local
public/debug IO smokes passed. The empty-allowlist eval made zero remote calls and returned
controlled unavailable rows for tasks requiring remote work.

## EP-20260713-fireworks-environment-audit

### Goal
Audit the real Fireworks configuration and account without exposing secrets or spending
credits, determine the exact scored model boundary, and redesign the future architecture
tournament around the models that are actually authorized.

### Constraints
- Work only in the research worktree. Treat the original repository's untracked `.env`
  as read-only and never print, copy, persist, package, or commit it or its secret values.
- Report only configuration presence, non-secret model IDs, and configuration sources.
- Use read-only management and catalog operations. Do not deploy, benchmark, submit,
  merge, push, publish, or modify production code.
- Do not infer authorization from catalog availability or inference visibility. A model is
  scored-usable only when the runtime allowlist and endpoint both authorize it.
- Do not infer remaining credits from quota limits; report the balance unavailable unless
  the authenticated billing surface exposes it.

### Steps
1. Trace every runtime source and override path for the Fireworks variables.
2. Inspect endpoint-visible models and account control-plane state without inference calls.
3. Compare the named Gemma and Kimi models with current `ALLOWED_MODELS`.
4. Inspect active deployments, quotas, account status, and public deployment pricing.
5. Attempt a read-only billing-dashboard check without exposing credentials.
6. Produce the three requested reports and a credit-minimizing future tournament plan.

### Result
Superseded before promotion or benchmarking. The local `.env` observation was not evidence
of the organizer-injected scoring value and must not be treated as a fixed runtime model
list. Its draft reports were removed when the runtime-driven redesign was authorized.

## EP-20260713-generalization-architecture-tournament

### Goal
Determine which architecture has the strongest realistic probability of improving the
official hidden leaderboard by comparing stable production, direct remote answering,
typed semantic parsing, independent criticism, decomposition, hybrid routing, local
semantic components, compact local parsers, and one failure-driven alternative. Preserve
whole-request semantics, competition integrity, actual provider-token accounting, and
strict evidence separation; recommend submission only if an independently supported
candidate clears every material gate.

### Constraints
- Work only in `/Users/namem/Documents/tokentriage-agent-generalization-tournament` on
  `codex/generalization-tournament`, rooted at frozen reference `30b867e657c2d49f51ec82b1fcabdd3c71bf0afc`.
- Do not modify or merge `main`, alter existing worktrees, replace/push images, submit,
  expose secrets, infer unavailable remote results, or silently substitute models.
- Treat V1/V2 fragment-consumption failures and the prior corrected one-pass sealed study
  as binding evidence. Do not inspect sealed task-level failures or rerun that seal.
- Freeze the typed RequestGraph, whole-request acceptance contract, candidate manifest,
  thresholds, prompts, and dataset hashes before any new sealed execution.
- Runtime candidates receive only `task_id` and `prompt`; keys, validators, failure labels,
  categories, and expected answers remain external to candidate processes and images.
- Every remote call must use `tokentriage/providers/fireworks.py`, the registry/runtime
  allowlist intersection, and returned provider usage metadata. No credentials or
  allowlist means remote evidence is `UNAVAILABLE`, not estimated.
- Public results remain exactly `task_id` and string `answer`; diagnostics, traces, graphs,
  usage, and grading remain separate research artifacts.
- No local/parser-assisted answer is accepted unless all mandatory whole-request checks
  pass. Unsupported or ambiguous tasks fall back to direct remote answering when allowed.
- Do not execute arbitrary user code. Bounded code evaluation requires AST allowlists,
  isolation, time/resource/output limits, disabled network, and no secret access.

### Frozen hypotheses
- H0: direct strong remote answering is the accuracy ceiling and complexity may not help.
- H1: typed parsing improves formalizable tasks only when evidence spans and obligations
  make incomplete parses fail closed.
- H2: an independent critic helps only if it detects defects the parser does not reproduce.
- H3: decomposition may improve multi-clause remote answers but may cost more than it gains.
- H4: a hybrid is useful only when its exact-local accepted precision remains defensible
  on independent adversarial data and end-to-end accuracy does not regress.
- H5: lightweight/local-model components earn promotion only through positive ablation
  evidence under the 2 CPU/4 GiB/10-minute envelope.
- H6: the failure-driven A8 candidate will select the primary goal and construct a complete
  obligation ledger before any solve step, preventing fragment-first reasoning.

### Steps
1. Record worktree, commit, branch, image digests, host/toolchain/package versions,
   authorization state, and exact hashes for all reused evidence.
2. Freeze `REQUEST_GRAPH_SPECIFICATION.md`, `WHOLE_REQUEST_ACCEPTANCE_CONTRACT.md`, the
   evaluation governance plan, architecture/model manifests, and objective stop rules.
3. Implement a research-only RequestGraph schema, span/number/negation/goal/dependency/
   coreference/unit/output/residual validators, provider-role adapter, and append-only
   task-level telemetry without changing production defaults.
4. Build A0-A8 adapters. Mark role/model combinations unavailable unless both endpoint
   visibility and exact runtime authorization are confirmed; do not approximate them.
5. Use existing independent nonsealed suites and V2 adversarial evidence where provenance
   and licensing permit; add only independently sourced or independently authored
   development fixtures, with hashes and no production-generator imports.
6. Run repeated development/validation/external/adversarial comparisons, Wilson intervals,
   paired deltas, exact McNemar tests where applicable, bootstrap intervals, instability,
   actual-token, latency, failure, and selective-risk metrics.
7. Diagnose serious candidates, perform component ablations, manually inspect all cases
   when required sample counts are unavailable, and stop weak architecture lines.
8. Reproduce A0 with identical inputs/configuration where possible; audit task ordering,
   seeds, concurrency, retries, timeouts, provider/model identity, environment, cache and
   serialization effects without asserting unsupported causes.
9. Build a fresh research-only linux/amd64 image tag and run repeated `--cpus 2 --memory 4g`
   tests with output/schema/security/resource measurements. Never overwrite stable tags.
10. Complete all required reports and machine-readable evidence, reconcile README/runbook/
    architecture/decisions/eval/tasks/changelog, verify `main` and prior worktrees remain
    untouched, and issue exactly one requested final decision token.

### Validation commands
```bash
python3 -m pytest -q -p no:cacheprovider
ruff check tokentriage tests scripts
python3 scripts/run_generalization_tournament.py audit
python3 scripts/run_generalization_tournament.py validate-manifest
python3 scripts/run_generalization_tournament.py local-eval
python3 -m tokentriage.eval.run_eval --input examples/tasks.json
python3 -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
docker build --platform linux/amd64 -t tokentriage-agent:generalization-tournament-local .
git diff --check
```

### Stop rules
- Stop a line after repeated external non-transfer, unsafe accepts, higher cost than direct
  answering without accuracy gain, Docker failure, or complexity with no ablation value.
- Do not perform a new sealed run unless finalists are frozen and nonsealed evidence shows
  a credible positive path. A previously consumed sealed set is never rerun for tuning.
- If authorization remains absent, complete all credential-free evidence and classify the
  program no higher than `TOKENTRIAGE_RESEARCH_PROMISING`; if no credible external gain is
  established, the required result is `TOKENTRIAGE_NOT_READY`.

### Risks
- Existing project-generated suites can validate mechanics but not hidden generalization.
- One available remote model cannot provide independent parser/critic evidence even when
  separately sampled; same-model criticism must be labeled accordingly.
- The historical 17/19 observation lacks an archived exact evaluator bundle and may be
  irreproducible; unsupported causes must remain hypotheses.
- A complete RequestGraph can still be semantically wrong; evidence spans and abstention
  reduce risk but do not certify model understanding.

### Result
Completed without a new seal, push, merge, image publication, or submission. The frozen
obligation-led local tier solved the requested whole-request example, accepted all 100
safe arithmetic controls, and rejected all 1,500 unsafe cases in the independent final
adversarial suite (100% accepted precision; 95% Wilson lower bound 96.30%). It rejected
all 100 safe knowledge controls and accepted 0/3,500 tasks in the separate source-native
external suite, so the line was stopped without post-result tuning. Remote A1-A5/A8 model
roles were unavailable because credentials, base URL, and `ALLOWED_MODELS` were absent.
Stable and research-control images each produced one output hash across 12 constrained
linux/amd64 runs; the research-control p95 was 3.955 seconds at 48.57 MiB peak RSS. No
architecture established an end-to-end gain. Final decision: `TOKENTRIAGE_NOT_READY`.

## EP-20260712-local-super-router

### Goal
Build and independently validate a staged local-first super router that preserves the
stable runtime's correctness and output safety while materially reducing Fireworks
tokens through proof-carrying exact engines, a provenance-tracked factual database,
calibrated acceptance, objective verification, and bounded allowlisted escalation.

### Constraints
- Work only in `/Users/namem/Documents/tokentriage-agent-local-super-router` on
  `codex/local-super-router`; do not modify or merge `main`.
- Preserve public output as exactly `task_id` plus string `answer`; diagnostics and
  evidence stay separate.
- All remote calls remain centralized in `tokentriage/providers/fireworks.py` and must
  intersect the exact runtime `ALLOWED_MODELS`.
- No hidden/public prompt memorization, task-ID routing, answer leakage, arbitrary
  runtime APIs, credentials, or evaluator keys in runtime or Docker.
- The final knowledge database must contain at least 25,000 deduplicated, valid,
  provenance-complete canonical fact records from at least five reusable authoritative
  or established open-data sources. Aliases, paraphrases, index/FTS rows, fixtures,
  duplicate language variants, and malformed/unsupported records do not count.
- Canonical facts, aliases, entities, predicates, sources, and index rows are reported
  separately. Fewer than 25,000 valid canonical facts blocks `SUPER_ROUTER_RELEASE_READY`.
- Source licenses and redistribution rights fail closed; competitor code with no license
  is not copied.
- Classifier, local engines, calibration, candidate manifests, and benchmark splits use
  prompt-visible fields only and family-disjoint validation.
- Freeze every tournament candidate. Sealed inputs expose only `task_id` and `prompt`;
  expected answers remain external. Run the fresh sealed suite once after freeze and do
  not tune or rerun candidates after inspecting results.
- Do not alter, retag, or republish the stable image. Do not submit automatically.
- Research limits are 3,000 remote calls and 5,000,000 provider tokens; stop at 90% or
  when a hypothesis cannot meet promotion gates.

### Starting evidence
- Base: `origin/main` at `2bf24c983b827150cd73a4f5b33dcc4ff464a696`.
- Stable production source/image: `53c4f85` /
  `futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64`.
- Stable source audit: `reports/SUPER_ROUTER_STABLE_BASELINE_AUDIT.md`.
- External audit: `reports/COMPETITOR_SUPER_ROUTER_AUDIT.md` and
  `research/data/competitor_architectures.csv`.
- Fresh base validation: 339 tests passed; credential-free local-only six-task smoke
  preserved ordered public output and scored 3/6 on its synthetic fixture.

### Steps
1. Freeze benchmark schemas, generator families, integrity checks, candidate interface,
   and append-only compute/call ledgers before broad solver work.
2. Build reproducible source download/normalization pipelines and a compact indexed
   SQLite knowledge database; validate provenance, licenses, canonical uniqueness,
   contradictions, per-domain breadth, size, startup, and lookup latency.
3. Implement prompt-only multi-label domain classification and rich contract inference;
   generate a family-disjoint adversarial classifier suite and calibrate exact-route
   precision.
4. Implement independently authored math/unit/symbolic, finite-logic, code execution and
   templates, NER, sentiment, extractive summary, literal formatting, and factual
   retrieval engines behind a unified immutable candidate/proof interface.
5. Add side-effect-free domain verifiers, acceptance calibration, explicit abstention,
   and tier feature flags. Integrate them into the router before the optional local-model
   and allowlisted remote tiers.
6. Generate the 15,000–25,000-task development/validation/sealed framework with recorded
   seeds, family manifests, independent validators, duplicate/leakage audits, and frozen
   hashes. Smaller development suites may guide early work but cannot satisfy promotion.
7. Evaluate engines independently, then freeze and compare S0–S10 on nonsealed suites;
   stop candidates that cannot meet accuracy/precision/token gates.
8. Audit optional local GGUF roles under 4 GB/2 CPU and promote only measured roles with
   positive paired value and no false-accept regression.
9. Freeze finalists and sealed hashes, execute the fresh seal exactly once, and report
   paired McNemar/bootstrap analysis without post-seal tuning.
10. Build from a clean Git archive and certify linux/amd64 IO durability, 4 GB/2 CPU,
    deadlines, image contents, licenses, security, and failure matrix.
11. Update architecture/decision/eval/runbook/task/changelog/evidence docs, create coherent
    tested staged commits, push only `codex/local-super-router`, and issue one objective
    final decision plus continuation instructions.

### Validation commands
```bash
python3 -m pytest -q -p no:cacheprovider
ruff check tokentriage tests scripts
python3 scripts/build_knowledge_base.py --verify
python3 scripts/generate_super_router_benchmarks.py --verify
python3 scripts/audit_benchmark_integrity.py
python3 scripts/evaluate_super_router.py --candidate-manifest configs/super_router/candidates.json
python3 -m tokentriage.eval.run_eval --input examples/tasks.json
python3 -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
git diff --check
```

### Risks
- Reusable authoritative data may not support every suggested domain breadth target;
  shortfalls must be reported and compensated only with other licensed relevant facts.
- Large generated suites can be internally consistent but distributionally unrealistic;
  independent templates, adversarial negatives, and a one-pass seal reduce but do not
  eliminate that risk.
- A structural verifier can reject malformed output without proving semantic truth.
- A local model may fail quality, memory, startup, or latency gates and remain disabled.
- Runtime model availability and allowlists can drift between research and competition.
- The stable competition observation is historical and cannot be freshly reproduced
  without the hidden evaluator.

### Result
Local research completed with outcome `SUPER_ROUTER_RESEARCH_PROMISING`. The branch built
98,309 canonical facts from seven sources, a 19,000-task family-disjoint benchmark,
proof-carrying exact engines, and calibrated router integration. Validation was
3,654/3,792 at 100% accepted precision. The one-pass local seal produced S1
3,192/3,792 and S2 3,764/3,792 with 572 gains, zero regressions, and zero provider
tokens. Clean-archive linux/amd64 Docker certification passed under 4 GB/2 CPU, including
forced-kill durability and leakage checks. Promotion is blocked by absent runtime remote
authorization/same-seal S0-S10 evidence and remaining science/chemistry breadth gaps; no
image was pushed or submitted and `main` remains unchanged.

## EP-20260712-stable-public-reconstruction

### Goal
Rebuild the public research project directly on `main` around the verified
gate-optimized production commit `53c4f85`, while preserving post-89.5% V5/A6
work as explicitly non-promoted research evidence and keeping private evaluator
material out of the public tree.

### Constraints
- Production runtime files must match the verified stable commit exactly.
- Do not merge PR #1 or any V5/A6 production implementation into `main`.
- Public results must remain `task_id` plus string `answer`; diagnostics stay separate.
- Publish no credentials, model weights, sealed answers, raw provider responses,
  private task data, temporary outputs, or machine-specific absolute paths.
- Competition observations and proxy experiments must remain clearly separated.

### Steps
1. Inventory stable runtime files, image metadata, tags, reports, tests, and post-89.5 research artifacts.
2. Restore only the stable production snapshot and safe regression tests from `53c4f85`.
3. Rewrite public docs, evidence registries, research audits, and the scientific paper around the stable architecture.
4. Fix the CI import-path failure and add reproducible paper claim validation where practical.
5. Run tests, Ruff, docs/claim checks, paper build and page QA, Docker smoke, security scans, and exact-source comparison.
6. Commit and push `main`, close PR #1 without merging, verify green CI, and publish an exact-commit stable release.

### Validation commands
```bash
python -m pytest
ruff check tokentriage tests scripts paper/scripts
python scripts/check_docs_sync.py
python paper/scripts/validate_claims.py
make -C paper clean all
git diff --check
```

### Risks
- Historic competition results are observations rather than reproducible local evaluations.
- Research-branch artifacts may contain private benchmark material and require exclusion.
- A paper can accidentally blur stable production evidence with failed A6/V5 experiments;
  the registries and claim validator must fail closed on that classification.

### Result
Completed on `main`. The Docker-referenced runtime is byte-identical to
`53c4f85`, the local rebuild reproduced the stable manifest digest, and an
offline six-task container smoke preserved the public string-answer schema.
Validation passed with 339 tests, Ruff, docs sync, claim checks, and diff checks.
The 14-page paper compiled with ten reproducible figures, no missing references
or citations, and no overfull boxes; every page was visually inspected. PR #1
was closed without merging and its branch/tags were preserved.


## EP-20260710-v4-maximum-accuracy-research

### Goal
Build the strongest evidence-backed accuracy-first candidate without claiming
hidden-evaluation certainty: audit benchmark integrity, freeze a broad
development/holdout suite, measure every available backend, compare staged
multi-call architectures, and select only a measured winner.

### Constraints
- Keep public rows limited to `task_id` and `answer`; write diagnostics separately.
- Use only models in the runtime `ALLOWED_MODELS`; never print credentials.
- Preserve V3 artifacts and Docker tags; do not commit, push, or submit.
- Do not encode benchmark task IDs, prompts, or expected answers into production logic.
- Treat local and synthetic benchmark results as proxy evidence, not hidden-score claims.

### Steps
1. Audit datasets, validators, route/cache boundaries, existing artifacts, local-model files, and allowed remote models.
2. Freeze an explicit development/holdout suite with provenance, integrity checks, category balance, and task-disjoint templates.
3. Run direct backend benchmarks for every local GGUF and allowed Fireworks model/strategy.
4. Compare B0 control, higher-budget repair, independent solves, critic/revision, self-consistency, and measured local-assisted variants.
5. Select the best architecture using paired strict-correctness changes, then test it once on the untouched holdout.
6. Build and smoke unpushed linux/amd64 candidate images; record measured limits and a final decision.

### Risks
- A synthetic suite cannot prove hidden leaderboard accuracy or support a 100% hidden-score claim.
- CPU GGUF runtimes may be impractical despite useful task accuracy.
- A one-model Fireworks allowlist can limit independent adjudication and diversity.
- Repeated sampling can overfit a small development suite or add cost without real accuracy gain.

### Interim result
The first direct measurements established a material benchmark-integrity limit.
On the generated V4 suite, strict-final plus `reasoning_effort=none` reached
87/88 development and 43/44 untouched holdout with zero truncations. The two
only misses were an accent-equivalent factual answer and a rounded repeating
decimal, which are strict-normalization artifacts rather than evidence of
general answer quality. On the pre-existing harder 80-task stress suite, the
same configuration reached only 47/80. The synthetic V4 suite is therefore
retained as a format/truncation diagnostic, not used to select a production
runtime or claim 100% readiness. The next justified external requirement is a
broader independent model allowlist or a substantially stronger held-out suite.

## EP-20260710-kimi-truncation-contract-experiment

### Goal
Use the frozen 12-task hard suite to determine whether Kimi K2P6's V3 failures
come from completion caps, final-only prompting, response-mode incompatibility,
or model quality; apply only the best measured single-model configuration.

### Constraints
- Keep the V3 router architecture, expected answers, and public output schema unchanged.
- Use only `accounts/fireworks/models/kimi-k2p6` from the current allowlist.
- Preserve A0 and write every real variant to its own ignored artifact directory.
- No ensemble, judge, local model, adaptive sampling, push, or submission.

### Steps
1. Add experiment-only request controls and raw sanitized telemetry to the direct-provider benchmark.
2. Run A1–A4 on the same 12 tasks; run A5 only if budgeting is material.
3. Compare strict correctness, validation, truncation, reliability, latency, and task-level recovery.
4. Apply only the winning measured provider configuration, then test, build a new tag, and run one remote smoke.

### Risks
- The one-model allowlist prevents a model-quality comparison.
- The hard 12-task suite is too small to estimate hidden leaderboard accuracy.
- Increased budgets can remove truncation without improving correctness.

### Result
The direct benchmark scaffold, isolated artifacts, telemetry, partial-run
persistence, tests, and A0–A5 comparison are complete. A3 (A1 budgets,
baseline prompt, contract-native response mode, default reasoning) won at 8/12
strict, 9/12 contract-valid, and 3/12 truncated. The final linux/amd64 image
and remote smoke passed; no commit, push, or submission was made.


## EP-20260710-v3-accuracy-single

### Goal
Replace the submission path with an accuracy-first, single-Fireworks-model
baseline: only proof-backed deterministic answers may bypass Fireworks; all
remote answers must parse and pass a structural contract validator before being
returned or cached.

### Constraints
- Keep `/input/tasks.json` to `/output/results.json` and public rows limited to
  `task_id` and `answer`.
- Do not use local-model drafting, Gemma judging, ensembles, adaptive sampling,
  Docker pushes, leaderboard submissions, or live Fireworks calls.
- Preserve the existing local-model code only behind explicit non-primary flags.
- Do not commit generated artifacts, model weights, or credentials.

### Steps
1. Audit tracked model source, fallback paths, provider error handling, eval
   mode handling, reports, Docker configuration, and tests.
2. Add canonical category aliases, answer-contract inference, conservative
   response parsing, structural validation/repair, sanitized diagnostics, and a
   proof-backed deterministic whitelist.
3. Route `ACCURACY_MODE=true` through at most two validated Fireworks attempts;
   reject invalid candidates and cache only accepted final answers.
4. Make model selection ranking/allowlist enforcement and eval remote state
   explicit; add direct-provider and backend-only benchmark support.
5. Update documentation, reports, task status, changelog, and regression tests;
   run pytest, Ruff, evals, and an unpushed linux/amd64 Docker build/smoke.

### Risks
- No real Fireworks calls are authorized in this pass, so provider reachability
  and model ranking remain unverified runtime configuration.
- Docker availability and linux/amd64 emulation may be absent locally; record
  any inability transparently rather than masking it.

### Result
Completed without a commit. Added the strict accuracy route, parser/validator,
sanitized diagnostics, bounded provider retries, model allowlist/ranking,
explicit eval preflight, direct benchmark changes, and backend reality check.
Mocked tests passed; the no-secret Linux Docker build/smoke passed; no Fireworks
call, Docker push, or leaderboard submission occurred.


## ExecPlan template

```md
## EP-YYYYMMDD-short-name

### Goal
One paragraph describing the outcome.

### Constraints
- Accuracy threshold must not regress.
- Remote calls must remain behind router gate.
- Output contract must remain compatible.

### Files to inspect first
- `tokentriage/router.py`
- `tokentriage/verifier.py`
- `docs/ARCHITECTURE.md`
- `docs/EVAL_REPORT.md`

### Steps
1. Add or adjust tests.
2. Implement minimal code change.
3. Run tests/eval.
4. Update docs/tasks/changelog.

### Validation commands
```bash
pytest
python -m tokentriage.eval.run_eval --input examples/tasks.json
```

### Risks
- ...

### Result
Fill in after completion.
```

## EP-20260710-risk-aware-routing

### Goal
Upgrade the router from a deterministic-heavy local baseline into an
accuracy-first risk-aware cascade. Safe tasks should still finish locally, while
uncertain high-risk prompts should prefer Fireworks fallback when runtime
credentials and allowed models are available.

### Constraints
- Preserve the public `task_id` and `answer` output contract.
- Keep Fireworks calls centralized in `tokentriage/providers/fireworks.py`.
- Do not make live Fireworks calls in tests.
- Do not hardcode task answers or task-id-specific behavior.
- Keep Docker/local-only operation valid without `.env`.

### Files to inspect first
- `tokentriage/router.py`
- `tokentriage/route_policy.py`
- `tokentriage/config.py`
- `tokentriage/providers/fireworks.py`
- `tokentriage/features.py`
- `tokentriage/local_solvers/*`
- `tests/test_router.py`
- `tests/test_fireworks_provider.py`
- `docs/ARCHITECTURE.md`
- `docs/EVAL_REPORT.md`

### Steps
1. Add a task-risk classifier with safe/medium/high assessments and reasons.
2. Add `ROUTER_STRATEGY=accuracy_first|token_first` and wire it into router fallback behavior.
3. Strengthen Fireworks allowed-model selection and bounded task-type prompts.
4. Add mocked tests for high-risk remote fallback, safe deterministic routing, provider failure, model selection, and output contract.
5. Add hidden-eval-style fixtures across all requested categories.
6. Update README, architecture, project brief, eval report, tasks, decisions, and changelog.
7. Run tests, evals, diff check, and Docker smoke if available; commit tracked changes.

### Validation commands
```bash
.venv/bin/python -m pytest
git diff --check
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks_hidden_style.json --mode router
docker build --platform linux/amd64 -t tokentriage-agent:test .
docker run --rm -v "$PWD/input:/input" -v "$PWD/output:/output" tokentriage-agent:test
```

### Risks
- Synthetic hidden-style fixtures can guide route behavior but cannot prove
  hidden leaderboard accuracy.
- Accuracy-first remote fallback can increase Fireworks token use when
  credentials are present.
- Bounded prompts improve format control but do not replace a full schema retry
  strategy.

### Result
Completed. Added `tokentriage/risk.py`, `ROUTER_STRATEGY=accuracy_first`,
task-type-aware Fireworks model selection from `ALLOWED_MODELS`, bounded remote
prompts, risk metrics, and hidden-style fixtures. High-risk deterministic
candidates are kept as fallbacks but do not block remote fallback when remote is
enabled. Validation: `.venv/bin/python -m pytest` passed with 63 tests;
`git diff --check` passed; `examples/tasks.json` router eval was 6/6 with zero
remote calls; `examples/tasks_extended.json` router eval was 45/46 with zero
remote calls; blank-credential hidden-style router dry-run was 21/36 with 15
controlled `remote_unavailable` decisions; Docker build and linux/amd64 run
exited 0 and produced public `task_id`/`answer` rows.

## EP-20260710-local-model-benchmark-gemma

### Goal
Add a validator-based local-model benchmark, optional GGUF local model backend,
model-strategy tournament script, and Gemma-via-Fireworks judge/repair layer so
router choices can be measured instead of guessed.

### Constraints
- Preserve `/input/tasks.json` to `/output/results.json`.
- Public output remains only `task_id` and `answer`.
- Do not require real GGUF models, Fireworks credentials, Hugging Face tokens, or
  network access in normal tests.
- Do not download model weights during tests or Docker build.
- Fireworks/Gemma calls must use `FIREWORKS_BASE_URL` and models from
  `ALLOWED_MODELS`.
- Do not commit `.env`, `output/`, caches, `models/`, or `*.gguf`.

### Files to inspect first
- `tokentriage/router.py`
- `tokentriage/config.py`
- `tokentriage/providers/fireworks.py`
- `tokentriage/models/local_llm.py`
- `docs/ARCHITECTURE.md`
- `docs/EVAL_REPORT.md`

### Steps
1. Add benchmark validator engine and offline tests.
2. Add optional local GGUF backend and local model strategy benchmark script.
3. Add Gemma judge module with strict allowed-model selection and graceful fallback.
4. Add 120-task validator-based benchmark dataset.
5. Add model download helper scripts that do not run automatically.
6. Wire optional GGUF/Gemma into router without changing public output.
7. Update README, architecture, eval report, docs, tasks, decisions, changelog,
   Dockerfile, `.gitignore`, and `.env.example`.
8. Run pytest, diff check, eval smoke, and Docker smoke; commit.

### Validation commands
```bash
.venv/bin/python -m pytest
git diff --check
docker build --platform linux/amd64 -t tokentriage-agent:test .
docker run --rm --platform linux/amd64 -v "$PWD/input:/input:ro" -v "$PWD/output:/output" tokentriage-agent:test
python -m json.tool output/results.json
```

### Risks
- Local GGUF quality and latency cannot be known until real model files are
  benchmarked under the 4GB/2 vCPU target.
- Gemma judge can improve quality control but still consumes Fireworks tokens
  and needs real credentialed calibration.
- Validator benchmarks are synthetic and should not be reported as hidden
  leaderboard performance.

### Result
Completed. Added a 121-task validator benchmark, offline validators, optional
GGUF adapter, local strategy tournament script, GGUF download helpers, and
Gemma-via-Fireworks judge/repair/arbitration that uses only allowed Gemma model
IDs. Validation: `.venv/bin/python -m pytest` passed with 82 tests;
`git diff --check` passed; router eval on `examples/tasks.json` stayed 6/6 with
zero remote calls; deterministic-only local benchmark was 44/121 validator
passes with recommendation `too_inaccurate`; linux/amd64 Docker build and run
exited 0 and produced 6 public rows containing only `task_id` and `answer`.

## EP-20260710-hard-benchmark-local-ux

### Goal
Add a harder category-balanced benchmark suite, compact local prompt/output
cleanup, stop-sequence controls, and a strategy-summary workflow so local GGUF
benchmarking is observable and comparable across candidate models.

### Constraints
- Preserve the official `/input/tasks.json` to `/output/results.json` harness.
- Keep normal pytest independent of real GGUF files.
- Do not download model weights during tests or Docker builds.
- Do not enable local GGUF in the router by default.
- Keep Fireworks usage behind the existing provider and allowed-model guard.

### Files to inspect first
- `scripts/benchmark_model_strategies.py`
- `tokentriage/models/local_gguf.py`
- `tokentriage/config.py`
- `tokentriage/router.py`
- `docs/ARCHITECTURE.md`
- `docs/LOCAL_MODEL_BENCHMARKING.md`
- `docs/LOCAL_LLM_CANDIDATES.md`

### Steps
1. Add hard benchmark datasets and deterministic subsets.
2. Add local answer postprocessing and stop-sequence controls.
3. Add progress-aware benchmark summary tooling and a quick-suite shell script.
4. Add strategy metrics and recommendation labels for hard-category runs.
5. Update docs, config placeholders, tasks, decisions, changelog, and eval notes.
6. Run tests, diff check, and a no-model Docker smoke.
7. Optionally run a deterministic-only hard benchmark if it helps document the new baseline.

### Validation commands
```bash
.venv/bin/python -m pytest
git diff --check
docker build --platform linux/amd64 -t tokentriage-agent:test .
docker run --rm --platform linux/amd64 -v "$PWD/input:/input:ro" -v "$PWD/output:/output" tokentriage-agent:test
python -m json.tool output/results.json
```

### Risks
- Hard benchmark files can drift unless the subset generation rule stays deterministic.
- Prompt cleanup can accidentally over-normalize valid structured answers if the
  heuristics are too aggressive.
- Strategy recommendations are useful for ranking, but they still need real
  model runs before they become policy.

### Result
Completed. Added the hard validator benchmark suite with 16/32 deterministic
subsets, answer-only GGUF prompt controls, local answer postprocessing, stop
sequence overrides, a compact benchmark summary CLI, and a quick-suite shell
wrapper. Updated docs, config placeholders, and task tracking to match the new
workflow. Validation: `.venv/bin/python -m pytest` passed with 96 tests; `git
diff --check` passed; Docker build succeeded; no-model Docker smoke on
`examples:/input` and `output:/output` exited 0 and wrote `output/results.json`.

## EP-20260710-hard-benchmark-calibration

### Goal
Calibrate the hard benchmark against the failed official hidden score, run the
first local GGUF strategy comparison on hard tasks, and record a preliminary
local-model policy recommendation without enabling it by default.

### Constraints
- Preserve `/input/tasks.json` to `/output/results.json` and public
  `task_id`/`answer` output.
- Do not run Fireworks or network calls.
- Keep normal tests independent of real GGUF files.
- Do not commit `.env`, `output/`, caches, `models/`, or `*.gguf`.
- Treat Mac benchmark results as proxy data, not linux/amd64 final evidence.

### Files to inspect first
- `scripts/run_local_model_quick_suite.sh`
- `scripts/benchmark_model_strategies.py`
- `scripts/summarize_benchmark_results.py`
- `benchmarks/hard_model_benchmark_tasks*.json`
- `configs/local_model_policy.example.json`
- `docs/EVAL_REPORT.md`
- `docs/TASKS.md`

### Steps
1. Update the quick-suite script to run Qwen 1.5B, Qwen 3B, and Phi strategies
   on the hard-16 subset while skipping missing model files.
2. Run deterministic-only old-agent proxy benchmarks on hard-16, hard-32, full
   hard, and hidden-style fixtures.
3. Decide if the hard benchmark is plausible or needs harder tasks.
4. Run the local model quick suite on hard-16, summarize results, and inspect
   failures for continuation or formatting issues.
5. Select the top two strategies and run hard-32 only for those.
6. Write benchmark realism and local strategy recommendation reports.
7. Update config/docs/tasks/changelog, then run tests, diff check, and no-model
   Docker smoke before committing.

### Validation commands
```bash
.venv/bin/python -m pytest
git diff --check
docker build --platform linux/amd64 -t tokentriage-agent:test .
docker run --rm --platform linux/amd64 -v "$PWD/input:/input:ro" -v "$PWD/output:/output" tokentriage-agent:test
python -m json.tool output/results.json
```

### Risks
- The hard benchmark may still overstate or understate hidden accuracy.
- Local GGUF performance on macOS may not match linux/amd64 Docker behavior.
- Strategy rankings from 16 or 32 tasks can be noisy.

### Result
Completed TASK-025. Old-agent proxy calibration showed the hard suite is a stress
benchmark, not a realistic hidden-score proxy: deterministic-only scored 0/80 on
the hard suite and 18/36 on the hidden-style fixture. The multi-model hard-16
quick suite selected Phi-3.5 Mini as the top candidate, and the hard-32 follow-up
showed `phi_one_shot` and `phi_self_consistency_2` both at 21/32, with one-shot
faster. Added benchmark reports, a disabled-by-default preliminary policy config,
docs, and tests. Validation: `.venv/bin/python -m pytest` passed with 101 tests;
`git diff --check` passed; linux/amd64 Docker build succeeded; no-model Docker
smoke using `examples:/input` and `output:/output` exited 0 and wrote 6 public
rows with only `task_id` and `answer`.

## EP-20260710-v2-submission-policy

### Goal
Prepare a competition-ready v2 submission candidate by adding MIT licensing,
submission/security checklists, a guarded local GGUF policy loader, safe
Fireworks micro-benchmark tooling, Gemma ablation planning, Docker local-model
image workflow, and reports that turn the 21.1% failed-score signal into an
accuracy-first v2 plan without overclaiming hidden performance.

### Constraints
- Preserve the official `/input/tasks.json` to `/output/results.json` harness
  and public `task_id`/`answer` output.
- Do not run real Fireworks calls unless `RUN_REAL_FIREWORKS_BENCH=1` and budget
  env/config checks pass.
- Do not commit `.env`, `output/`, caches, `models/`, `*.gguf`, or temporary
  Docker build contexts.
- Keep normal pytest independent of real GGUF files, Fireworks credentials,
  network, and Hugging Face access.
- Keep GGUF disabled by default and use it only behind explicit env and
  category/verifier gates.

### Files to inspect first
- `tokentriage/config.py`
- `tokentriage/router.py`
- `tokentriage/models/local_gguf.py`
- `tokentriage/gemma_judge.py`
- `tokentriage/providers/fireworks.py`
- `scripts/benchmark_model_strategies.py`
- `Dockerfile`
- `.dockerignore`
- `docs/SUBMISSION.md`
- `reports/LOCAL_MODEL_STRATEGY_RECOMMENDATION.md`

### Steps
1. Add MIT `LICENSE`, submission checklist, security workflow, leaderboard
   baseline, Fireworks benchmark plan/summary, Gemma ablation plan, Docker v2
   local-model image docs, and research draft.
2. Add guarded local model policy parsing/loading and wire it into router GGUF
   construction and category gating without changing default behavior.
3. Add safe Fireworks tiny benchmark script with dry-run and budget guards.
4. Add local-model image build script that copies exactly one selected GGUF into
   a temporary build context and refuses unsafe inputs.
5. Run/summarize existing hard-suite outputs, run Docker local-model stress when
   available, and record only committed markdown summaries.
6. Add tests for license/docs/policy loader/build script/Fireworks dry-run/output
   schema requirements.
7. Run pytest, diff check, Docker no-model smoke, and commit intended tracked
   files only.

### Validation commands
```bash
.venv/bin/python -m pytest
git diff --check
docker build --platform linux/amd64 -t tokentriage-agent:test .
docker run --rm --platform linux/amd64 -v "$PWD/input:/input:ro" -v "$PWD/output:/output" tokentriage-agent:test
python -m json.tool output/results.json
```

### Risks
- Docker local-model stress may fail if the no-model image lacks
  `llama-cpp-python`; that should be documented rather than hidden.
- The leaderboard task-count inference is plausible but not proven.
- Local GGUF benchmark results remain proxy evidence until linux/amd64 stress and
  hidden leaderboard scoring confirm them.

### Result
Completed code and documentation preparation for v2. Added MIT license,
submission checklist/security workflow, leaderboard baseline, guarded local GGUF
policy loader, safe Fireworks tiny benchmark script, one-GGUF local-model image
workflow, Gemma ablation plan, Docker stress report, and research draft. Fresh
hard-16 local benchmark confirmed Phi one-shot at 10/16 and faster than Phi
self-consistency. Mounted-model stress in the normal Docker image failed before
inference for Phi, Qwen3, and Qwen1.5B because `llama-cpp-python` is absent,
confirming a dedicated local-model image is needed. Validation:
`.venv/bin/python -m pytest` passed with 111 tests; `git diff --check` passed;
linux/amd64 no-model Docker build and smoke run passed and wrote 6 public rows
with only `task_id` and `answer`. Real Fireworks benchmark was not run because
`RUN_REAL_FIREWORKS_BENCH=1` was not enabled.

## EP-20260707-initial-router-hardening

### Goal
Turn the scaffold into a robust Track 1 baseline by validating IO, keeping remote fallback optional, and recording route decisions for threshold tuning.

### Constraints
- No live Fireworks calls in tests.
- No benchmark-specific answer memorization.
- Debug metadata must be off by default.

### Steps
1. Confirm participant guide IO contract.
2. Add adapter tests for any newly discovered field names.
3. Run `remote_all` baseline if API key is available.
4. Add per-task-type eval table to `docs/EVAL_REPORT.md`.
5. Tune thresholds conservatively.

### Validation commands
```bash
pytest
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
python -m tokentriage.eval.run_eval --input examples/tasks.json
```

### Result
Completed. README and submission-facing docs are English; `docs/SUBMISSION.md`
was added; the credentialed Fireworks small-fixture baseline is documented as
6 remote calls, 1115 provider tokens, and 1/6 exact-match accuracy; and local
fixture claims were reframed as fixture evidence rather than hidden leaderboard
performance. Generated `output/submission_router_extended.json` locally and
validated that it contains public rows with only `task_id` and `answer`.
Validation: `.venv/bin/python -m pytest` passed, `git diff --check`
passed, and final router eval on `examples/tasks_extended.json` preserved one
intentional unknown/mixed unresolved task.

## EP-20260709-track1-docker-compliance

### Goal
Verify final Track 1 Docker harness compliance, confirm env-only Fireworks
configuration, keep local-only operation valid, and cover all eight requested
capability categories including code generation.

### Constraints
- Do not read or commit `.env`.
- Do not commit ignored output artifacts.
- Preserve `/input/tasks.json` to `/output/results.json`.
- Preserve public output as `task_id` and `answer` only.
- Keep runtime lightweight for 10 minutes, 4GB RAM, and 2 vCPU.

### Files to inspect first
- `Dockerfile`
- `.dockerignore`
- `tokentriage/config.py`
- `tokentriage/providers/fireworks.py`
- `tokentriage/main.py`
- `tokentriage/io_contract.py`
- `tokentriage/local_solvers/*`
- `README.md`
- `docs/SUBMISSION.md`

### Steps
1. Verify Docker entrypoint and default input/output paths.
2. Add minimal code-generation coverage if missing.
3. Ensure Fireworks base URL, credentials, and allowed models come from env.
4. Run pytest, diff check, Docker build, and Docker harness smoke run.
5. Update README, runbook, submission docs, tasks, eval report, and changelog.
6. Commit the compliance pass.

### Validation commands
```bash
.venv/bin/python -m pytest
git diff --check
docker build -t tokentriage-agent .
docker run --rm -v "$PWD/examples:/input:ro" -v "$PWD/output:/output" tokentriage-agent
```

### Risks
- Hidden benchmark code-generation tasks may require remote fallback or a real
  code-generation model beyond the tiny deterministic templates.

### Result
Completed code and documentation compliance updates. Added `.dockerignore`,
required `FIREWORKS_BASE_URL` from env before remote calls, added deterministic
coverage for simple Python code-generation prompts, and updated README/runbook/
submission/eval/task docs with Track 1 harness notes. Validation:
`.venv/bin/python -m pytest` passed with 49 tests, `git diff --check` passed,
local harness-equivalent `INPUT_PATH=/tmp/.../tasks.json OUTPUT_PATH=/tmp/.../results.json`
smoke produced public `task_id`/`answer` rows, and final router eval on
`examples/tasks_extended.json` was 45/46 with route breakdown
`deterministic=44`, `cache=1`, `remote_unavailable=1`. Docker build/run could
not be executed in this environment because the `docker` CLI was not installed.

## EP-20260707-extended-local-eval

### Goal
Complete TASK-006 by adding an extended synthetic fixture set and improving reliable deterministic solvers before any credentialed Fireworks evaluation.

### Constraints
- Preserve public `task_id`/`answer` output by default.
- Do not make live Fireworks calls in tests or dry-run evals.
- Do not hardcode answers by task id; only use prompt features, deterministic patterns, or tiny documented local facts.
- Prefer unavailable/fallback over hallucinated local answers.

### Files to inspect first
- `tokentriage/local_solvers/*`
- `tokentriage/features.py`
- `tokentriage/verifier.py`
- `tokentriage/eval/*`
- `examples/tasks.json`
- `tests/*`

### Steps
1. Add scoring support for `expected_answer` fixtures.
2. Add `examples/tasks_extended.json` with at least 30 synthetic labeled tasks.
3. Improve deterministic solvers for reliable math, formatting, sentiment, NER, summarization, code-debug/output, factual QA, and logic patterns.
4. Add direct solver tests plus router/eval/report contract tests.
5. Update README, runbook, architecture, decisions, eval report, tasks, and changelog.
6. Run pytest and router/local_only/remote_all dry-run evals on both fixture sets with Fireworks env blanked.

### Validation commands
```bash
.venv/bin/python -m pytest
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router --metrics-output output/router_metrics.json --decision-log-output output/router_decisions.jsonl --failure-report-output output/router_failures.json --calibration-output output/router_calibration.json
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode router --metrics-output output/router_extended_metrics.json --decision-log-output output/router_extended_decisions.jsonl --failure-report-output output/router_extended_failures.json --calibration-output output/router_extended_calibration.json
```

### Risks
- Synthetic fixtures can overstate real benchmark accuracy.
- Conservative deterministic patterns may leave some answerable tasks for remote fallback.
- Dry-run `remote_all` remains a credential/config check, not a remote quality baseline.

### Result
Completed TASK-006. Added `examples/tasks_extended.json` with an extended synthetic fixture;
expanded deterministic solvers for math, formatting, sentiment, NER, factual QA,
summarization, code_debug, and logic; added regression tests; updated docs and eval
reports. Validation: `.venv/bin/python -m pytest` passed with 48 tests; dry-run evals
on `examples/tasks.json` and `examples/tasks_extended.json` made zero real Fireworks
calls.

## EP-20260709-submission-readiness

### Goal
Prepare TokenTriage Agent for hackathon submission by making repository-facing
documentation English, correcting over-strong local-vs-remote claims, documenting
the real Fireworks baseline honestly, and generating a public submission-shaped
JSON artifact locally.

### Constraints
- Do not read, print, stage, or commit `.env` or secrets.
- Do not commit ignored output artifacts unless explicitly required.
- Preserve the public `task_id` and `answer` output contract.
- Treat local fixture metrics as regression evidence, not hidden leaderboard results.

### Files to inspect first
- `README.md`
- `docs/EVAL_REPORT.md`
- `docs/RUNBOOK.md`
- `docs/TASKS.md`
- `docs/DECISIONS.md`
- `docs/ARCHITECTURE.md`
- `CHANGELOG.md`
- `examples/tasks_extended.json`
- `tokentriage/main.py`
- `tokentriage/eval/run_eval.py`

### Steps
1. Search for Cyrillic text and remove or translate it.
2. Rewrite README and add `docs/SUBMISSION.md`.
3. Record the credentialed Fireworks baseline and honest interpretation.
4. Generate and validate `output/submission_router_extended.json` without committing it.
5. Run pytest, final router eval, and whitespace checks.
6. Stage only intended tracked docs/code changes and commit.

### Validation commands
```bash
.venv/bin/python -m pytest
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode router --metrics-output output/router_final_metrics.json --decision-log-output output/router_final_decisions.jsonl --failure-report-output output/router_final_failures.json --calibration-output output/router_final_calibration.json
git diff --check
```

### Risks
- Local fixtures can overstate hidden leaderboard performance.
- The small Fireworks exact-match baseline may understate semantic remote quality
  because fixture answers are strict and compact.

### Result
Pending.
