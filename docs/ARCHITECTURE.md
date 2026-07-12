# Architecture

## TASK-049 post-89.5% accuracy candidate

A6 preserves P0, proof gates, one call, and output durability. Kimi handles
logic/code; MiniMax handles other unresolved tasks. Prompt-only C0-C12 classes
select conservative caps, with expanded margins for mixed sentiment, factual
comparisons, code, and unknown work. No local LLM or generic repair is enabled.

## TASK-050 A6.1 code-generation routing fix

Prompt-only classification recognizes explicit imperative code creation and
implementation requests before model selection. Output prediction and debugging
remain `code_debug`; explanations, complexity questions, JSON extraction, math,
logic, NER, and summaries are not promoted to generation. No other A6 behavior
changes.

## TASK-047 gate-optimized winner

```text
official prompt-only input
-> durable ordered fallback checkpoint
-> prompt-only task/contract inference
-> existing proof-backed deterministic whitelist
-> Kimi K2P7 Code for code_debug/code_generation
-> MiniMax M3 otherwise
-> minimal P0 instruction, reasoning none, plain text, 220-token cap
-> conservative parse and atomic task_id/answer checkpoint
```

The atomic results-file boundary enforces the participant contract: every
persisted `answer` is a string. Existing strings are preserved unchanged;
structured, numeric, boolean, and null candidates are compact JSON-serialized
once with Unicode preserved. This is a serialization-only safeguard and does
not alter route selection or answer semantics.

No generative local model is enabled: fresh easy-task accuracy peaked at 11/16,
far below the 99% selective-precision gate. Python accepted none of the 200 new
rubric tasks, preserving zero false accepts but saving no calls on that suite.
The fresh 96-task seal selected the hybrid at 86/96 versus 72/96 for the control.
It is the observed <=4,000 aggregate Pareto winner, while some 19-task mixtures
exceed 4,000 tokens. Existing runtime allowlist authorization, provider
centralization, proof gates, deadlines, and public-output durability are
unchanged.

## Track 1 actual-model winner

```text
official task_id/prompt input
-> durable ordered fallback checkpoint
-> prompt-only classification and answer contract
-> proof-backed deterministic literal/exact-tool whitelist
-> exact runtime ALLOWED_MODELS authorization
-> Kimi K2P7 Code P3 when classified code
-> MiniMax M3 P0 otherwise, including uncertain tasks
-> conservative parse and public task_id/answer checkpoint
```

Runtime `ALLOWED_MODELS` is authoritative. The historical endpoint registry no
longer intersects or narrows it; any optional registry record is capability
evidence only. Clearly non-chat model IDs are filtered conservatively. Short
and full IDs are preserved except for the two bijective MiniMax/Kimi pairs that
were directly proven necessary because short calls returned 404 while full-path
calls succeeded. Gemma IDs are never rewritten because neither short nor full
forms succeeded.

The sealed winner is one-call and model-specific: MiniMax receives the measured
minimal P0 instruction; Kimi receives the measured silent-verification P3
instruction. Both use reasoning disabled, plain-text response mode,
temperature zero, and 512 completion tokens. Optional repair, secondary models,
generic structured response mode, category prompts, local LLMs, and Gemma are
disabled. Deterministic acceptance still requires a known contract,
`safe_proof`, complete input consumption, and verifier validity.

Fresh sealed evidence was 119/136 for the winner versus 113/136 for direct
Kimi. The prompt classifier routed 120 tasks to MiniMax and 16 to Kimi in the
frozen research bundle. Production validation completed 112/112 primary calls
and reproduced 110/112 after the task allowance was raised from 6.75 to 18
seconds while remaining below the 30-second request boundary.

## Endpoint-verified multi-model candidate

```text
normalize prompt and infer contract
-> exact quantity / isolated Python output / explicit JSON
-> intersect endpoint registry with runtime ALLOWED_MODELS
-> GLM 5.1 for unresolved logic, Kimi K2P6 otherwise
-> DeepSeek V4 Pro only for objective constrained-summary repair
-> preserve original candidate for every other invalid coarse contract
-> output-safe checkpoint
```

