# PLANS.md — ExecPlans for long Codex tasks

Use this file for multi-step changes that touch multiple modules. Keep each plan concrete and executable.

## EP-20260712-scientific-paper

### Goal
Create a self-contained scientific LaTeX paper and reproducible experimental
record for the frozen A6.1 release. Trace every quantitative claim to classified
evidence, report negative results and validity threats, compile and visually
inspect `paper/main.pdf`, and publish only research/documentation commits after
the immutable production release.

### Constraints
- Work only in `/Users/namem/Documents/tokentriage-agent-post-895-lab` on
  `codex/post-895-pareto-optimization` after frozen commit `3ac4e76`.
- Do not alter production routing, prompts, caps, models, solvers, provider
  behavior, Docker runtime, release tag, image, or benchmark answers.
- Keep sealed prompts and expected answers out of the paper; use aggregate or
  anonymized evidence only.
- Separate official/public, sealed local, diagnostic local, synthetic stress,
  container smoke, unit-test, estimated, and historically unverified claims.
- Use only verified primary research papers and official documentation in the
  bibliography. Do not submit externally or create a DOI.

### Affected artifacts
- New `paper/` source, data registries, reproducible plot/table scripts,
  generated figures/tables, bibliography, build system, and compiled PDF.
- New `reports/SCIENTIFIC_PAPER_SOURCE_AUDIT.md` and
  `reports/SCIENTIFIC_PAPER_QA.md`.
- Documentation-only links/status in `README.md`, `CHANGELOG.md`, and
  `docs/TASKS.md`.

### Steps
1. Audit the frozen branch, tags, Git history, reports, outputs, test records,
   release evidence, and public-result provenance across relevant worktrees.
2. Build canonical experiment/evidence registries and derived aggregate data;
   classify unresolved or incomplete records explicitly.
3. Implement deterministic figure, table, and claim-validation scripts and
   generate all paper assets from canonical CSV files.
4. Draft the required paper sections, appendix, bibliography, claim map, and
   repository integration without exposing sealed prompts.
5. Compile the PDF, inspect every rendered page, repair layout/references, and
   run tests, claim checks, path/secret scans, and `git diff --check`.
6. Commit the research artifacts after A6.1 and push the current branch without
   moving `post895-a61-3ac4e76`.

### Validation
```bash
PYTHONDONTWRITEBYTECODE=1 /Users/namem/Documents/tokentriage-agent/.venv/bin/python -m pytest -q -p no:cacheprovider
python paper/scripts/validate_claims.py
python paper/scripts/build_figures.py
python paper/scripts/build_tables.py
make -C paper clean
make -C paper all
git diff --check
```

### Risks
- Some historical experiments retain only aggregates, so paired or uncertainty
  analysis may be unavailable and must be labeled `HISTORICAL_UNVERIFIED`.
- Provider nondeterminism and model-version drift limit exact reruns even at
  temperature zero.
- The 89.5% / 6,033-token competition observation has weaker repository
  provenance than the local sealed artifacts and must not be conflated with
  A6.1's 92.97% local sealed result.

### Result

Completed. The repository now contains a 12-page two-column paper, 29-record
experiment registry, 22-record evidence registry, eight reproducible figures,
11 generated tables, exact paired analysis, primary-source bibliography, claim
validator, source audit, and page-level QA report. The final build has no
overfull boxes or broken references; 371 tests and all publication checks pass.
Only research/documentation artifacts changed after the frozen A6.1 release.

## EP-20260712-post-895-pareto-optimization

### Goal
Preserve the hidden-validated `53c4f85` architecture while explaining its
6,033-token hidden cost, measuring prompt-derived completion caps, recovering
logic/math failures with proof-backed or one-call routes, and promoting only a
fresh-seal Pareto improvement. Build and certify locally; never publish or
submit during this task.

### Constraints
- Work only in `/Users/namem/Documents/tokentriage-agent-post-895-lab` on
  `codex/post-895-pareto-optimization`, based at immutable `53c4f85`.
- Never expose credentials, hidden prompts, evaluator keys, or raw secret-bearing
  payloads. Runtime sealed inputs contain only `task_id` and `prompt`.
- Keep Fireworks research below 700 attempts, 1,500,000 provider tokens,
  150,000 long-context tokens, and the $8 hard ceiling.
- Do not rerun exact prior configurations when matching artifacts exist. Do not
  tune after opening the new seal, push Git/Docker, or alter the rollback image.

### Steps
1. Reproduce control behavior and audit provider versus local token accounting.
2. Add prompt-only contract classes and measure compact/standard/expanded caps
   plus P0-P4 on independent development/validation fixtures.
3. Measure independent logic, math, factual, and strong-category candidates;
   promote deterministic paths only at 100% accepted precision.
4. Run multi-seed 19-task mixtures and estimate hidden-scale token ranges.
5. Freeze at most four finalists, generate/audit a fresh 128-task seal, run all
   finalists once, then reveal paired results and choose by strict gates.
6. Implement only the proven winner, update required docs/tests, certify
   linux/amd64 under all required profiles, and build one local immutable image.
7. Complete the append-only ledger and required reports; stop before publication.

