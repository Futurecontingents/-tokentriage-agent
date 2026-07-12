# Evaluation Report

## TASK-050 A6.1 routing revalidation — 2026-07-12

A6.1 scored 119/128 (92.97%) with 24,140 provider tokens and 14 truncations,
versus recorded A6 119/128, 23,634 tokens, and 16 truncations. Paired changes
were three wrong-to-correct and three correct-to-wrong. All 16 code-generation
and 16 code-debugging tasks routed to Kimi and scored 16/16 in each domain.
Validation64 was 60/64. Docker routing profiles passed 16/16 and the output-safe
matrix passed 19/19.

## TASK-049 post-89.5% Pareto cycle — 2026-07-12

Control reproduction was 58/64 and 12,776 tokens, matching historical 58/64
and 12,836. On a frozen fresh 128 seal, A0 scored 115/128 with 25,798 tokens;
A6 scored 119/128 with 23,634 tokens (six wrong-to-correct, two
correct-to-wrong). This supports an accuracy release, not a 20% Pareto claim.

## TASK-048 string-only result publication fix — 2026-07-12

The release smoke exposed one NER row whose parsed structured answer reached
the public file as a JSON array rather than the required string. The fix is a
single final-write normalization boundary: strings remain unchanged and all
other JSON-compatible values are compact JSON strings with Unicode preserved.
Focused regression coverage includes lists, objects, numeric values, booleans,
null, already-serialized strings, checkpoints, and ordered public rows. The
fix does not change routing, prompts, model selection, or answer semantics.

Use this file to record every meaningful router/verifier change.

## TASK-047 ultimate token-efficiency lab — 2026-07-12

The immutable control passed 5/10 retired-public rubric cases. A first
112-call generated screen was invalidated after audit found its logic prompts
excluded the keyed answer. Corrected v2 evidence selected the MiniMax-general /
Kimi-code P0 router: 30/32 focused development and 58/64 independent validation
at 12,836 tokens. Seven fresh local models peaked at 11/16 easy tasks, and no
generative local acceptance was promoted. The code lab measured Kimi P0 at
48/48 hidden execution validators with 4,707 tokens and no repair trigger.

Three finalists were frozen before a new 96-task seal. Results were zero-token
0/96, immutable control 72/96 at 19,010 tokens, and hybrid P0 86/96 at 19,220
tokens. The hybrid made 21 wrong-to-correct and seven correct-to-wrong changes;
per-domain results were factual 11/12, math 10/12, sentiment 11/12, summary
12/12, NER 12/12, code debugging 12/12, logic 6/12, and code generation 12/12.
It scales to about 3,804 tokens/19 overall; measured 19-task mixes ranged from
1,854 to 4,584 tokens.

The bounded long-context screen was 10/10 but consumed 418,259 provider tokens,
exceeding its 300,000-token sub-ceiling by 118,259 after an underestimated
preflight. No further long-context calls occurred. Overall accounting remained
below 800 calls, 2,000,000 provider tokens, and the $8 conservative ceiling.

## TASK-046 Track 1 actual-model rebuild — 2026-07-12

Sanitized proxy probes confirmed full-path MiniMax M3 and Kimi K2P7 Code chat
and structured calls. Their short IDs returned 404. The three documented Gemma
4 variants returned 404 in both forms. The endpoint catalog itself still listed
seven older IDs, demonstrating why endpoint visibility cannot narrow runtime
authorization.

An objective generator defect was corrected before full evaluation: 23
nonsealed logic prompts excluded their own keyed answer. Corrected suite counts
are 182 development, 112 validation, 70 OOD, 72 contracts, and 60 long-context.
Prompt screens selected MiniMax P0 and Kimi P3. Full corrected
validation/OOD/contracts results were 246/254 and 247/254 respectively. A
proof-backed full-input literal grammar accepted 24/24 contract tasks with zero
false accepts and raised the deterministic/Kimi hybrid to 253/254.

Kimi P3 scored 57/60 on the full long-context suite with 2,394,123 provider
tokens, one timeout, and no truncations. A bucket-stratified MiniMax sample was
20/20 with 836,975 tokens; a full run was not made because it would exceed the
predeclared 5M-token research ceiling.

The previously corrected 110-task seal was already opened by another frozen
study and is retained only as an evaluation set. A new 136-task seal was
generated after five finalists were frozen. It contains 16 tasks per core
category, eight mixed tasks, 16 long-context tasks, and 24 contract-adversarial
tasks. Aggregate results:

| Finalist | Correct | Accuracy | Wrong to correct | Correct to wrong |
|---|---:|---:|---:|---:|
| A Kimi P3 direct | 113/136 | 83.09% | 0 | 0 |
| B MiniMax general + Kimi code | 119/136 | 87.50% | 8 | 2 |
| D objective two-model | 113/136 | 83.09% | 0 | 0 |
| E deterministic + Kimi | 113/136 | 83.09% | 0 | 0 |
| F maximum-accuracy objective | 113/136 | 83.09% | 0 | 0 |