`tokentriage/model_registry.py` loads the versioned registry and fails closed
when no endpoint-confirmed production record intersects `ALLOWED_MODELS`.
Solvers never call providers. A task-local model override is created only by
the router for the bounded summary-repair attempt. `FIREWORKS_MODEL`, when
explicitly supplied, still pins selection and must itself be allowed.

Generic format repair remains disabled. The M4 experiment proved that coarse
internal contracts can reject externally correct objects/code and destructively
rewrite them. Two attempts are enabled only so a constrained-summary verifier
can invoke the configured alternate; all other paths preserve the first
nonempty candidate or fail safely.

The endpoint registry is capability evidence, not policy. Production model
selection always remains inside runtime-injected `ALLOWED_MODELS`.

`ALLOWED_MODELS` normalization accepts only runner representations that resolve
to exact IDs (plain/quoted scalar, comma/space/newline list, JSON array, or
Python-style string list), then deduplicates in order before registry
intersection. Unknown IDs are never promoted. Runtime rows have an internal
`PENDING`, `LOCAL_FINAL`, `REMOTE_FINAL`, or `SAFE_FAILURE` state; only the
public `task_id`/`answer` projection is written to `results.json`.

## Emergency prompt-only exact-tools candidate

The emergency candidate preserves the durable output lifecycle and uses only
prompt-derived evidence:

```text
strict prompt-only input -> prompt classifier and typed contract
-> exact quantity proof or bounded Python-output child
-> structural verifier -> one strict-final/no-reasoning Kimi fallback
-> preserve sole nonempty candidate -> atomic checkpoint
```

`tokentriage/code_execution.py` recognizes only an exact Python-output question
with one fenced program. It rejects imports, I/O, dynamic evaluation, private
attributes, classes, asynchronous constructs, exceptions, `while`, unknown
calls, empty output, stderr, nonzero exit, timeout, and output overflow. Safe
programs run under `python -I -S` in a separate process with a sanitized
environment and a 1.5-second timeout; code is never evaluated in the router.

`tokentriage/features.py` now distinguishes print-output debugging from code
generation and identifies high-precision quantitative and relation-logic prompt
patterns without benchmark category labels. Exact acceptance still requires
`safe_proof`, `entire_input_consumed`, a known contract, and verifier validity.

This historical emergency profile was superseded by the endpoint-verified
candidate above. The exact tools remain promoted; its Kimi-only and one-attempt
assumptions no longer describe the current local image.

## Local safe-token candidate

The local architecture lab preserves the complete C0/output-safe lifecycle and
adds one proof-backed stage only when runtime mode is `router` with accuracy
mode enabled:

```text
strict input -> early typed checkpoint -> quantity grammar whitelist
-> exact candidate plus full-consumption proof -> accept locally
-> otherwise one generic C0 Kimi request -> atomic checkpoint
```

`tokentriage/quantity_solver.py` recognizes six closed quantity grammars:
inventory percentage plus removal, percent-full tank plus drain, two sequential
discounts, absent population plus a fractional departure, dilution by pure
water, and a two-leg trip with one stop. Unsupported or incomplete prompts
return `None`. Router acceptance still requires the numeric answer contract,
`safe_proof`, `entire_input_consumed`, and the normal verifier.

No local GGUF is in the promoted route. Granite 4.0 1B role experiments showed
better typed output than earlier compact models, but tool routing is redundant
with directly trying cheap exact tools, and NER/direct answers lack an
independent semantic completeness proof.

## C0 direct accuracy candidate

The C0 image keeps the output-safe lifecycle below but selects `remote_all` as
its production mode. It performs one generic strict-final, no-reasoning,
contract-native Fireworks request at temperature zero for every task. Alternate
local, semantic, specialist, repair, retry, committee, and cache paths are
disabled by baked non-secret Docker settings.

```text
strict input -> early typed checkpoint -> one allowlisted Kimi request
-> contract-native parse -> record contract validation
-> preserve valid or sole nonempty remote candidate, otherwise typed fallback
-> atomic checkpoint
```