### Validation
```bash
python3 -m pytest
python3 -m ruff check <changed Python paths>
git diff --check && git diff --cached --check
docker buildx build --platform linux/amd64 --provenance=false --sbom=false ...
```

### Risks
- A 19-task batch makes one regression worth about 5.3 points; token savings do
  not justify uncertain local answers or under-sized completion caps.
- Historical sealed failures are opened evidence and cannot select the new
  winner. Provider drift and prompt-length mismatch can distort token forecasts.
- A parser may classify format correctly while underestimating semantic content;
  complex/unknown contracts therefore retain conservative caps.

## EP-20260712-ultimate-token-efficiency-lab

### Goal
Find the lowest-Fireworks-token Track 1 architecture with a credible accuracy
margin by combining proof-backed Python, selectively accepted local inference,
and compact MiniMax/Kimi fallback. Reconstruct and classify all prior evidence,
calibrate against retired public rubrics, freeze no more than four finalists,
run one new independent seal, implement only measured winners, and prepare
local release artifacts without pushing or submitting anything.

### Constraints
- Work only in `/Users/namem/Documents/tokentriage-agent-ultimate-token-lab`
  on `codex/ultimate-token-efficiency-lab`, based at immutable control commit
  `b43833c99adb40be0d1ec5067a134d4eda0a8f04`.
- Preserve the official ordered `task_id`/`answer` schema, early atomic output,
  checkpoint durability, linux/amd64, 4 GB, 2 CPU, and ten-minute ceiling.
- Keep evaluator keys and validators out of runtime inputs. Never tune against
  fresh-sealed task failures or encode benchmark-specific answers.
- Use only exact runtime-authorized model values through the centralized
  Fireworks provider. Never print or commit credentials or raw secret-bearing
  payloads.
- Keep research below 800 calls, 2,000,000 provider tokens, 300,000
  long-context tokens, and the $8 emergency ceiling. Record estimates before
  every paid batch and append actual usage afterward.
- Do not modify another worktree, the existing published control image, any
  remote Git/Docker tag, or the competition submission.

### Affected modules and artifacts
- `benchmarks/public_retired_track1/`, independent rubric/dev/validation/OOD,
  code-generation, production-mix, and fresh-seal assets.
- `scripts/ultimate_*`, research-only grading/evaluation helpers, ignored
  `output/ultimate_token/` ledgers, and the required `reports/ULTIMATE_*.md` set.
- Only independently promoted production solvers/verifiers/router policy under
  `tokentriage/`, with focused tests and required README/runbook/architecture/
  decisions/eval/tasks/changelog updates.
- Docker files and clean-archive local image metadata only for candidates that
  pass the frozen promotion gates.

### Steps
1. Audit the immutable control, runtime contract, datasets, prior reports, local
   runtimes/models, credentials presence, and current model callability.
2. Encode and hash retired public calibration fixtures; add dimension-aware
   research validators and measure the unchanged control first.
3. Build independent rubric-derived and difficulty/formulation-stratified
   suites, then run staged compact prompt/model screens and exact Python/local
   component screens with abstention calibration.
4. Compare A0-A9 and CG0-CG9 only where implemented and measurable; probe
   Gemma, bounded long context, and representative 19-task production mixes.
5. Construct the nonsealed accuracy/token Pareto frontier and freeze at most
   four finalists before generating and auditing a new 96-144 task seal.
6. Execute each frozen finalist exactly once, reveal aggregate results first,
   calculate paired changes, and select zero/elite/gate/max-accuracy winners.
7. Implement only candidates that meet their promotion gates, update required
   tests/docs/changelog/eval evidence, and certify clean linux/amd64 images
   under failure, resource, deadline, schema, and forced-kill profiles.
8. Complete the append-only ledger and all required reports, verify Git/image
   state, and hand off without any publication or competition action.

### Validation
```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -m ruff check <changed Python paths>
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks.json
.venv/bin/python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
git diff --check && git diff --cached --check
docker buildx build --platform linux/amd64 --provenance=false --sbom=false ...
```

### Risks
- Prior strong scores are opened evidence and may not generalize to the fresh
  seal; they can eliminate weak candidates but cannot certify a winner alone.
- Local models may be dominated on precision, RSS, or latency even when their
  prose looks plausible; promotion depends on selective precision and severe
  false accepts, not raw helpfulness.
- A nominally lower-token cascade can lose the accuracy gate through one unsafe
  local acceptance; deterministic and local paths therefore fail closed.
- Current proxy access and evaluator runtime authorization are distinct; Gemma
  or other unavailable models are recorded as blocked rather than simulated.

### Result

Completed. After invalidating a defective first generator, the corrected
MiniMax-general/Kimi-code minimal-P0 candidate reached 58/64 independent
validation and 86/96 on a fresh post-freeze seal versus 72/96 for the immutable
control. It scales to about 3,804 tokens/19 overall, with representative mixes
from 1,854 to 4,584. No local model or <=2,500-token candidate passed its gate.
The long-context sub-budget was exceeded because actual accounting reached
418,259 tokens; all further long-context calls stopped. Production implementation,
330 tests, static checks, 18 output-safety cases, 16 Track 1 Docker profiles,
constrained schema smoke, and leakage audit passed. No Git push, Docker push,
or competition submission occurred.