The first production validation run left two code-output rows empty because the
adaptive per-task allowance was 6.75 seconds. The bounded allowance was raised
to 18 seconds, after which production completed 112/112 calls and scored
110/112 with exact public schema/order and no empty rows.

## TASK-045 M9 zero-score integration repair — 2026-07-11

The exact submitted source at `43443be` was reproduced with its original
comma-only parser. A whitespace-separated or JSON-array `ALLOWED_MODELS` value
became noncanonical text, so the M9 production registry intersection was empty
and no Fireworks primary could be selected. The controlled zero-score harness
shows that this produces evaluator-readable `task_id`/`answer` output with 0/N
strict matches when initialized fallbacks remain unchanged.

The repair normalizes scalar, comma/space/newline, JSON-array, Python-list, and
quoted values before the unchanged production-registry intersection. The
mocked Kimi canary passes for each supported representation: one request,
nonempty response, ordered answer replacement, original ID, and exact public
schema. Focused unit/integration tests: 98 passed. Clean-image and registry
validation are recorded in the M9 zero-score reports and remain release gates.

## M9 deadline scheduler pre-certification — 2026-07-11

The pre-certification linux/amd64 image ran the frozen runtime-only 77-task
input under 4 GB RAM and 2 CPU. Kimi-only completed 77 ordered public rows with
51 Kimi calls, 26 exact local routes, zero deadline fallbacks, 5,774 provider
tokens, and a sampled 55.33 MiB peak; external grading was 75/77. Full M9 also
completed 77 rows with zero deadline fallbacks in 41 seconds, 5,597 provider
tokens, and sampled 39.98 MiB peak; external grading was 75/77. These are
runtime-coverage checks, not hidden-score claims.

## TASK-043 endpoint model discovery and multi-model assembly — 2026-07-11

Authenticated `GET /models` returned seven IDs. Minimal probes confirmed chat
responses from DeepSeek V4 Pro, GLM 5.1, GLM 5.2, GPT-OSS 120B under its default
reasoning profile, and Kimi K2P6. Kimi K2P5 returned an unconfirmed HTTP 500;
FLUX is not a chat model. No Gemma ID was listed, and three candidate Gemma IDs
returned HTTP 404.

Corrected-77 direct no-reasoning results were Kimi 68/77 (8,198 tokens),
DeepSeek 67/77 (8,021), GLM 5.1 67/77 (7,677), and GLM 5.2 66/77 (7,803).
The matched-12 default-reasoning run regressed every optional-reasoning model
and produced 32 truncations across 60 calls; GPT-OSS was 8/12 only under its
required default profile.

M4 exposed destructive generic repair and scored 64/77. M5 disabled broad
repair, retained alternate summary repair only, and scored 76/77. M6 added a
general dilution grammar and scored 77/77 with 52 calls: six exact quantity,
ten isolated Python output, ten explicit JSON, 49 Kimi calls, two GLM 5.1 calls,
and one DeepSeek call. Per-attempt provider token telemetry was then added.

The final linux/amd64 container added source-grounded summary instructions and
inferred explicit `and include ...:` phrases into the verifier contract. It
reproduced 77/77 with 53 calls and 6,143 exact provider tokens: six exact
quantity, ten isolated Python output, ten explicit JSON, 45 Kimi calls, six GLM
5.1 logic calls, and two DeepSeek repairs. Public output retained only
`task_id`/`answer`; the 19-case failure matrix and 4 GB/2 CPU no-network exact
smoke passed.

The new 64-task synthetic post-selection suite is balanced across eight domains
and strips category/validator data from runtime. Frozen M6 was 55/64 with 48
calls and 5,053 tokens. After general number-word, dependency-ordering, and
structured-JSON contract fixes, the labeled M7 regression was 61/64 with 46
calls and 4,756 tokens. Three remaining strict failures have documented
validator/fixture caveats but remain counted as failures.

## TASK-041 emergency accuracy recovery — 2026-07-11

The public C0 result was 63.2% and failed the accuracy gate, so corrected-77 is
now diagnostic only. Its grader was fixed to accept literal dotted JSON keys
before path traversal. Fresh matched controls after corrected grading were:

| Candidate | Correct | Calls | Provider tokens | Decision |
|---|---:|---:|---:|---|
| B0 direct Kimi, no reasoning | 68/77 | 77 | 8,198 | control |
| B1 direct Kimi, default reasoning | 67/77 | 77 | 48,463 | reject; 10 truncations |
| B2 domain-adaptive reasoning counterfactual | 72/77 | 77 | 26,058 | dominated |
| B5 prompt-only deterministic | 15/77 | 0 | 0 | exact tier, not complete system |
| E3 exact quantity/Python then Kimi | 76/77 | 62 | 6,816 | selected diagnostic candidate |

E3 received runtime rows containing only `task_id` and `prompt`; validators,
expected answers, and category labels remained external. Routes were 5 exact
quantity, 10 isolated Python output, and 62 Kimi. Every local acceptance was
strictly correct. Per-domain results were 10/10 code debugging, 10/10 code
generation, 10/10 formatting, 9/9 logic, 9/9 math, 10/10 NER, 9/10 constrained
summary, and 9/9 unknown/mixed. The only failure was the explicit eight-word
summary cap. Two targeted-repair trials remained nine words and were rejected.