Preservation after failed coarse contract validation is deliberate: the direct
C0 evidence graded parsed answers out of process and several strictly correct
answers were marked invalid by the generic internal contract validator. Such a
candidate is never cached. Provider failures still leave the initialized typed
fallback. Cache identity nevertheless versions all C0 behavior controls so an
accidentally enabled cache cannot cross policy profiles.

## Output-safe production runtime

The production entrypoint treats `/output/results.json` as a durable checkpoint,
not a final report written after the batch:

```text
strictly read and validate official task list
-> initialize one ordered contract-shaped fallback row per task
-> atomic initial write before router/model/network work
-> solve one task inside an exception boundary
-> replace that row only after a complete result exists
-> atomic checkpoint of the full ordered list
-> stop new work at the finalization reserve
-> final atomic write
```

`tokentriage/runtime.py` owns this lifecycle. `tokentriage/io_contract.py` owns
input validation, fallback initialization, public-schema validation, and durable
atomic replacement through `results.json.tmp`, file flush/fsync, `os.replace`,
and best-effort parent-directory fsync. A failed replacement never deletes the
last valid public file. Stale temporary files are overwritten and removed.

The global budget defaults to 570 seconds with a 30-second finalization reserve.
Each task receives at most 110 seconds. A remote attempt needs the complete
configured connect-plus-read budget (5 + 45 seconds by default) before it can
start. These limits bound provider stalls while leaving the latest checkpoint
valid under `SIGTERM`, `SIGKILL`, or OOM; cleanup cannot run after `SIGKILL`, so
the early and per-task checkpoints are the resilience mechanism.

Production input is a top-level list with unique non-empty task IDs. Legacy
wrapper objects remain supported by library/eval callers for old local fixtures,
but not by `tokentriage.main`. Invalid input does not create a misleading result
file. Output permission errors are reported separately from provider failures.

## N0 specialist-prompt candidate

The first staged N8 component is implemented behind
`ENABLE_CATEGORY_PROMPTS=true` and is not a production default:

```text
prompt-only semantic classification
-> exactly one high-confidence public category: add versioned specialist instruction
-> ambiguous or unsupported: retain generic Kimi prompt
-> infer category-native answer contract
-> existing validated Fireworks route
```

The eight specialist categories are factual QA, math, sentiment, summarization,
NER, code debugging, logic, and code generation. JSON and formatting words affect
the answer contract but never select a semantic specialist. The classifier does
not require input labels. It ignores them for specialist selection so evaluation
can pass only `task_id` and `prompt`.

`tokentriage/prompts/specialists.py` owns the prompt-only classifier, prompt
version, and short category-native instructions. Ambiguity is proof that the
specialist is unsafe, so the provider uses the unchanged generic prompt. Cache
identity includes the selected model, answer contract, prompt/response/reasoning
modes, specialist category, and prompt version. Diagnostics record selection and
application separately; public rows remain only `task_id` and `answer`.

N0 is gated: it stays disabled until a frozen paired validation shows at least
two net additional correct tasks without a category regression. The authorized
44-task frozen Kimi A/B recorded a net strict gain of zero, so
`N0_GATE_FAILED`; the default remains disabled. See
`reports/N0_SPECIALIST_AB_EVALUATION.md`.

## Semantic NER source-span candidate

`ENABLE_SEMANTIC_NER=true` activates a separate, disabled-by-default semantic
component; it neither needs nor changes N0 category prompting. Its narrow route
is:

```text
explicit source-delimited NER request
-> high-precision type/schema recognizer
-> exact source-span extraction with offsets
-> complete ordered semantic verification
-> accept only an exact verified candidate
-> otherwise generic Kimi fallback and, when supported, one concrete semantic repair
```

The first version supports emails, URLs, phone numbers, dates, times, money,
and percentages in explicit JSON-array contracts. It records source offsets and
types as internal evidence, but diagnostics omit source entity text and public
rows remain only `task_id` and `answer`. Generic named entities, people,
organizations, locations, unsupported schemas, and undelimited sources are not
locally accepted. Cache identity includes enabled state plus semantic tool and
verifier versions. See `reports/SEMANTIC_NER_SOURCE_SPANS_IMPLEMENTATION.md`.