## EP-20260712-track1-actual-models-rebuild

### Goal
Rebuild the Track 1 production candidate around the runtime-supplied current
model set. Treat `ALLOWED_MODELS` as the complete authorization boundary,
measure MiniMax M3, Kimi K2P7 Code, and each callable Gemma 4 variant on
independent controls, freeze finalists before a fresh sealed run, and prepare a
locally committed and certified linux/amd64 release image without publishing or
submitting it.

### Constraints
- Work only in `/Users/namem/Documents/tokentriage-agent-track1-rebuild` on
  `codex/track1-actual-models-rebuild`, based at `49d5e5b`.
- Never print or commit credentials, raw provider payloads, evaluator prompts,
  answer keys in runtime assets, or provider responses.
- Pass exact runtime `ALLOWED_MODELS` strings to Fireworks. Capability
  classification may rank supplied IDs but may not add, rewrite, alias, or
  authorize a model.
- Preserve durable ordered `task_id`/`answer` output, atomic checkpoints,
  task-level isolation, global deadline scheduling, and separate diagnostics.
- Keep research under 2,000 calls and 5,000,000 provider tokens. Do not tune on
  task-level fresh-sealed failures, and do not push Git, Docker, or the website.

### Affected modules and artifacts
- `tokentriage/config.py`, `tokentriage/model_registry.py`,
  `tokentriage/providers/fireworks.py`, `tokentriage/router.py`, and focused
  runtime/model-selection tests.
- `scripts/` research harnesses, independent benchmark manifests, ignored
  `output/track1_rebuild/` ledgers, and the required `reports/TRACK1_*.md` set.
- `README.md`, `docs/RUNBOOK.md`, `docs/ARCHITECTURE.md`,
  `docs/DECISIONS.md`, `docs/EVAL_REPORT.md`, `docs/TASKS.md`, and
  `CHANGELOG.md`.

### Steps
1. Repair dynamic allowlist authorization and exhaustively test supported
   scalar/list encodings, exact-value preservation, soft family roles, and
   clearly non-chat filtering.
2. Probe documented current model IDs through the configured competition
   endpoint, sanitize access evidence, and freeze the callable research roster.
3. Audit development, validation, OOD, contract, long-context, and prior sealed
   assets across isolated worktrees; hash and classify contamination before use.
4. Run staged prompt and direct-model screens, then full nonsealed single-model,
   routed, critic/repair, ensemble, Gemma-substantive, deterministic, contract,
   classifier, and long-context comparisons with append-only accounting.
5. Freeze at most five strongest production finalists plus required reporting
   representatives, create and hash a new independent sealed set if needed, and
   execute each frozen finalist exactly once before aggregate grading.
6. Implement the winner cleanly, update required documentation, and run focused
   tests, full pytest, static checks, IO smoke tests, Docker failure profiles,
   linux/amd64 4 GB/2 CPU runtime checks, and forced-kill durability.
7. Stage only release-safe production/test/report/doc assets, commit the frozen
   candidate, build from a Git archive, record the local immutable image, and
   stop before any external publication or submission.

### Validation
```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -m ruff check <changed Python paths>
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks.json
.venv/bin/python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
git diff --check && git diff --cached --check
docker buildx build --platform linux/amd64 --provenance=false --sbom=false ...
```

### Risks
- The local credentials may still target an older proxy or allowlist; endpoint
  callability and official runtime authorization must be reported separately.
- Existing corrected and sealed suites may already be consumed and can support
  diagnosis but not an unseen promotion claim.
- Extra calls help only when objective adjudication selects among candidates;
  ungrounded voting can regress accuracy and runtime.
- Gemma deployment-only errors may prevent a compliant substantive prize route;
  such a result must be recorded as `GEMMA_RUNTIME_BLOCKED` rather than hidden.

## EP-20260711-m9-zero-score-runtime-audit

### Goal
Reproduce the public 0.0% outcome from the exact M9 submission image and repair
only a confirmed integration/runtime defect. Preserve the frozen M9 routing and
model roles while proving the repaired runtime can make a Kimi call, replace
initialized output rows, preserve IDs/order, and write the public schema.

### Constraints
- Use only `/Users/namem/Documents/tokentriage-agent-m9-zero-audit` on
  `codex/m9-zero-score-audit`, based at `43443be`.
- Do not edit parallel worktrees, `main`, submission settings, prompts, or model
  assignments. Do not expose prompts, answers, provider payloads, or secrets.
- Treat `ALLOWED_MODELS` parsing as a hypothesis until its zero-score effect is
  reproduced or the published image directly demonstrates it.
- Do not publish until the source, clean image, and freshly pulled image all
  pass the canary and output-safety gates.

### Steps
1. Audit the submitted registry image, exact source/runtime contract, prior
   scoring integration path, and all zero-score failure modes.
2. Reproduce every candidate defect with a sanitized fixture and rank causes
   from demonstrated evidence.
3. Implement the smallest repair plus explicit pending-state finalization and
   sanitized aggregate diagnostics when required by the demonstrated path.