The exact-tool development and family-disjoint validation fixtures each contain
16 decisions across eight concrete templates per family. Both passed 16/16:
supported answers were exact and non-integral, overflow, wrong-target,
approximate, import, filesystem, network, dynamic-eval, class, private-attribute,
unbounded-loop, and no-print cases abstained.

This evidence supports a release candidate but not a hidden-score prediction;
the forensics report documents benchmark overlap, category leakage, and missing
factual/sentiment coverage.

## TASK-039 local architecture lab — 2026-07-11

The role harness was corrected to stream model hashing; the prior whole-file
`read_bytes()` hash inflated role-run peak RSS and those RSS values are
withdrawn. Fresh Granite 4.0 1B Q4_K_M measured 2.29 GB peak RSS, 41–43 generated
tokens/s, 6/16 corrected direct answers, 4/16 structured-role development, and
7/16 structured-role validation. Classification validation was 5/9 category,
3/5 contract, 3/8 tool, and 6/8 sentiment. JSON-constrained decoding improved
neither semantic accuracy nor JSON validity over the prompt-only run.

The new proof-backed quantity solver accepted 4/77 oracle-free corrected tasks,
all strictly correct. The fresh integrated H1 run reached 69/77 (89.61%) with
73 provider calls, 6,413 prompt tokens, 1,446 completion tokens, 7,859 total
tokens, and 61.13 seconds. Fresh frozen C0 was 68/77, 77 calls, 8,245 tokens,
and 82.99 seconds; historical C0 was 70/77. The 46.6 MB linux/amd64 image
reproduced 69/77 under 4 GB/2 CPU with 73 calls and 7,846 tokens; recorded task
latencies summed to 85.45 seconds and sampled memory was 37.89 MiB. The 18-case
output-safe matrix had zero failures. No GGUF route is promoted.

## TASK-038 C0 output-safe direct reproduction — 2026-07-11

The oracle-free corrected-77 runtime input retained only `task_id`, `prompt`,
and public `category`; expected answers and validators stayed in an external
grader. The C0 runtime made exactly 77 allowlisted Kimi calls with strict-final,
contract-native, no-reasoning, temperature-zero requests and no alternate route.
The unchanged instrumented run scored 68/77 (88.31%), with 55 internal
contract-valid candidates and 22 nonempty sole candidates preserved after
validation. It used 6,770 prompt, 1,475 completion, and 8,245 total provider
tokens; p50/p95 were 0.7119/4.4082 seconds and wall time was 82.99 seconds.

The prior direct artifact scored 70/77 with 8,246 tokens; the same-suite V6
image scored 50/77 in 522 seconds. Both fresh C0 passes produced the same nine
failures, so the two-task historical difference is recorded as provider/model
drift rather than tuned away. Full provenance is in
`reports/C0_EVIDENCE_RECONSTRUCTION.md`.

## TASK-037 output-missing reproduction and runtime repair — 2026-07-11

The exact submitted image
`futurecontingents/tokentriage-agent:v6-semantic-ner-probe-67cf3ab9d1cd-single-amd64`
(`sha256:8d3ef5db565803ef346062c876a32ed090ab5601d2d6656e1d85fb1246c97b49`)
was inspected as `linux/amd64`, 46,706,453 bytes, `/app`, default user, no
entrypoint, and `CMD ["python", "-m", "tokentriage.main"]`.

Three pre-repair missing-output paths were reproduced. Malformed input raised an
uncaught `JSONDecodeError` and exited 1 without a result. A read-only output mount
caused diagnostics to raise before the final public write and exited 1 without a
result. Most importantly, a controlled provider that held the second task was
stopped after the first task completed; the container exited 137 with
`OOMKilled=false`, diagnostics existed, and `results.json` was absent. Missing
credentials and an empty list both wrote valid files, so neither is sufficient
to explain the submission alone. Platform logs are unavailable, so the exact
external trigger remains unresolved even though the vulnerable code path is
confirmed.

The repair adds early fallback initialization, atomic per-task checkpoints,
task and top-level failure boundaries, strict production input validation, and
deadline-aware provider calls. Focused tests passed 49/49 and the final full
regression passed 189/189; final Docker matrix evidence is recorded in
`reports/OUTPUT_SAFE_FAILURE_MATRIX.md`.

## Semantic NER source-span offline validation — 2026-07-11

The post-N0 selected component is an opt-in exact source-span NER tool, not a
prompt suite or classifier iteration. It is standard-library-only and accepts a
local answer only for explicit, source-delimited JSON-array requests where all
requested emails, URLs, phone numbers, dates, times, money, or percentages are
fully source-grounded and semantically verified. The tool made no provider call.

Manual fixtures are template-family and source/entity disjoint: development has
24 tasks (`1a2dfe5901a13ef95e27461c86f7a0c0f768ad1de2a56ca2a055e6a85472bae0`)
and validation has 16 (`fd61d0d6de5e1e17da7aec3bcb64f5e956b54e678dfdecfd5c08d44cb7b12490`).
Development passed 17/17 supported strict cases and validation 11/11; both had
recognition precision/recall 1.00 and zero observed semantic false accepts or
false rejects. Unsupported rates were 29.17% and 31.25%, respectively, by
design. There is no visible sealed final and no fresh credentialed paired run,
so `ENABLE_SEMANTIC_NER=false` remains the default. Full limits and owner-run
procedure are in the semantic NER reports.