## V3 primary accuracy path

When `ACCURACY_MODE=true` (the production Docker default), TokenTriage does not
use the legacy local-GGUF or Gemma paths. Its route is deliberately narrow:

```text
normalize -> canonical category + answer contract -> safe deterministic whitelist
-> one ranked allowlisted Fireworks model -> conservative parse -> structural validation
-> at most one retry/format repair -> public serialization
```

Only candidates with a proof-like deterministic acceptance condition may bypass
Fireworks. Invalid/rejected candidates are never returned or cached. The cache
key includes the selected model and contract; `DISABLE_CACHE=true` disables it
for benchmarks. Diagnostics go only to `DIAGNOSTICS_PATH`, never `results.json`.

The selected Kimi A3 profile keeps the production prompt and default reasoning
behavior, uses contract-native response mode, and raises caps to `256` simple,
`1024` default/reasoning, `1536` code, and `512` structured/summarization.
Prompt, response, and reasoning controls remain explicit environment options;
the benchmark alone may vary them until a separately measured winner is selected.

## System diagram

```text
┌────────────────────┐
│ /input/tasks.json  │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ IO Contract Layer  │  normalize ids, prompts, task types
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Feature Extractor  │  length, numbers, code, schema, keywords
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Task Classifier    │  math/code/factual/sentiment/NER/etc.
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Risk Classifier    │  safe/medium/high, remote preference, local permissions
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Exact Cache        │  normalized prompt + task type -> accepted answer
└─────────┬──────────┘
          │ miss
          ▼
┌────────────────────┐
│ Deterministic Tier │  zero-token solvers
└─────────┬──────────┘
          │ candidate
          ▼
┌────────────────────┐
│ Verifier Gate      │  score, reasons, threshold
└──────┬────────┬─────┘
       │ accept │ reject
       ▼        ▼
   output   ┌────────────────────┐
            │ Local LLM Tier     │  Gemma/ROCm/quantized backend hook
            └─────────┬──────────┘
                      │ candidate
                      ▼
            ┌────────────────────┐
            │ Verifier Gate      │
            └──────┬────────┬────┘
                   │ accept │ reject
                   ▼        ▼
                output   ┌────────────────────┐
                         │ Gemma Judge        │  optional verify/repair/arbitrate
                         └─────────┬──────────┘
                                   ▼
                         ┌────────────────────┐
                         │ Fireworks Fallback │  OpenAI-compatible API
                         └─────────┬──────────┘
                                   ▼
                         ┌────────────────────┐
                         │ Final verification │
                         └─────────┬──────────┘
                                   ▼
                         ┌────────────────────┐
                         │ /output/results.json│
                         └────────────────────┘
```

## Main modules

| Module | Responsibility |
|---|---|
| `tokentriage/io_contract.py` | Read official `task_id`/`prompt` tasks from JSON, normalize supported local aliases, write `task_id`/`answer` result JSON. |
| `tokentriage/features.py` | Extract prompt features and infer task type. |
| `tokentriage/prompts/specialists.py` | Infer an opt-in prompt-only semantic specialist and provide versioned category-native instructions. |
| `tokentriage/risk.py` | Assign safe/medium/high risk, reasons, and local/remote preferences. |
| `tokentriage/router.py` | Own all routing and escalation decisions. |
| `tokentriage/local_solvers/*` | Return local candidate answers without remote calls. |
| `tokentriage/models/local_llm.py` | Extension point for actual local model inference. Scaffold starts with a heuristic fallback. |
| `tokentriage/models/local_gguf.py` | Optional `llama-cpp-python` GGUF backend enabled only when explicitly configured. |
| `tokentriage/gemma_judge.py` | Optional Gemma-via-Fireworks quality-control layer for verify, repair, and arbitration. |
| `tokentriage/benchmark_validators.py` | Validator engine for local model strategy benchmarks. |
| `tokentriage/verifier.py` | Score candidate answers and produce gate reasons. |
| `tokentriage/providers/fireworks.py` | Remote OpenAI-compatible Fireworks client. |
| `tokentriage/cache.py` | Exact in-memory cache for repeated normalized prompts. |
| `tokentriage/token_accounting.py` | Lightweight deterministic token estimates and provider usage parsing. |
| `tokentriage/decision_log.py` | Structured per-task route decision records and JSONL writer. |
| `tokentriage/eval/run_eval.py` | Local evaluation and routing/token proxy metrics. |