4. Add exhaustive unit/integration tests for allowlists, parser/serialization,
   ID/order alignment, checkpoints, stale output, deadline, and provider calls.
5. Build/archive/publish only after source, clean Docker, and registry-copy
   validation pass; create required reports, commit, tag, and hand off exact
   immutable values.

### Validation
```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/ruff check <changed production and test paths>
git diff --check && git diff --cached --check
docker buildx build --platform linux/amd64 --provenance=false --sbom=false ...
```

## EP-20260711-m9-release-preparation

### Goal
Convert the dirty emergency-accuracy M9 candidate into a clean, reproducible,
output-safe release candidate without changing its frozen routing architecture:
proof-backed local tools, GLM 5.1 for logic, Kimi K2.6 for general work, and
DeepSeek V4 Pro only for objective summary-repair failures.

### Constraints
- Work only on `codex/emergency-accuracy-architecture`; do not reset, clean,
  discard, push, publish, or submit.
- Keep benchmark labels, provider responses, credentials, model downloads, and
  research-only artifacts outside the release commit and image.
- Do not tune prompts or broaden the architecture after frozen validation.
- Require runtime registry intersection with `ALLOWED_MODELS`; preserve
  output initialization, atomic checkpoints, task isolation, and typed public
  `task_id`/`answer` rows under every failure mode.

### Steps
1. Classify all dirty paths and reconstruct M9 evidence without changing suites.
2. Audit and complete the production registry, route/repair gates, exact tools,
   tests, documentation, and image-copy boundary.
3. Run endpoint compatibility checks, unit/static checks, matched allowlist
   evaluations, output-safety/failure tests, and constrained Docker validation.
4. Create release reports, stage only required production/test/docs files,
   verify staged source, commit, tag locally, and build a clean-archive image.
5. Produce owner publication commands and a binary release gate; stop before
   any push, image publication, or submission.

### Validation
```bash
PYTHONDONTWRITEBYTECODE=1 /Users/namem/Documents/tokentriage-agent/.venv/bin/python -m pytest -q -p no:cacheprovider
/Users/namem/Documents/tokentriage-agent/.venv/bin/python -m ruff check <changed production/test paths>
git diff --check
docker buildx build --platform linux/amd64 --provenance=false --sbom=false ...
```

## EP-20260711-m9-final-release-recovery

### Goal
Correct only the M9 deadline scheduling defect that starved Kimi-only primary
calls, then complete clean-image certification, publication, and handoff
without changing frozen routing, prompts, model roles, solvers, parsing, repair
eligibility, or public output behavior.

### Steps
1. Trace the global/task/provider deadline gates and document the exact
   Kimi-only starvation condition.
2. Add a bounded adaptive primary-call scheduler that preserves the
   finalization reserve, consumes optional repair capacity first, and lets the
   remaining tasks retain primary-call capacity under measured latency.
3. Add deterministic 19/64/77/100-task scheduler simulations and regression
   coverage for deadline fallback, output safety, and allowlist isolation.
4. Run full tests, clean-image Kimi-only/full/partial gates, the 25-case
   matrix, resource and forced-kill checks, and the clean-image security audit.
5. Commit, tag, build from Git archive, publish only after every gate passes,
   re-pull and smoke the immutable registry image, then write the handoff.

## EP-20260711-local-architecture-lab

### Goal
Determine whether a production-safe local or hybrid architecture can remain
within one strict-correct task of the frozen C0 corrected-77 control while
materially reducing Fireworks calls or tokens under linux/amd64, 4 GB RAM,
2 vCPU, and the ten-minute runtime. Evaluate local models as calibrated typed
components and selective answerers, not only as direct chatbots.

### Constraints
- Work only on `codex/local-architecture-lab` in the isolated lab worktree.
- Preserve C0 output initialization, atomic checkpointing, exception isolation,
  bounded calls, global deadlines, and public `task_id`/`answer` output.
- Keep expected answers and validators evaluator-only; production selection may
  not inspect labels or benchmark IDs.
- Use only allowlisted Fireworks models and centralized provider calls.
- Keep full-process RSS at or below 3.3 GB for preferred candidates; reject any
  experimental run above 3.6 GB.
- Do not push, publish images, submit, expose credentials, or commit weights.

### Implementation map
- `benchmarks/local_lab/`, `scripts/local_lab_*`, and focused tests: verified,
  family-disjoint role datasets, resource preflight, typed-role evaluation,
  abstention/calibration, and architecture accounting.
- `tokentriage/`: only independently promoted deterministic tools, verifiers,
  and router gates; local models remain behind explicit configuration.
- `reports/LOCAL_*`, `docs/*`, `CHANGELOG.md`, and `docs/TASKS.md`: experiment
  provenance, measured before/after evidence, decisions, risks, and handoff.
- `output/local_lab/`: ignored append-only ledger, summaries, model metadata,
  role/domain/architecture results, calibration artifacts, and budget state.

### Steps
1. Reconstruct prior V3/V4/V5/N0/overnight/C0/output-safe evidence and audit
   benchmark/runtime boundaries.
2. Discover official compact models, preflight only credible candidates, and
   reject early on RSS, speed, template, or malformed-output grounds.