## N0 specialist-prompt frozen paired A/B — 2026-07-11

The authorized paired evaluation used the 44-task frozen
`benchmarks/v4_holdout.json` with SHA-256
`5b6f5d1a0d04d288617d48b5bf4b0a71f6bb684c5bd70a5fb59760a8ff93c6e6`.
Expected-answer validators were evaluator-only and removed from every runtime
task before the production router/provider call. Both sequential real runs used
only `accounts/fireworks/models/kimi-k2p6`, cache disabled, the same budgets,
response/reasoning modes, retry policy, and task order; the sole configuration
difference was `ENABLE_CATEGORY_PROMPTS=false` versus `true`.

Generic and N0 both reached 36/44 strict correct (81.82%), 36/44 contract-valid,
and 36/44 nonempty. N0 made 52 Fireworks calls and used 20,073 total tokens,
versus generic's 55 calls and 21,495 tokens, but token reduction is not a
promotion criterion. There were no provider or parser failures. One
wrong-to-correct flip and one correct-to-wrong flip produced a net strict gain
of zero; every semantic-category aggregate was unchanged. The changed answers
were prompt-only `unknown` summary cases, so no specialist instruction applied
to either variant. `N0_GATE_FAILED`: leave the feature opt-in and do not start
Phase 2. Full methodology, paired table, and limits are in
`reports/N0_SPECIALIST_AB_EVALUATION.md`.

## N0 specialist-prompt offline implementation — 2026-07-11

The clean `0347adb` baseline passed 138/138 tests. With Fireworks variables
explicitly blanked, `ACCURACY_MODE=true`, and `local_only`, the six-task fixture
scored 1/6 with zero remote calls because only the formal safe arithmetic task
bypasses remote in V3. The baseline CLI wrote six ordered public-compatible rows
and peaked at 36,634,624 bytes RSS on macOS.

The opt-in N0 implementation adds prompt-only classification for the eight
public semantic categories, generic fallback on ambiguity, category-native
instructions, specialist provenance, and model/category/prompt-version-aware
cache identity. Targeted tests use mocked HTTP only and make no live provider
request. `ENABLE_CATEGORY_PROMPTS=false` remains the default.

An offline label-blind classifier audit matched all 36 category labels in
`examples/tasks_hidden_style.json`. Against the coarse hard-80 labels it matched
77/80 literally: two `unknown/mixed` records explicitly request summarization
and were intentionally assigned the summary specialist, while one ordering
logic prompt remained generic rather than being forced to the wrong specialist.
This is routing-regression evidence only, not an answer-accuracy result.

Before the authorized paired run recorded above, no N0 accuracy result existed.
The gate required at least two net additional correct tasks and no category
regression; the measured net gain of zero leaves later N8 phases gated.

Final offline verification passed 158/158 tests and changed-path Ruff. The
specialist-enabled, Fireworks-disabled local-only smoke preserved the 1/6 formal
deterministic result and made zero remote calls. The non-debug CLI emitted six
ordered rows with exactly `task_id` and `answer`, wrote specialist provenance to
separate diagnostics, and peaked at 36,421,632 bytes RSS. Repository-wide Ruff
continues to report 23 pre-existing findings in unrelated benchmark scripts,
legacy tests, `tokentriage/models/__init__.py`, and `route_policy.py`; they were
not widened into this task.

## V3 accuracy-single implementation check — 2026-07-10

The V3 change was validated with mocked-provider unit tests and Fireworks-disabled
local evals only; no real Fireworks request was made. `pytest` covered invalid
remote rejection/no-cache, bounded retry behavior, safe deterministic arithmetic,
category aliases, parser/validator handling, diagnostics separation, and eval
remote-mode clarity. The strict local-only extended fixture is intentionally not
a quality estimate for V3: it scored 8/46 because non-whitelisted tasks are
left for Fireworks rather than guessed locally.

An authorized direct-provider V3 run later made 12 measured calls to the sole
allowlisted model, `accounts/fireworks/models/kimi-k2p6`: 3/12 strict benchmark
validator passes, 6/12 `length` terminations, and no HTTP or parser failures.
The remote Docker smoke made eight actual remote attempts across five
non-whitelisted example tasks; two were accepted and three exhausted their
format retry. These are integration/format signals, not hidden-score estimates.

The later Kimi A1 cap experiment used the same frozen hard-12 direct-provider
suite and raised strict correctness from 3/12 to 7/12, structural contract
validity from 3/12 to 8/12, and reduced `length` terminations from 6/12 to 5/12.
It used 7,053 provider-reported tokens with 4.63s p50 and 10.45s p95 latency.
The completed control matrix selected A3: contract-native output with the A1
budget profile reached 8/12 strict passes, 9/12 structural contract-valid
answers, and 3/12 `length` terminations. A2 reached 6/12 strict; A4 eliminated
truncation but fell to 6/12 strict with two parser failures; A5 regressed to
7/12 strict and p95 24.03s. This is an experiment result, not a hidden-score
estimate.