## Routing policy

The default `router` mode evaluates candidates in this order:

1. Exact cache.
2. Risk assessment for the classified task.
3. Deterministic solver matching the task type.
4. Generic deterministic solvers if task type is uncertain.
5. Local LLM/heuristic tier when allowed by risk.
6. Optional Gemma judge for uncertain medium-risk local answers.
7. Fireworks fallback when local verification fails, no safe local answer exists,
   or the task is high risk under the active strategy.

The router accepts a candidate only when:

```text
candidate is valid AND verifier.score >= threshold[task_type]
```

Thresholds are conservative by default. Lower them only after evaluation.

`ROUTER_STRATEGY=accuracy_first` is the default runtime strategy. Safe tasks use
deterministic/local tiers first. Medium-risk tasks use deterministic/local tiers
first and escalate when verification fails. High-risk tasks defer weak local
acceptance and prefer Fireworks when credentials and route policy allow it. If
Fireworks is unavailable, the router returns the best local fallback or an empty
controlled no-answer result without crashing the batch.

`ROUTER_STRATEGY=token_first` keeps local fallbacks more aggressively and is
intended for experiments after accuracy is known to be above the gate.

Additional eval/runtime modes:

- `local_only`: runs cache, deterministic solvers, and local heuristic/model tier only;
  it never invokes the remote provider.
- `remote_all`: classifies task type, skips cache/local tiers, and routes every task
  directly through `tokentriage/providers/fireworks.py`. Missing Fireworks env vars
  produce controlled `remote_unavailable` dry-run results without network calls.

## Task type thresholds

| Task type | Default threshold | Reason |
|---|---:|---|
| math | 0.92 | Numeric answers are easy to verify, so false confidence should be rare. |
| code_debug/code_generation | 0.92 | Incorrect code can fail hidden tests. |
| factual_qa | 0.88 | Local hallucination risk is high. |
| logic | 0.88 | Short logic tasks can be deceptively hard. |
| summarization | 0.80 | Extractive summaries can be acceptable for simple cases. |
| NER | 0.76 | Spans can be checked against source text. |
| sentiment | 0.70 | Keyword and lightweight heuristics often work. |
| formatting | 0.78 | Schema validation is usually strong. |
| unknown | 0.90 | Unknown tasks should route conservatively. |

## Route Policy And Calibration

Route thresholds live in `tokentriage/route_policy.py` as `RoutePolicyEntry` records.
Each task type can define:

- `min_confidence`
- `min_verifier_score`
- `allow_deterministic`
- `allow_local_llm`
- `allow_remote_fallback`
- `max_estimated_remote_tokens`

The router accepts local candidates through this centralized policy instead of
scattered threshold checks. Eval and runtime can load JSON overrides with
`--route-policy`; YAML is intentionally not supported yet to avoid a dependency.

Risk assessment is separate from threshold policy. `tokentriage/risk.py` marks
unknown task types, constraint-heavy logic puzzles, relative multi-step math word
problems, unsupported code generation, nontrivial debugging, ungrounded factual
QA, strict-format summaries, and semantic-label NER as high risk. High-risk
deterministic candidates can still be kept as fallbacks, but in
`accuracy_first` they should not block a remote attempt when remote is available.

Calibration reports are opt-in eval artifacts. They summarize per-task-type, per-route,
and per-solver accuracy, estimated tokens per correct answer, unavailable rate, and
suggested next actions. These suggestions are heuristic and should not be treated as
proof of remote quality unless a real Fireworks-backed run was performed.

## Why deterministic solvers first

Deterministic solvers have three advantages:

1. zero remote token cost;
2. predictable behavior;
3. strong verifiability.