3. Build family-disjoint verified role development/validation suites and compare
   free-form, JSON-prompted, and grammar-constrained typed outputs.
4. Run per-domain strategy tournaments and calibrate selective acceptance using
   label-free runtime features.
5. Compare H0-H10 where evidence supports a real implementation; do not report
   unimplemented designs as tested.
6. Assemble only independently promoted components, run corrected-77 paired
   comparisons, full tests, lint/diff checks, and constrained Docker validation.
7. Freeze results, create local-only checkpoint commits/images if justified,
   and prepare exact owner handoff commands.

### Validation
```bash
.venv/bin/python -m pytest
.venv/bin/python -m ruff check .
git diff --check
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks.json
.venv/bin/python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
```

### Risks
- Existing local-role screens show very low exact schema fidelity and may bound
  the achievable local-model gain despite improved compact model releases.
- Corrected-77 is a consumed stress/control suite, not sealed hidden evidence;
  prompt or threshold selection must use separate family-disjoint development.
- macOS RSS/speed is preflight evidence only; final promotion requires
  constrained linux/amd64 validation.
- A local component can save calls on objective fixtures yet regress broad
  stress accuracy through contract or routing interactions.

### Result
Completed. Granite 4.0 1B was the best typed local component, but disjoint role
accuracy and confidence calibration were insufficient for semantic acceptance.
The role harness's whole-file hashing RSS defect was corrected. Only the
proof-backed quantity whitelist was promoted: 4/77 corrected tasks accepted,
4/4 strict, zero false accepts. Integrated H1 reached 69/77 with 73 calls and
7,859 host tokens; the constrained linux/amd64 image reproduced 69/77 with
7,846 tokens. Full pytest passed 208 tests, changed-path Ruff and diff checks
passed, the 18-case output-safe matrix had zero failures, sampled container
memory was 37.89 MiB, and no model was bundled. No push, publication, or
submission occurred. `LOCAL_PARTIAL_IMPROVEMENT`.

## EP-20260711-c0-output-safe

### Goal
Build a separate submission-safe C0 release candidate on the hardened output
runtime: every task receives one generic strict-final, no-reasoning,
contract-native Kimi request at temperature zero, while the durable output
checkpoint and deadline behavior remain unchanged. Reconstruct and reproduce
the frozen corrected-77 evidence without exposing evaluator-only fields to the
runtime, then prepare a local-only commit, tag, image, and owner handoff.

### Constraints
- Work only in the `codex/c0-output-safe` isolated worktree.
- Preserve the output-safe runtime and its 19-case Docker failure matrix.
- Use one allowlisted Fireworks request per task; no deterministic bypass,
  semantic NER, category prompts, local model, committee, adjudication, retry,
  repair, or adaptive resampling.
- Keep public output exactly `task_id` and `answer`; grade externally.
- Do not tune after observing corrected-77 answers.
- Do not push, publish, or submit.

### Implementation map
- `Dockerfile`, `tokentriage/config.py`, `tokentriage/router.py`, and provider
  tests: bake and prove the C0 profile, preserve the sole parsed remote candidate
  after contract validation, and version every behavior-affecting cache field.
- `tests/`: prove minimal-official-environment activation, one-call behavior,
  disabled alternate paths, provider temperature zero, and unchanged output
  failure handling.
- `reports/C0_*`, `README.md`, `docs/*`, and `CHANGELOG.md`: provenance,
  configuration, reproduction, failure matrix, decision, and release handoff.

### Validation
1. Run targeted tests, full pytest, changed-path Ruff, and `git diff --check`.
2. Materialize only `task_id`, `prompt`, and public `category` for runtime;
   execute corrected-77 through `tokentriage.runtime` and grade out of process.
3. Compare with the same-suite V6 evidence using the same external grader.
4. Commit and tag locally only if the gate passes; build a clean-archive
   `linux/amd64` image and rerun the output-safe Docker matrix plus leakage audit.

### Risks
- The direct control retained parsed answers even when a coarse internal
  contract validator rejected them; C0 must record validation without erasing a
  nonempty one-shot candidate, or it cannot reproduce the measured baseline.
- Seventy-seven sequential remote calls may approach the evaluator deadline;
  the runtime must stop safely at its existing finalization reserve.
- Credential or network availability can block fresh reproduction even when
  offline tests pass; that is a release-gate failure, not evidence to impute.

### Result
Completed on runtime commit `d2fa608`. The frozen production-path reproduction
scored 68/77 with 77 calls, 8,245 provider tokens, and 82.99 seconds wall time;
the same-suite historical direct artifact was 70/77 and V6 was 50/77. Full
pytest passed 195 tests, changed-path Ruff and diff checks passed, and the clean
Git-archive `linux/amd64` image passed all 19 inherited output-safe cases with
zero expectation failures. The annotated tag and immutable local image were
created; no push, publish, or submission occurred. `C0_OUTPUT_SAFE_PASSED`.

## EP-20260711-output-missing-runtime-repair