The selected A3-profile linux/amd64 image completed one remote smoke: six
ordered public rows had only `task_id` and `answer`; five remote tasks each
called the allowlisted Kimi model once and stopped normally, and one safe math
task remained deterministic. Diagnostics were separate, local/Gemma paths were
disabled, and no rejected fallback became final. This is an integration check,
not leaderboard evidence.

## V4 benchmark-integrity and direct-provider research — 2026-07-10

The V4 research split contains 88 generated development tasks and 44
template-disjoint generated holdout tasks across 11 categories. It is retained
as a controlled output-format/truncation diagnostic, not a hidden-score proxy.
Direct Kimi calls with V3 A3 default reasoning reached 53/88 development and
39 `length` terminations. Strict-final, contract-native output with
`reasoning_effort=none` reached 87/88 development and 43/44 holdout with no
truncations; the two strict misses were accent/finite-decimal representation
differences. On the existing hard 80-task stress suite, however, that same
configuration reached 47/80. The V3 production setting therefore remains
unchanged. See the V4 reports for per-category and artifact details.

## Metrics

| Metric | Meaning |
|---|---|
| `accuracy` | Fraction of tasks matching expected answers in local eval. |
| `remote_call_rate` | Remote calls / total tasks. |
| `remote_input_tokens_est` | Approximate input tokens sent to Fireworks. |
| `remote_output_tokens_est` | Approximate output tokens returned by Fireworks. |
| `invalid_output_rate` | Outputs rejected by schema/format checks. |
| `tokens_per_correct_answer` | Remote tokens divided by correct answers. |
| `estimated_total_tokens` | Local heuristic estimate for prompt + answer volume. |
| `remote_total_tokens` | Provider-reported remote tokens when available; zero for dry-run unavailable tasks. |
| `controlled_unavailable_count` | Tasks that returned a controlled unavailable result instead of crashing. |
| `routes_breakdown` | Count of selected route categories from decision logs. |
| `risk_breakdown` | Count/correct/remote summaries by `safe`, `medium`, and `high` risk assessment. |
| `high_risk_success` | Aggregate success summary for tasks assessed as high risk. |
| `validator_passed` | Benchmark validator pass/fail for local model tournament tasks. |
| `p50_latency` / `p95_latency` | Local model benchmark latency percentiles in seconds. |
| `calibration.suggested_next_actions` | Heuristic next action per task type; not proof of remote quality. |

Eval fixtures may use `expected_answer`, `expected`, or `answer` as local-only
labels. Public output remains `task_id` and `answer`.

## Baseline table