They should stay small and task-specific. Do not turn a deterministic solver into a hidden model client.

Current deterministic coverage:

- math: safe arithmetic expressions, percentages, same-unit addition/subtraction,
  and short addition/subtraction word problems;
- formatting: JSON normalization/field extraction, case conversion, and
  comma-separated list extraction;
- sentiment: small positive/negative/neutral lexicon with simple negation;
- NER: source-grounded emails, URLs, dates, and conservative title/mixed-case spans;
- summarization: extractive first-sentence, first-two-sentence, or explicit key-sentence summaries;
- code_debug: constrained Python syntax diagnostics and simple `print(<arithmetic>)` output;
- code_generation: small deterministic Python function templates for constrained specs, otherwise remote fallback;
- factual_qa: answers explicitly stated in the prompt plus a tiny local known-facts map;
- logic: simple transitive syllogism, modus ponens, and small either-or patterns.

These solvers must never key behavior by `task_id`; fixtures are used to test
prompt-feature generalization only.

## Local model extension point

`tokentriage/models/local_llm.py` currently contains a heuristic placeholder. Replace it with a real local model backend when the target hardware/runtime is confirmed. Keep the public interface unchanged:

```python
class LocalLLMSolver:
    def solve(self, task: Task) -> CandidateAnswer | None:
        ...
```

Possible backends:

- ROCm/PyTorch local Gemma model;
- llama.cpp or GGUF local model;
- vLLM-compatible local endpoint;
- CPU-only tiny model fallback.

Any backend change must update `docs/DECISIONS.md`, `Dockerfile`, `README.md`, and eval notes.

`tokentriage/models/local_gguf.py` is the current optional GGUF adapter. Runtime
use is disabled unless `ENABLE_LOCAL_GGUF=1` and `LOCAL_MODEL_POLICY` resolves to
an enabled policy. `LOCAL_MODEL_PROVIDER=gguf` alone is not enough to load a
model. Policy resolution lives in `tokentriage/local_model_policy.py` and reads
`LOCAL_POLICY_CONFIG`, defaulting to `configs/local_model_policy.example.json`.

Supported policy names are `disabled`, `phi_strong`, `qwen3_balanced`,
`qwen15_fast`, and `auto`. The loader chooses a single model path, benchmark
strategy, allowed task types, and GGUF runtime parameters. GGUF candidates are
attempted only on allowed medium-risk task types. High-risk tasks prefer
Fireworks unless a deterministic proof-like answer has already passed
verification.

The GGUF adapter reads `LOCAL_MODEL_PATH`, `LOCAL_GGUF_N_CTX`,
`LOCAL_GGUF_THREADS`, `LOCAL_GGUF_MAX_TOKENS`, `LOCAL_GGUF_TIMEOUT_S`,
`LOCAL_GGUF_TEMPERATURE`, and stop sequences from `LOCAL_GGUF_STOP_SEQUENCES`.
The v2 defaults are `n_ctx=1024`, `threads=2`, `max_tokens=64`, and
`timeout_s=20`. Missing model files, missing `llama-cpp-python`, OOM, timeout,
and generation failures return no candidate instead of crashing a batch.

## Gemma judge layer

`tokentriage/gemma_judge.py` uses Gemma via Fireworks as a quality-control layer,
not as a naive fallback. Modes:

- `verify`: inspect one local candidate and return `accept`, `repair`, or `escalate`;
- `arbitrate`: choose among two or three local candidates or escalate;
- `repair_format`: repair compact output formatting or escalate.

The judge selects only Gemma model IDs present in `ALLOWED_MODELS`. If no Gemma
model is allowed, if credentials are missing, or if the response is malformed,
the router skips the judge and continues to the existing safe fallback path.
Judge metadata is only present in debug/eval metadata and never in public output.

## Remote provider

Remote calls are centralized in `tokentriage/providers/fireworks.py`.

Rules:

- read API key, base URL, and model ids from env;
- never call remote from solvers;
- choose only from `ALLOWED_MODELS` when it is present;
- allow `FIREWORKS_MODEL` only when it is present in `ALLOWED_MODELS`;
- prefer Kimi/code-reasoning style allowed models for math, logic, and code tasks;
- prefer Minimax/Gemma style allowed models for factual, summarization, sentiment, and NER tasks;
- fall back to the first allowed model when no preference matches;
- require `FIREWORKS_BASE_URL` before making any remote request;
- use `temperature=0` and task-type-aware `max_tokens`;
- keep prompts short and task-type bounded;
- request JSON-only output;
- track approximate token usage;
- fail gracefully when credentials are missing.

`tokentriage/providers/fireworks.py` remains the only module with HTTP request
logic for Fireworks. The Gemma judge calls the provider's chat-completion helper
so all remote calls continue to use `FIREWORKS_BASE_URL` and `ALLOWED_MODELS`.

## Validator benchmark

The local strategy benchmark lives outside the public harness:

- `benchmarks/local_model_benchmark_tasks.json`: 121 validator-based synthetic tasks;
- `benchmarks/hard_model_benchmark_tasks.json`: 80 validator-based hard tasks
  across eight categories, with deterministic `16` and `32` prefix subsets for
  smoke benchmarking;
- `tokentriage/benchmark_validators.py`: exact, numeric, JSON, summary, regex,
  any-of, and constrained Python-function validators;
- `scripts/benchmark_model_strategies.py`: deterministic and GGUF strategy
  tournament with latency, timeout, disagreement, category accuracy, hard
  category score, format-failure rate, and recommendation metrics;
- `scripts/summarize_benchmark_results.py`: compare multiple benchmark outputs
  side by side.

Normal tests do not require real GGUF models, Fireworks credentials, or network.

## Evaluation Interpretation

Local fixture results are regression and calibration signals, not hidden
leaderboard claims. On `examples/tasks_extended.json`, the router currently solves
45/46 tasks with deterministic local modules and records no successful remote calls
because the fixture is mostly structured and locally solvable under the current
route policy. This should be described as routing avoiding unnecessary remote
inference for locally solvable tasks, not as deterministic solvers being generally
stronger than LLMs.

The credentialed `remote_all` small-fixture baseline with
`accounts/fireworks/models/kimi-k2p6` recorded 6 remote calls, 1115 provider tokens,
and 1/6 exact-match accuracy. This is a useful baseline and output-contract signal,
not a final conclusion about model quality. Official accuracy must be measured by
the platform's hidden evaluator.

## Cache

The cache is intentionally exact and conservative:

```text
hash(normalized_prompt + inferred_task_type) -> answer
```

Do not add semantic cache unless eval proves it is safe.

## Failure behavior

If local answer fails and remote is unavailable:

1. return the best local candidate if any;
2. include debug route metadata only when debug output is enabled;
3. never crash the whole batch because one task is hard.

For final hackathon scoring, ensure `ALLOW_REMOTE=true` and Fireworks credentials/model ids are configured.

## Route Decision Logging

Public `/output/results.json` stays minimal by default: `task_id` and `answer`.
Eval diagnostics are written only when requested through `--metrics-output` and
`--decision-log-output`.

Each route decision captures:

- `task_id`, `mode`, `task_type`, selected route, solver, reason, and confidence;
- whether remote was used and which remote model answered;
- estimated input/output token counts from the local heuristic;
- provider-reported remote input/output/total tokens when Fireworks returns usage;
- controlled unavailable/error fields and latency.

Dry-run `remote_unavailable` decisions record zero remote tokens but keep estimated
input tokens so local comparisons can still estimate prompt volume.

Risk-aware metrics now include:

- `risk_breakdown` in aggregate metrics;
- `high_risk_success` in aggregate metrics;
- `per_risk_accuracy` and `high_risk_task_success` in calibration reports.

## M9 deadline coverage scheduling

The output-safe runtime reserves final serialization time first, then schedules
one adaptive primary remote opportunity for each remaining task before allowing
optional repair. The primary estimate starts from measured C0 latency and uses
bounded observed p75/rolling-p75 updates. This prevents a worst-case provider
timeout from being reserved independently for every late task while retaining
the final checkpoint reserve.