### Goal
Repair the failed `OUTPUT_MISSING` submission from exact source commit
`67cf3ab9d1cd` by making `/output/results.json` valid before any model or network
work, atomically checkpointing after every task, isolating task failures, and
enforcing a global deadline with finalization reserve. Produce a minimal
single-platform `linux/amd64` image and local-only release handoff; do not push
or submit.

### Confirmed baseline failures
- The submitted runner writes results only after the full task list completes.
- A controlled slow-provider container stopped during task two exited `137` and
  left diagnostics but no `results.json`.
- Malformed JSON escapes as an uncaught `JSONDecodeError` and writes no result.
- A diagnostics/output permission error occurs before the final write and leaves
  no result.

### Implementation map
- `tokentriage/io_contract.py`: strict input validation, centralized placeholder
  initialization, public-schema validation, and durable atomic replacement.
- `tokentriage/runtime.py`, `tokentriage/main.py`: early initialization,
  per-task exception isolation, checkpoints, top-level preservation, monotonic
  global deadline, and finalization reserve.
- `tokentriage/config.py`, `tokentriage/router.py`,
  `tokentriage/providers/fireworks.py`: bounded call budgets and deadline-aware
  attempts without moving provider ownership out of the router.
- `Dockerfile`, `.dockerignore`: explicit production entrypoint, safe defaults,
  minimal runtime-only image, and leakage checks.
- `tests/`: output lifecycle, malformed input, failure isolation, deadlines,
  typed answers, exact public schema, and release-content regressions.
- `README.md`, `docs/*`, `CHANGELOG.md`, `reports/*`: runtime contract,
  task/decision/eval evidence, root cause, design, failure matrix, and owner
  handoff.

### Validation
1. Run focused runtime/IO/provider tests, then the full pytest suite and
   changed-path Ruff.
2. Run local CLI cases for empty/malformed/duplicate/missing-ID input, missing
   output parent, read-only output, forced task/parser/provider failures, and
   deadline behavior.
3. Build from a clean Git archive for `linux/amd64` with provenance and SBOM
   disabled; run normal, no-network, missing/invalid credentials, unreachable
   endpoint, forced exception, parser failure, empty, kill, and reduced-memory
   cases under the requested resource bounds.
4. Inspect image config/history/filesystem for entrypoint, architecture, public
   schema, secrets, benchmark labels, research files, caches, and Git metadata.
5. Only after every gate passes, create a local commit, annotated local tag, and
   final clean-archive image. Never push or submit.

### Risks
- The platform did not expose container logs, so the precise external kill or
  exception behind submission 333 may remain unobservable. Reports must call
  only reproduced code paths confirmed and label the platform trigger unresolved.
- No placeholder can guarantee benchmark accuracy; it is a contract-resilience
  fallback and must preserve typed answers and task order without hidden answers.
- `SIGKILL` and kernel OOM cannot run cleanup code, so durability depends on the
  initial write and last completed checkpoint.

### Result
Confirmed the old end-only write failure with an exact-image slow-provider stop:
exit 137, diagnostics present, `results.json` absent. Implemented strict official
input validation, ordered contract-shaped initialization, durable atomic writes,
per-task isolation, non-fatal diagnostics, deadline-aware provider attempts, and
an explicit runtime-only entrypoint/image. Full regression passed 189 tests,
changed-path Ruff and diff checks passed, and the clean-archive `linux/amd64`
candidate passed all 19 evaluator-like cases. The repaired forced-termination
case also exited 137 but retained a valid two-row exact-schema checkpoint.
Security inspection found no secrets, expected answers, research artifacts,
caches, model files, or Git metadata in the image.

## EP-20260711-semantic-ner-source-spans

### Goal
Implement one opt-in, source-grounded semantic NER component that can accept a
local answer only when every requested entity is exactly extracted from the
source and independently verified. Keep `ENABLE_CATEGORY_PROMPTS=false`; do
not tune N0 or use the frozen N0 answers.

### Selection
`SELECTED_COMPONENT=semantic_ner_source_spans`
`SELECTION_CONFIDENCE=high`
`WHY_THIS_COMPONENT=NER is the largest objectively checkable measured gap: 0/10
on hard-80 and 0/2 on the credentialed hard-16 control, while source text,
offsets, ordering, and high-precision entity families can be verified without a
hosted model.`

### Constraints
- One semantic component only; standard library only; disable it by default.
- Never make a provider call from the component and never import benchmark
  validators or expected answers into production code.
- Accept a local bypass only for a high-precision, complete, source-grounded
  family; unsupported or ambiguous tasks fall through to generic Kimi.
- Cache identity and diagnostics must carry component/verifier provenance.
- Build development and validation fixtures with disjoint source/entity and
  template families; do not inspect or claim a sealed final result.
- No real Fireworks evaluation, commit, push, Docker build, or submission in
  this task without a fresh explicit authorization.

### Implementation map
- `tokentriage/semantic.py`: typed no-side-effect semantic-tool result.
- `tokentriage/semantic_ner.py`: prompt recognizer, source spans, exact local
  candidates, candidate verification, and targeted failure evidence.
- `tokentriage/config.py`, `tokentriage/router.py`, `tokentriage/diagnostics.py`:
  disabled-by-default gate, route integration, cache identity, and diagnostics.