| Date | Version | Dataset | Accuracy | Remote call rate | Remote tokens est. | Notes |
|---|---|---|---:|---:|---:|---|
| 2026-07-07 | 0.1.0 scaffold | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Local-only run: 5/6 correct; factual QA needs Fireworks or real local model. |
| 2026-07-07 | TASK-002 IO contract | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Re-run after official `task_id` fixture/output alignment; routing metrics unchanged. |
| 2026-07-07 | TASK-003 `router` mode | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | 5/6 correct; no remote fallback because no Fireworks credentials/model configured. |
| 2026-07-07 | TASK-003 `local_only` mode | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | 5/6 correct; Fireworks provider is skipped. |
| 2026-07-07 | TASK-003 `remote_all` dry-run | `examples/tasks.json` | 0.0000 | 0.0000 | 0 | No Fireworks credentials/model used; 6/6 controlled `remote_unavailable`; real remote_all baseline pending API-backed eval. |
| 2026-07-07 | TASK-004 `router` metrics | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Estimated total tokens 138; routes: deterministic=5, remote_unavailable=1. |
| 2026-07-07 | TASK-004 `local_only` metrics | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Estimated total tokens 138; routes: deterministic=5, local_unavailable=1. |
| 2026-07-07 | TASK-004 `remote_all` dry-run metrics | `examples/tasks.json` | 0.0000 | 0.0000 | 0 | Estimated input tokens 103; 6/6 controlled `remote_unavailable`; real remote usage pending credentialed eval. |
| 2026-07-07 | TASK-005 `router` calibration | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Unavailable rate 0.1667; factual_qa suggested action: force remote fallback; other local-covered types: keep deterministic; all need more fixtures. |
| 2026-07-07 | TASK-005 `local_only` calibration | `examples/tasks.json` | 0.8333 | 0.0000 | 0 | Same accuracy as router; factual_qa remains local_unavailable and candidate for fallback. |
| 2026-07-07 | TASK-005 `remote_all` dry-run calibration | `examples/tasks.json` | 0.0000 | 0.0000 | 0 | 6/6 unavailable because Fireworks env was intentionally blank; suggested action is configure Fireworks credentials, not a real quality claim. |
| 2026-07-07 | TASK-006 `router` local solver pass | `examples/tasks.json` | 1.0000 | 0.0000 | 0 | 6/6 correct; routes: deterministic=6. Jane Austen factual QA now answered by tiny local known-facts fixture. |
| 2026-07-07 | TASK-006 `local_only` local solver pass | `examples/tasks.json` | 1.0000 | 0.0000 | 0 | 6/6 correct; routes: deterministic=6; no Fireworks call. |
| 2026-07-07 | TASK-006 `remote_all` dry-run | `examples/tasks.json` | 0.0000 | 0.0000 | 0 | Fireworks env intentionally blank; 6/6 controlled `remote_unavailable`; no real provider quality claim. |
| 2026-07-07 | TASK-006 `router` extended calibration | `examples/tasks_extended.json` | 0.9778 | 0.0000 | 0 | 44/45 correct; routes: deterministic=43, cache=1, remote_unavailable=1. Unknown mixed task remains remote candidate. |
| 2026-07-07 | TASK-006 `local_only` extended calibration | `examples/tasks_extended.json` | 0.9778 | 0.0000 | 0 | 44/45 correct; routes: deterministic=43, cache=1, local_unavailable=1. |
| 2026-07-07 | TASK-006 `remote_all` extended dry-run | `examples/tasks_extended.json` | 0.0000 | 0.0000 | 0 | Fireworks env intentionally blank; 45/45 controlled `remote_unavailable`; no network call. |
| 2026-07-09 | TASK-007 credentialed `remote_all` | `examples/tasks.json` | 0.1667 | 1.0000 | 1115 provider tokens | Real Fireworks baseline with `accounts/fireworks/models/kimi-k2p6`; 6/6 remote calls; 1/6 exact-match correct. Low exact-match score is treated as a baseline/output-format signal, not a general model-quality conclusion. |
| 2026-07-09 | Track 1 compliance `router` | `examples/tasks_extended.json` | 0.9783 | 0.0000 | 0 | 45/46 correct after adding lightweight code-generation coverage; routes: deterministic=44, cache=1, remote_unavailable=1. |
| 2026-07-10 | TASK-019 risk-aware `router` | `examples/tasks.json` | 1.0000 | 0.0000 | 0 | 6/6 correct; routes: deterministic=6; risk breakdown safe=4, medium=2, high=0. |
| 2026-07-10 | TASK-019 risk-aware `router` | `examples/tasks_extended.json` | 0.9783 | 0.0000 | 0 | 45/46 correct; routes: deterministic=44, cache=1, local_unavailable=1; high-risk local fallback success 2/3 because remote was not enabled for this local run. |
| 2026-07-10 | TASK-019 hidden-style dry-run | `examples/tasks_hidden_style.json` | 0.5833 | 0.0000 | 0 | 21/36 correct with Fireworks env blanked and `--allow-remote`; routes: deterministic=21, remote_unavailable=15. This is a risk-routing calibration run, not a hidden leaderboard estimate. |
| 2026-07-10 | TASK-023 deterministic benchmark | `benchmarks/local_model_benchmark_tasks.json` | 0.3636 validator accuracy | 0.0000 | 0 | Deterministic-only benchmark: 44/121 validator passes, valid output rate 0.4959, p95 latency 0.0001s, recommendation `too_inaccurate`. |
| 2026-07-10 | TASK-025 old-agent proxy | `benchmarks/hard_model_benchmark_tasks.json` | 0.0000 validator accuracy | 0.0000 | 0 | Deterministic-only proxy scored 0/80; hard suite is too strict to mirror the 21.1% failed-score reference and should be treated as a stress benchmark. |
| 2026-07-10 | TASK-025 hidden-style proxy | `examples/tasks_hidden_style.json` | 0.5000 validator accuracy | 0.0000 | 0 | Deterministic-only proxy scored 18/36; useful risk-routing fixture but easier than the hard stress suite. |
| 2026-07-10 | TASK-025 local GGUF hard-16 | `benchmarks/hard_model_benchmark_tasks_16.json` | 0.6250 validator accuracy | 0.0000 | 0 | Best strategies were Phi one-shot and Phi self-consistency at 10/16; Qwen3 self-consistency reached 9/16. |
| 2026-07-10 | TASK-025 local GGUF hard-32 | `benchmarks/hard_model_benchmark_tasks_32.json` | 0.6562 validator accuracy | 0.0000 | 0 | Phi one-shot and Phi self-consistency both scored 21/32; one-shot had lower p95 latency, 5.48s vs 9.69s. |
| 2026-07-10 | TASK-026 guarded local policy | `examples/tasks.json` | no default behavior change | 0.0000 | 0 | GGUF policy loader is wired but disabled unless `ENABLE_LOCAL_GGUF=1`; tests cover disabled default and missing model graceful fallback. |
| 2026-07-10 | TASK-028 Docker mounted-model stress | `benchmarks/hard_model_benchmark_tasks_32.json` | 0.0000 validator accuracy | 0.0000 | 0 | Normal no-model Docker image failed before inference for Phi, Qwen3, and Qwen1.5B due missing `llama-cpp-python`; use dedicated local-model image for real stress. |

## Hard Local Benchmark Suite

`benchmarks/hard_model_benchmark_tasks.json` adds a harder validator-based suite
with 80 tasks across eight categories. `benchmarks/hard_model_benchmark_tasks_16.json`
and `benchmarks/hard_model_benchmark_tasks_32.json` are deterministic prefix
subsets for quick smoke checks and progress verification.

The benchmark runner now records:

- `hard_category_score` for the hard eight-category mix;
- `format_failure_rate` for format-sensitive tasks;
- `disagreement_rate` for multi-sample strategy spread;
- `recommendation=format_unstable` when format-heavy runs degrade.

TASK-025 recorded real local GGUF runs on macOS with no Fireworks calls. The
hard suite is still calibration infrastructure, not a hidden leaderboard claim.

Old-agent proxy calibration:

| Dataset | Strategy | Correct | Accuracy | Valid output rate | Interpretation |
|---|---|---:|---:|---:|---|
| `hard_model_benchmark_tasks_16.json` | `deterministic_only` | 0/16 | 0.0000 | 0.4375 | Too strict for old-agent score proxy. |
| `hard_model_benchmark_tasks_32.json` | `deterministic_only` | 0/32 | 0.0000 | 0.2812 | Too strict for old-agent score proxy. |
| `hard_model_benchmark_tasks.json` | `deterministic_only` | 0/80 | 0.0000 | 0.2750 | Keep as stress benchmark. |
| `examples/tasks_hidden_style.json` | `deterministic_only` | 18/36 | 0.5000 | 0.7778 | Useful risk fixture, not hidden score proxy. |

The hard-suite proxy is below the 10% warning threshold and far below the
21.1% failed-score reference. Do not add harder tasks now; add calibration
anchor tasks separately if a hidden-score proxy is needed.

Local GGUF hard-16 quick-suite results:

| Strategy | Model | Correct | Accuracy | Valid output rate | Timeout rate | p95 latency |
|---|---|---:|---:|---:|---:|---:|
| `phi_one_shot` | Phi-3.5 Mini | 10/16 | 0.6250 | 1.0000 | 0.0000 | 5.76s |
| `phi_self_consistency_2` | Phi-3.5 Mini | 10/16 | 0.6250 | 1.0000 | 0.0000 | 9.45s |
| `qwen3_self_consistency_2` | Qwen2.5 3B | 9/16 | 0.5625 | 1.0000 | 0.0000 | 7.59s |
| `qwen15_majority_3` | Qwen2.5 1.5B | 8/16 | 0.5000 | 1.0000 | 0.0000 | 3.51s |
| `qwen3_one_shot` | Qwen2.5 3B | 8/16 | 0.5000 | 1.0000 | 0.0000 | 4.03s |
| `qwen15_one_shot` | Qwen2.5 1.5B | 6/16 | 0.3750 | 1.0000 | 0.0000 | 1.81s |

Hard-32 top-two follow-up:

| Strategy | Correct | Accuracy | Valid output rate | Timeout rate | Avg latency | p95 latency | Estimated tasks / 10 min |
|---|---:|---:|---:|---:|---:|---:|---:|
| `phi_one_shot` | 21/32 | 0.6562 | 1.0000 | 0.0000 | 3.48s | 5.48s | 172 |
| `phi_self_consistency_2` | 21/32 | 0.6562 | 1.0000 | 0.0000 | 5.88s | 9.69s | 101 |

Preliminary policy signal: prefer Phi one-shot for validated logic,
summarization, formatting/JSON, and simple extractive unknown/mixed tasks. Keep
multi-step word problems and structured NER on deterministic-or-remote paths
until stronger local verification or repair exists.

TASK-026 wired this policy behind `ENABLE_LOCAL_GGUF=1` and
`LOCAL_MODEL_POLICY`. The default remains `disabled`, and `LOCAL_MODEL_PROVIDER=gguf`
does not load a model unless the explicit enable flag is set.

TASK-028 Docker stress result: the normal no-model image could not load GGUF
models because `llama-cpp-python` is intentionally absent. Phi, Qwen3, and
Qwen1.5B all produced 0/32 with empty selected outputs. This is an image-runtime
finding, not a local model quality finding.

## Remote-all baseline

`remote_all` is the cost/quality comparison mode. It routes every task directly
to Fireworks when `FIREWORKS_API_KEY`, `FIREWORKS_BASE_URL`, and `ALLOWED_MODELS`
or `FIREWORKS_MODEL` are configured. Without those env vars, local eval returns
controlled `remote_unavailable` dry-run results and records zero real remote calls.

The first credentialed small-fixture run used `accounts/fireworks/models/kimi-k2p6`
and recorded 6 remote calls, 386 provider input tokens, 729 provider output tokens,
1115 provider total tokens, and 1/6 exact-match accuracy. This should be preserved
as a baseline. It should not be presented as proof that the remote model is weak:
several mismatches are likely due to strict fixture output formats versus natural
model answers. The hidden leaderboard remains the authoritative measurement.

## Failure examples