- `benchmarks/semantic_ner/`: manually reviewed development/validation manifests
  and an owner-only sealed-final specification.
- `scripts/evaluate_semantic_ner.py`, `tests/test_semantic_ner.py`: evaluator-only
  coverage and regression tests.

### Validation
1. Unit-test recognition, exact spans, source order, offsets, completeness,
   ambiguity/unsupported fallthrough, disabled state, cache identity, and no
   provider access.
2. Run the development and validation evaluator; require zero observed semantic
   false accepts for a local bypass.
3. Run full pytest, changed-path Ruff, diff checks, no-network eval, public
   output smoke, and RSS/runtime measurement.
4. Document an owner-run sealed procedure only; do not claim paired or sealed
   performance from this pass.

### Risks
- Regex/source evidence can prove selected entity families, not complete general
  NER semantics. Conservative unsupported outcomes are expected and preferred.
- Existing hard fixtures are stress evidence, not a valid sealed evaluation.
- No fresh authorization covers a new credentialed paired Fireworks A/B.

### Result
Implemented `semantic_ner_source_spans` behind `ENABLE_SEMANTIC_NER=false`.
The manual 24-task development manifest
(`1a2dfe5901a13ef95e27461c86f7a0c0f768ad1de2a56ca2a055e6a85472bae0`) passed
17/17 supported strict cases; the disjoint 16-task validation manifest
(`fd61d0d6de5e1e17da7aec3bcb64f5e956b54e678dfdecfd5c08d44cb7b12490`) passed
11/11. Both had recognition precision/recall 1.00 and zero observed semantic
false accepts. Full regression passed 173 tests, changed-path Ruff, diff checks,
offline evaluator runs, and a no-network public-schema smoke at 36.6 MB maximum
RSS. No sealed final or new authorized provider A/B exists, so the component
remains opt-in and `SEMANTIC_COMPONENT_GATE_FAILED`.

## EP-20260711-n8-n0-specialist-prompts

### Goal
Implement and validate only the first staged N8 component: an opt-in,
prompt-only classifier for the eight public semantic categories and short,
category-native Kimi instructions. Preserve generic Kimi as the default until
an authorized paired validation shows at least two net additional correct tasks
without a category regression.

### Constraints
- Work from clean `0347adb` in the isolated `codex/n8-specialist-tools` worktree;
  do not touch or import the original dirty V5 worktree.
- Make no live Fireworks call, Docker build/submission, commit, push, or PR.
- Keep public output exactly `task_id` and `answer`.
- Treat formatting/JSON as an answer contract, not a semantic specialist.
- Ambiguous prompt-only classification must use the generic Kimi prompt.
- Keep specialist prompts disabled by default until the N0 gate passes.
- Stop after Phase 1 because live provider evaluation is not authorized.

### Implementation map
- `tokentriage/prompts/specialists.py`: prompt-only specialist selection,
  prompt version, and category-native instructions.
- `tokentriage/features.py`: eliminate `return`/`runner` substring classifier bugs.
- `tokentriage/answer_contract.py`: explicit scalar contract for factual QA.
- `tokentriage/providers/fireworks.py`: opt-in specialist prompt construction and
  sanitized provenance.
- `tokentriage/router.py`, `tokentriage/diagnostics.py`: prompt-version-aware
  cache identity and separate diagnostics.
- `tests/test_specialist_prompts.py`: eight-category, ambiguity, prompt,
  provider-provenance, and cache-identity regressions.

### Steps
1. Record the clean baseline tests, no-network eval, CLI IO smoke, and RSS.
2. Add prompt-only classification and centralized versioned specialist prompts.
3. Keep ambiguous prompts generic and keep the feature disabled by default.
4. Add provider/cache/diagnostic provenance without changing public output.
5. Run targeted and full tests, Ruff, offline evals, IO smoke, RSS, and diff checks.
6. Document the exact credentialed owner-run A/B command and stop at the N0 gate.

### Validation commands
```bash
.venv/bin/python -m pytest
.venv/bin/python -m ruff check .
git diff --check
FIREWORKS_API_KEY= FIREWORKS_BASE_URL= ALLOWED_MODELS= FIREWORKS_MODEL= \
  ACCURACY_MODE=true ALLOW_REMOTE=false \
  .venv/bin/python -m tokentriage.eval.run_eval \
  --input examples/tasks.json --mode local_only
FIREWORKS_API_KEY= FIREWORKS_BASE_URL= ALLOWED_MODELS= FIREWORKS_MODEL= \
  ACCURACY_MODE=true ALLOW_REMOTE=false \
  .venv/bin/python -m tokentriage.main \
  --input examples/tasks.json --output /tmp/n8-n0-results.json --mode local_only --debug
```

### Baseline
- Python 3.13.5 satisfies the Python 3.11+ project requirement.
- Clean `0347adb`: 138/138 tests passed.
- Accuracy-mode local-only `examples/tasks.json`: 1/6, zero remote calls; only
  formal safe arithmetic is accepted, as designed.
- CLI smoke: six ordered rows; peak RSS 36,634,624 bytes.