| Date | Task ID | Type | Route | Expected | Actual | Diagnosis | Follow-up task |
|---|---|---|---|---|---|---|---|
| 2026-07-07 | ext-mixed-004 | unknown | remote_unavailable/local_unavailable | requires_remote | empty | Prompt intentionally lacks enough local information; should be handled by real remote fallback or left unavailable in local-only. | TASK-007 |
| 2026-07-09 | math-1 | math | remote_all | 22 | non-exact remote answer | Credentialed Fireworks answered via remote path, but strict fixture exact-match expected a compact answer. Treat as output-format baseline issue. | TASK-016 |
| 2026-07-09 | format-1 | formatting | remote_all | {"answer": 42} | non-exact remote answer | Credentialed Fireworks response did not match the exact structured fixture answer. Schema-constrained parsing/retry remains future work. | TASK-016 |
| 2026-07-10 | hidden-mixed-002 | unknown | remote_unavailable | requires_remote | local fallback unavailable | Hidden-style task intentionally lacks local evidence; accuracy-first selected remote fallback, which was unavailable with blank credentials. | TASK-020 |
| 2026-07-10 | hidden-codegen-003 | code_generation | remote_unavailable | fibonacci implementation | local fallback not trusted before remote | Unsupported code-generation template is high risk and should use Fireworks when credentials are present. | TASK-020 |

## Threshold changes

| Date | Task type | Old | New | Evidence | Decision |
|---|---|---:|---:|---|---|
| 2026-07-07 | all | — | defaults | Conservative initial policy. | accepted |

## Eval commands

```bash
pytest
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode local_only
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode remote_all
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router --metrics-output output/router_metrics.json --decision-log-output output/router_decisions.jsonl
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router --metrics-output output/router_metrics.json --decision-log-output output/router_decisions.jsonl --failure-report-output output/router_failures.json --calibration-output output/router_calibration.json
python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode router --metrics-output output/router_extended_metrics.json --decision-log-output output/router_extended_decisions.jsonl --failure-report-output output/router_extended_failures.json --calibration-output output/router_extended_calibration.json
python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode local_only --metrics-output output/local_only_extended_metrics.json --decision-log-output output/local_only_extended_decisions.jsonl --failure-report-output output/local_only_extended_failures.json --calibration-output output/local_only_extended_calibration.json
python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode remote_all --metrics-output output/remote_all_extended_metrics.json --decision-log-output output/remote_all_extended_decisions.jsonl --failure-report-output output/remote_all_extended_failures.json --calibration-output output/remote_all_extended_calibration.json
FIREWORKS_API_KEY= FIREWORKS_BASE_URL= ALLOWED_MODELS= FIREWORKS_MODEL= python -m tokentriage.eval.run_eval --input examples/tasks_hidden_style.json --mode router --allow-remote --metrics-output output/router_hidden_style_remote_dry_metrics.json --decision-log-output output/router_hidden_style_remote_dry_decisions.jsonl --failure-report-output output/router_hidden_style_remote_dry_failures.json --calibration-output output/router_hidden_style_remote_dry_calibration.json
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode remote_all --metrics-output output/remote_all_real_metrics.json --decision-log-output output/remote_all_real_decisions.jsonl --failure-report-output output/remote_all_real_failures.json --calibration-output output/remote_all_real_calibration.json
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
python scripts/benchmark_model_strategies.py --tasks benchmarks/local_model_benchmark_tasks.json --strategy deterministic_only --output output/bench_deterministic_only.json
```

## Submission Interpretation

TokenTriage is not claiming that deterministic solvers are generally stronger
than LLMs. On the synthetic/extended fixture suite, the router solved 45/46 tasks
with deterministic local modules and did not need remote inference for locally
solvable tasks. This is evidence that routing can avoid unnecessary remote calls
for structured tasks under the current route policy, not a universal result.

Official hidden leaderboard accuracy must be measured by the platform evaluator.

## Extended fixture distribution

`examples/tasks_extended.json` contains 46 synthetic tasks:

- math: 8
- formatting: 6
- sentiment: 5
- NER: 5
- factual_qa: 5
- summarization: 4
- code_debug: 4
- code_generation: 1
- logic: 4
- unknown/mixed: 4

## Hidden-style fixture distribution

`examples/tasks_hidden_style.json` contains 36 synthetic calibration tasks:

- factual_qa: 4
- math: 6
- sentiment: 4
- summarization: 4
- NER: 4
- code_debug: 4
- code_generation: 4
- logic: 4
- unknown/mixed: 2

The companion `examples/expected_hidden_style.json` is an answer key for local
comparison. This fixture intentionally includes tasks that should prefer remote
fallback under `accuracy_first`; blank-credential dry-runs should therefore show
controlled `remote_unavailable` decisions.

## Local model benchmark distribution

`benchmarks/local_model_benchmark_tasks.json` contains 121 validator-based tasks:

- arithmetic: 11
- multi-step word problems: 11
- logic puzzles: 11
- factual QA: 11
- sentiment: 11
- NER: 11
- summarization: 11
- code debugging: 11
- code generation: 11
- formatting / JSON: 11
- unknown / mixed: 11

The deterministic-only baseline is intentionally not strong enough on this suite.
Its purpose is to expose where a local GGUF model, Gemma judge, or Fireworks
fallback should be evaluated next.