### Result
Phase 0 and the offline N0 implementation are complete. The authorized frozen
44-task Kimi paired A/B then recorded 36/44 strict-correct for generic and N0,
with one wrong-to-correct and one correct-to-wrong flip (net zero). Although N0
used 1,422 fewer provider tokens, it did not meet the required `+2` strict-task
gain; `N0_GATE_FAILED`. The feature remains opt-in and Phase 2 must not start.
Final offline verification passed 158 tests, changed-path Ruff, diff checks,
and a six-row public-schema smoke; peak RSS was 36,421,632 bytes and no remote
call occurred. Repository-wide Ruff still reports 23 pre-existing findings
outside this change. See `reports/N0_SPECIALIST_AB_EVALUATION.md`.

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
## EP-20260711-emergency-accuracy-architecture

### Goal
Recover hidden-evaluation accuracy after the 63.2% C0 public result by auditing
benchmark and grader assumptions, testing bounded domain-native verifier and
Fireworks-agent assemblies, and preparing the strongest independently supported
output-safe candidate without pushing or submitting it.

### Constraints
- Work only in `/Users/namem/Documents/tokentriage-agent-emergency-accuracy` on
  `codex/emergency-accuracy-architecture`; preserve all other worktrees.
- Preserve early initialization, atomic replacement, per-task checkpoints,
  task/top-level isolation, typed answers, and deadline reserve.
- Use only remote model IDs present in `ALLOWED_MODELS`; never print secrets.
- Keep public output strictly `task_id` plus typed `answer`; keep graders and
  expected answers outside runtime inputs.
- Treat the corrected-77 and generated suites as diagnostics, not hidden-score
  predictors; do not infer or hardcode hidden answers from the 63.2% score.
- Cap research at 1,000 calls and 1,500,000 provider tokens and stop at 90%.
- Do not push, publish, edit the competition website, or submit.

### Affected modules and docs
- `tokentriage/providers/fireworks.py`, `tokentriage/router.py`, prompt/contract
  and verifier modules, and any new sandboxed/domain-native tools.
- benchmark materialization, grading, experiment-ledger, and architecture
  comparison scripts under `scripts/` and `benchmarks/`.
- `README.md`, `CHANGELOG.md`, `docs/ARCHITECTURE.md`, `docs/DECISIONS.md`,
  `docs/EVAL_REPORT.md`, `docs/RUNBOOK.md`, `docs/TASKS.md`, and the required
  `reports/EMERGENCY_*.md` handoff set.

### Steps
1. Verify repository/worktree state, runtime guarantees, safe environment
   presence, allowlisted model IDs, preserved organizer evidence, and official
   public sources.
2. Audit all benchmark families, validators, oracle boundaries, template
   overlap, ambiguity, and hidden-distribution assumptions; freeze corrected
   runtime-only controls and family-disjoint validation.
3. Reproduce available C0, adaptive-reasoning, local-safe-token, V6, and
   deterministic baselines using a common external grader.
4. Test local models only in typed, verifier-bounded roles; do not promote a
   generative local answer without near-zero false accepts.
5. Implement and compare domain-specific Fireworks roles, adaptive test-time
   compute, objective verification, and targeted repair through the centralized
   provider and router.
6. Promote only components meeting the stated net-gain and regression gates;
   compare integrated candidates across corrected, family-disjoint, public,
   and domain-balanced stress sets.
7. Run focused/full tests, Ruff, IO and failure smokes, diff/leakage checks, and
   linux/amd64 constrained Docker checks where the local runtime permits.
8. Freeze the best conservative, max-accuracy, local-assisted, emergency, and
   safe-token candidates; create reports, local commits/tags/images only when
   evidence supports them, and write exact owner commands without publishing.

### Validation commands
```bash
.venv/bin/python -m pytest
.venv/bin/ruff check <changed Python paths>
.venv/bin/python -m tokentriage.eval.run_eval --input examples/tasks.json
.venv/bin/python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
git diff --check
```

### Risks
- Public score granularity supports but does not prove a 19-task hidden set;
  category composition and grading semantics remain unknown.
- Reusing one allowlisted Kimi model for multiple roles creates correlated
  errors; selectors must beat the strongest constituent before promotion.
- Benchmarks can reward template recognition or flawed validators; expected
  answers remain evaluator-only and family-disjoint validation is mandatory.
- Extra remote calls can exhaust the 10-minute budget even when token cost is
  acceptable; adaptive calls require measurable triggers and timeout reserve.
- A local model may fit macOS memory yet fail the linux/amd64 4 GB/2 CPU limit.

### Result
Complete locally. Authenticated discovery replaced the one-model assumption with
an allowlist-intersected registry; direct and reasoning tournaments selected
Kimi default, GLM 5.1 logic, and DeepSeek summary repair. The final linux/amd64
container scored 77/77 on the consumed corrected diagnostic with 53 calls and
6,143 provider tokens, while the transparent fresh-64 stress pass/regression
were 55/64 and 61/64. Host tests, changed-path Ruff, docs sync, diff check,
4 GB/2 CPU no-network smoke, and the 19-case output-safe matrix passed. No push,
publication, or submission occurred; actual evaluator model authorization and
Gemma endpoint availability remain external blockers.
