# TokenTriage Agent

A router-first AI agent that solves structured tasks locally and escalates to Fireworks only when remote inference is needed.

TokenTriage Agent is a Track 1 hybrid token-efficient routing project for the AMD Developer Hackathon: ACT II. Track 1 ranks token efficiency only after an accuracy gate is passed, so the router now defaults to an accuracy-first policy: preserve safe zero-token deterministic wins, but prefer Fireworks for prompts that look risky and are not locally verifiable.

## Ultimate gate-optimized local candidate

The post-89.5% local candidate keeps P0 and the one-call architecture, routes
logic as well as code to Kimi K2P7 Code, and uses conservative prompt-derived
completion caps. A frozen 128-task seal scored 119/128 versus 115/128 for
`53c4f85`, using 23,634 versus 25,798 provider tokens. These are local sealed
results, not official hidden scores.

A6.1 fixes one production-only classifier gap for explicit code-generation
requests such as `Return Python code only defining ...`. The new 128-task run
retained 119/128, used 24,140 provider tokens, and routed all 16 generation
tasks plus all 16 debugging tasks to Kimi.

## Research Paper

The scientific-style project paper documents A6.1's architecture, experimental
history, negative results, accuracy--token trade-off, paired analysis, runtime
reliability, and threats to validity:

- [Compiled paper](paper/main.pdf)
- [LaTeX entry point](paper/main.tex)
- [Build and evidence guide](paper/README.md)
- [Experiment registry](paper/data/experiment_registry.csv)

The paper is a project research artifact, not a peer-reviewed publication. The
92.97% A6.1 result is a 128-task local sealed evaluation and is not presented as
an official competition score.

Project citation:

```bibtex
@misc{breikin2026tokentriage,
  title={TokenTriage: Accuracy- and Token-Aware Multi-Model Routing for Resource-Constrained Structured Task Solving},
  author={Breikin, Mikhail},
  year={2026},
  howpublished={GitHub repository}
}
```

The TASK-047 research branch selects `HYBRID_P0_GATE_V1`: keep the existing
proof-backed deterministic whitelist, use MiniMax M3 for general/uncertain
prompts and Kimi K2P7 Code for prompt-classified code, and give both models the
minimal instruction `Solve the task exactly as requested.` One 220-token
primary call is used per unresolved task; no generative local model is bundled.

On a new 96-task seal generated only after finalist freeze, the candidate scored
86/96 versus 72/96 for immutable `CONTROL_MM_KIMI_V1`, with 21
wrong-to-correct and seven correct-to-wrong changes. It used 19,220 provider
tokens, or about 3,804 per 19-task aggregate mix. Representative mixes ranged
from 1,854 to 4,584 tokens, so this is a competitive gate-optimized candidate,
not a uniform <=4,000 guarantee or hidden leaderboard claim.

## Track 1 actual-model release candidate (immutable control)

The immutable b43833c control treats runtime `ALLOWED_MODELS` as the
authorization source of truth. It preserves supplied IDs and applies only two
competition-proxy compatibility pairs proven by direct probes:
`minimax-m3` ↔ `accounts/fireworks/models/minimax-m3` and
`kimi-k2p7-code` ↔ `accounts/fireworks/models/kimi-k2p7-code`.

The frozen winner uses a prompt-only classifier, proof-backed deterministic
literal handling, MiniMax M3 P0 for general or uncertain work, and Kimi K2P7
Code P3 for prompts classified as code. It makes one remote call per unresolved
task, uses a 512-token cap, and keeps public output to `task_id` plus `answer`.
On the fresh 136-task sealed set it scored 119/136 versus 113/136 for the best
single-model control, with eight wrong-to-correct and two correct-to-wrong
changes. This is local sealed evidence, not a hidden leaderboard claim.

All three documented Gemma 4 variants returned sanitized HTTP 404 responses in
both short and full forms through the configured competition proxy, so the
Gemma candidate is recorded as `GEMMA_RUNTIME_BLOCKED` rather than simulated.
The older V3/M9/C0 sections below are retained as historical experiment context;
they are not the active production policy.

## V3 accuracy-single baseline

The production image enables `ACCURACY_MODE=true`. This is intentionally not the
legacy local-first cascade: it disables local GGUF/Gemma execution, accepts only
a formal deterministic whitelist, then uses one ranked model from
`ALLOWED_MODELS`. A response is parsed conservatively and must pass an
answer-contract validator before it is returned or cached. There is at most one
retry for transient, truncated, or invalid-format output. Set
`DIAGNOSTICS_PATH=/output/diagnostics.jsonl` for sanitized diagnostics; public
`results.json` still contains only `task_id` and `answer`.

License: MIT. See `LICENSE`.

## Emergency multi-model accuracy candidate

The current local candidate discovers Fireworks models through the provider,
records endpoint-confirmed capabilities in `configs/fireworks_model_registry.json`,
and intersects that registry with runtime-injected `ALLOWED_MODELS`. It never
treats endpoint visibility as production authorization.

The selected prompt-only route uses proof-backed quantity, isolated Python
output, and explicit-JSON solvers; GLM 5.1 handles unresolved logic when
allowed; Kimi K2P6 is the default remote; and DeepSeek V4 Pro is used only for
an objectively invalid constrained summary. Generic repair is disabled because
it can rewrite externally correct NER/code answers. Missing alternates safely
degrade to the authorized default.

The final container assembly reached 77/77 on the consumed corrected diagnostic
with 53 calls and 6,143 provider tokens.
On a newly generated 64-task, eight-domain synthetic stress suite, the frozen
first pass was 55/64 and the labeled post-stress regression was 61/64 with 46
calls and 4,756 provider tokens. Neither suite predicts the hidden score.

The authenticated endpoint listed DeepSeek V4 Pro, GLM 5.1/5.2, GPT-OSS 120B,
Kimi K2P5/K2P6, and FLUX. It listed no Gemma model; three public Gemma candidate
IDs returned HTTP 404. The ignored local `.env` is participant state, not
official allowlist evidence.

## C0 output-safe candidate

This branch packages a separate direct accuracy probe on the durable output
runtime. The image defaults to `remote_all` and makes exactly one generic Kimi
request per task with `strict_final`, `contract_native`, no reasoning, and
temperature zero. Category prompts, semantic NER, deterministic/local model
paths, retries, repair, committees, adjudication, adaptive resampling, and cache
reuse are disabled. The submission UI needs only the official Fireworks
credentials/base URL/model allowlist variables; no custom feature flag is
required. See `reports/C0_OUTPUT_SAFE_CONFIG.md`.

The current corrected-77 reproduction reached 68/77 (88.31%) with 77 calls and
8,245 provider tokens in 82.99 seconds. This is a frozen stress-suite result,
not a hidden leaderboard claim. The historical direct control was 70/77.

## Local architecture lab candidate

The isolated local-architecture lab adds one proof-backed quantity whitelist
before the C0 fallback. It recognizes six fully consumed quantity grammars and
otherwise abstains. On the oracle-free corrected-77 control, four local answers
were accepted and all four were strictly correct; the integrated route reached
69/77 with 73 Fireworks calls, 7,859 provider tokens, and 61.13 seconds. This is
a consumed stress/control result, not hidden leaderboard evidence.

Compact local models were also benchmarked as classifiers, tool callers,
formalizers, extractors, and direct answerers. Granite 4.0 1B was the strongest
typed component but did not meet the semantic acceptance gate, so no GGUF is
bundled in the candidate image.

The local safe-token image bakes `RUN_MODE=router` and `ACCURACY_MODE=true`;
the official runner still supplies only its normal Fireworks environment.

## Emergency accuracy candidate

The emergency branch keeps the output-safe local-safe-token route and adds two
proof-backed capabilities for official prompt-only input: a seven-grammar exact
quantity whitelist and an isolated, AST-allowlisted Python-output executor. It
also corrects prompt-only classification for quantitative word problems, Python
print questions, and common relation-logic wording. Imports, filesystem/network
access, dynamic evaluation, private attributes, classes, and unbounded loops
abstain before a child process starts.

On the consumed corrected-77 diagnostic, with runtime rows stripped to only
`task_id` and `prompt`, the candidate reached 76/77 with 62 Kimi calls and 6,816
provider tokens. The matched no-reasoning direct control was 68/77 with 77 calls
and 8,198 tokens; global reasoning was 67/77 with 48,463 tokens and ten
truncations. These are stress-suite results, not hidden-score predictions.

The earlier one-model `.env` observation is participant-created local state,
not proof of the organizer evaluator's allowlist. The authenticated endpoint
catalog exposes several chat models but no Gemma, so no Gemma prize candidate
is claimed.

## N0 specialist-prompt candidate

`ENABLE_CATEGORY_PROMPTS=true` enables the first staged N8 experiment. It
classifies prompt text into one of the eight public semantic categories and adds
a short category-native Kimi instruction. Labels in the input are not required;
ambiguous prompts retain the generic Kimi prompt, and formatting/JSON remains an
answer contract rather than a semantic category. The prompt profile is versioned
in cache identity and recorded only in diagnostics.

This feature is disabled by default. The authorized 44-task frozen paired
Kimi evaluation recorded 36/44 strict-correct for both generic and N0, for a
net gain of zero; `N0_GATE_FAILED`. It therefore must not replace the V3
baseline. See `reports/N0_SPECIALIST_AB_EVALUATION.md`.

## Semantic NER source-span candidate

`ENABLE_SEMANTIC_NER=true` enables an independent, standard-library-only NER
tool. It only accepts a local answer for explicit source-delimited extraction
requests whose emails, URLs, phone numbers, dates, times, money, or percentages
can be completely reconstructed and verified in source order. Unsupported
semantic types and ambiguous requests remain generic remote fallbacks. The
feature is disabled by default because no new authorized paired Kimi or sealed
evaluation has occurred. See `reports/SEMANTIC_NER_SOURCE_SPANS_IMPLEMENTATION.md`.

## Problem

Remote LLM calls are powerful, but they can be unnecessary, slow, and costly for structured tasks such as arithmetic, formatting, entity extraction, sentiment labels, and small schema-bound outputs. A benchmark runner that sends every task to a remote model can spend tokens on work that local deterministic modules can already solve safely.

## Solution

TokenTriage adds a routing layer in front of remote inference:

```text
user task
  -> IO normalization
  -> feature extraction and task classification
  -> risk assessment
  -> route policy
  -> exact cache, deterministic solver, optional local GGUF, Gemma judge, or Fireworks fallback
  -> final answer
```

The intended default is local-first:

1. Normalize the task and infer task type.
2. Check the exact cache.
3. Try deterministic local solvers when the task is structured and verifiable.
4. Assess prompt risk (`safe`, `medium`, or `high`) using task type, prompt features, and solver coverage.
5. Verify candidate answers with task-type-specific checks.
6. Escalate to Fireworks when local confidence is too low, no safe local answer exists, or a high-risk task should not rely on a weak local guess.

## Modes

`router` is the normal local-first cascade. It uses cache and deterministic solvers first, then falls back to Fireworks when remote inference is enabled and needed.

```bash
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --mode router
```

`local_only` disables Fireworks and is useful for zero-remote-token development checks.

```bash
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --mode local_only
```

`remote_all` sends every task directly to Fireworks through the centralized provider. This is a cost and quality baseline for comparison with the router, not a token-saving mode.

```bash
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode remote_all
```

## Router Strategy

`ROUTER_STRATEGY=accuracy_first` is the default submission strategy. It keeps safe deterministic tasks local, defers uncertain high-risk local candidates until after remote fallback is attempted, and uses the best local fallback only when remote is unavailable or disabled.

`ROUTER_STRATEGY=token_first` is available for more aggressive local fallback experiments. It can save remote tokens, but it is not the recommended default while the hidden accuracy gate is unknown.

## Local Model Benchmarking

The repository includes a validator-based local model benchmark at
`benchmarks/local_model_benchmark_tasks.json`. It has 121 tasks across arithmetic,
word problems, logic, factual QA, sentiment, NER, summarization, code debugging,
code generation, formatting/JSON, and unknown/mixed prompts.

Run deterministic-only calibration:

```bash
python scripts/benchmark_model_strategies.py \
  --tasks benchmarks/local_model_benchmark_tasks.json \
  --strategy deterministic_only \
  --output output/bench_deterministic_only.json
```

Run the known local Phi benchmark after placing the model under `models/`:

```bash
python scripts/benchmark_model_strategies.py \
  --tasks benchmarks/local_model_benchmark_tasks.json \
  --strategy phi_one_shot \
  --model-path models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
  --output output/bench_phi_one_shot.json \
  --n-ctx 2048 \
  --threads 2 \
  --max-tokens 96 \
  --timeout-s 18
```

For longer runs, add `--limit`, `--category`, `--progress-every`, `--verbose`,
or `--no-continue-on-error` to keep the terminal responsive while you are
tuning a GGUF model. The runner also accepts `--stop-sequence` overrides, and
the local prompt is intentionally answer-only with postprocessing for numeric,
JSON, code, and label outputs.

The hard benchmark suite lives in `benchmarks/hard_model_benchmark_tasks.json`
with deterministic `16` and `32` task subsets for fast smoke checks. A multi-model
quick wrapper is available at `scripts/run_local_model_quick_suite.sh`; it checks
Qwen 1.5B, Qwen 3B, and Phi model paths, skips missing files, and can include
SmolLM2 with `INCLUDE_SMOLLM2=1`. `scripts/summarize_benchmark_results.py` can
compare multiple benchmark outputs side by side.

TASK-025 calibration selected Phi-3.5 Mini `phi_one_shot` as the preliminary
local GGUF candidate: it reached 21/32 on the hard-32 subset with 100% valid
selected outputs and lower p95 latency than Phi self-consistency. This is a local
stress-benchmark signal, not a hidden leaderboard claim.

See `docs/LOCAL_MODEL_BENCHMARKING.md` and `docs/LOCAL_LLM_CANDIDATES.md`.

## Official Output Contract

Public output JSON contains only `task_id` and `answer` unless debug/report outputs are explicitly requested:

```json
[
  {"task_id": "t1", "answer": "4"}
]
```

Debug metadata is opt-in with `--debug` or `INCLUDE_DEBUG_METADATA=true`. Eval diagnostics are written to separate requested files such as metrics JSON, decision JSONL, failure reports, and calibration reports.

### Output resilience

The production runner writes an ordered fallback `results.json` immediately
after validating the official input list, before router construction or network
access. It then atomically checkpoints the complete list after every task. A
provider error, parser/verifier/local-tool exception, global deadline, forced
termination, or OOM after initialization therefore leaves the latest valid JSON
checkpoint instead of waiting for a single end-of-batch write.

Production input must be a top-level JSON list whose rows have non-empty
`task_id` values and prompts. Duplicate IDs are retained in input order so the
runner never collapses or remaps evaluator rows. Invalid JSON, wrapper objects,
and missing IDs exit with code 2 and do not create corrupted output. Output
filesystem failures exit with code 3; unexpected top-level runtime failures exit
with code 1 while preserving the last completed atomic checkpoint.

Default runtime bounds are 5 seconds to connect, 45 seconds for provider reads,
110 seconds per task, and 570 seconds globally with a 30-second finalization
reserve. Override them only with evaluator limits in mind.

## Fireworks Setup

Create a local `.env` if needed, but do not commit it.

```bash
cp .env.example .env
```

Variables for credentialed Fireworks runs:

| Variable | Example |
|---|---|
| `FIREWORKS_API_KEY` | Set in local environment or runner secret. |
| `FIREWORKS_BASE_URL` | `https://api.fireworks.ai/inference/v1` |
| `ALLOWED_MODELS` | Authoritative runtime model list. Plain, comma/space/newline-separated, JSON-array, Python-list, and quoted-scalar representations are normalized without adding authorization. |
| `FIREWORKS_MODEL` | Optional explicit override. If `ALLOWED_MODELS` is set, the override must be one of those models. |
| `FIREWORKS_MAX_TOKENS_*` | Per-category completion caps; V3 defaults use the measured A1 Kimi budget profile. |
| `FIREWORKS_PROMPT_STYLE` | `ultimate_p0` in the TASK-047 candidate; applies the frozen minimal P0 instruction to both model families. |
| `FIREWORKS_RESPONSE_MODE` | `plain_text` in the release candidate. |
| `FIREWORKS_REASONING_MODE` | `none` in the release candidate. |
| `ENABLE_CATEGORY_PROMPTS` | `false` by default; enables the opt-in, versioned N0 eight-domain specialist prompts for paired validation. |
| `ENABLE_SEMANTIC_NER` | `false` by default; enables the opt-in exact source-span semantic NER bypass/verifier. |
| `ENABLE_LOCAL_GGUF` | `0` by default; set `1` only for a tested local-model image. |
| `LOCAL_MODEL_PATH` | Path to the one selected GGUF when local model use is enabled. |
| `LOCAL_MODEL_POLICY` | `disabled` |
| `LOCAL_POLICY_CONFIG` | `configs/local_model_policy.example.json` |
| `LOCAL_GGUF_STOP_SEQUENCES` | Optional JSON array or delimiter-separated list. |

For final scoring, no hardcoded model is required. If `FIREWORKS_MODEL` is empty
and `ALLOWED_MODELS` is set, TokenTriage picks a task-appropriate allowed model:
Kimi/code-reasoning style names for math, logic, and code tasks when present;
Minimax/Gemma style names for factual, summarization, sentiment, and NER when
present; otherwise the first allowed model. If remote env vars are absent, the
router still runs locally and returns controlled unavailable results for tasks
that need remote fallback. Local-only and zero-Fireworks development remain
valid.

The selected V3 Kimi completion caps are `256` (simple), `1024` (default and
reasoning), `1536` (code), and `512` (structured and summarization). They came
from the A1 hard-suite run; see `reports/V3_KIMI_TRUNCATION_EXPERIMENT.md` for
its limitations and interrupted comparison variants.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

Run the router locally:

```bash
.venv/bin/python -m tokentriage.eval.run_eval \
  --input examples/tasks_extended.json \
  --mode router \
  --metrics-output output/router_final_metrics.json \
  --decision-log-output output/router_final_decisions.jsonl \
  --failure-report-output output/router_final_failures.json \
  --calibration-output output/router_final_calibration.json
```

Run the Fireworks `remote_all` baseline when credentials are available:

```bash
.venv/bin/python -m tokentriage.eval.run_eval \
  --input examples/tasks.json \
  --mode remote_all \
  --metrics-output output/remote_all_real_metrics.json \
  --decision-log-output output/remote_all_real_decisions.jsonl \
  --failure-report-output output/remote_all_real_failures.json \
  --calibration-output output/remote_all_real_calibration.json
```

Run the hidden-eval-style local calibration fixture without spending Fireworks credits:

```bash
FIREWORKS_API_KEY= FIREWORKS_BASE_URL= ALLOWED_MODELS= FIREWORKS_MODEL= \
.venv/bin/python -m tokentriage.eval.run_eval \
  --input examples/tasks_hidden_style.json \
  --mode router \
  --allow-remote \
  --metrics-output output/router_hidden_style_remote_dry_metrics.json \
  --decision-log-output output/router_hidden_style_remote_dry_decisions.jsonl \
  --failure-report-output output/router_hidden_style_remote_dry_failures.json \
  --calibration-output output/router_hidden_style_remote_dry_calibration.json
```

Generate a public submission-shaped output file from the extended fixture:

```bash
.venv/bin/python -m tokentriage.main \
  --input examples/tasks_extended.json \
  --output output/submission_router_extended.json \
  --mode router
```

## Results

These are local fixture results, not hidden leaderboard results. Official accuracy must be measured by the platform evaluator.

| Dataset | Mode | Accuracy | Remote calls | Notes |
|---|---|---:|---:|---|
| `examples/tasks.json` | `router` / `local_only` | 6/6 = 100.00% | 0 | Small synthetic fixture, all tasks locally solvable after TASK-006. |
| `examples/tasks_extended.json` | `router` | 45/46 = 97.83% | 0 successful calls | Extended synthetic fixture; one unknown/mixed task remained unresolved when remote inference was unavailable. |
| `examples/tasks_hidden_style.json` | `router --allow-remote` with blank Fireworks env | 21/36 = 58.33% | 0 successful calls | Hidden-style calibration fixture; 15 tasks intentionally selected the remote path and returned controlled unavailable results without credentials. |
| `examples/tasks.json` | `remote_all` with Fireworks | 1/6 = 16.67% | 6 | Real baseline with `accounts/fireworks/models/kimi-k2p6`; provider-reported total tokens: 1115. |

The `remote_all` exact-match score should be interpreted carefully. The low local exact-match accuracy in this small fixture is largely an output-contract and formatting mismatch signal, not proof that the remote model is weak. The router's result shows that structured tasks can often avoid unnecessary remote inference when local deterministic answers are safe and verifiable.

Correct positioning:

> On our synthetic/extended fixture suite, the router solved 45/46 tasks with deterministic local modules and did not need remote inference for locally solvable tasks.

TokenTriage is not claiming that deterministic solvers are generally stronger than LLMs. The project demonstrates that routing can avoid unnecessary remote inference for structured tasks while preserving accuracy on the provided fixture suite.

## Repository Artifacts

Eval runs can produce:

- aggregate metrics JSON with accuracy, routes, and token counters;
- risk breakdowns, including high-risk task success;
- route decision JSONL records with solver, route, model, and token usage fields;
- failure analysis JSON with incorrect and unavailable task IDs;
- calibration JSON with task-type and route-level summaries;
- public result JSON with only `task_id` and `answer`.

The `output/` directory is ignored by git. Generated eval artifacts and submission-shaped JSON files should be regenerated from commands instead of committed unless the competition explicitly asks for them.

## Docker

Final harness behavior:

- the container reads `/input/tasks.json` on startup;
- the container writes `/output/results.json`;
- the output schema is exactly a JSON array of `{"task_id": "...", "answer": "..."}` objects by default;
- success exits with code 0;
- no `.env` file is required in the submitted image;
- Fireworks credentials and model lists are read only from environment variables;
- local-only / zero-Fireworks-call operation remains valid when credentials are absent.

```bash
docker build -t tokentriage-agent .
mkdir -p output
docker run --rm \
  -v "$PWD/examples:/input:ro" \
  -v "$PWD/output:/output" \
  tokentriage-agent
```

By default, the container reads `/input/tasks.json` and writes `/output/results.json`.

To run with Fireworks in an environment that provides credentials:

```bash
docker run --rm \
  -v "$PWD/examples:/input:ro" \
  -v "$PWD/output:/output" \
  -e FIREWORKS_API_KEY \
  -e FIREWORKS_BASE_URL \
  -e ALLOWED_MODELS \
  -e ROUTER_STRATEGY=accuracy_first \
  tokentriage-agent
```

## Capability Coverage

The repository includes local/router coverage for the eight Track 1 categories:

1. factual knowledge;
2. math reasoning;
3. sentiment classification;
4. summarization;
5. named entity recognition;
6. code debugging;
7. logical reasoning;
8. code generation.

`examples/tasks_hidden_style.json` adds a broader synthetic calibration set with
36 tasks across those categories plus unknown/mixed prompts. It is designed to
exercise risk-aware routing, not to estimate hidden leaderboard performance.

## Local LLM Extension Point

The default Docker image does not bundle local model weights. Optional GGUF
inference is available behind explicit opt-in env and a guarded policy loader:

```bash
ENABLE_LOCAL_GGUF=1
LOCAL_MODEL_PROVIDER=gguf
LOCAL_MODEL_PATH=models/Phi-3.5-mini-instruct-Q4_K_M.gguf
LOCAL_MODEL_POLICY=phi_strong
LOCAL_POLICY_CONFIG=configs/local_model_policy.example.json
```

Supported policies are `disabled`, `phi_strong`, `qwen3_balanced`,
`qwen15_fast`, and `auto`. Defaults are `LOCAL_GGUF_N_CTX=1024`,
`LOCAL_GGUF_THREADS=2`, `LOCAL_GGUF_MAX_TOKENS=64`,
`LOCAL_GGUF_TIMEOUT_S=20`, and
`LOCAL_GGUF_TEMPERATURE=0`. Tests and Docker builds do not download weights and
do not require `llama-cpp-python`.

The normal Docker image is still no-model. To build a v2 local-model candidate
with exactly one GGUF:

```bash
SELECTED_LOCAL_MODEL_PATH=models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
IMAGE_TAG=futurecontingents/tokentriage-agent:v2-localmodel \
scripts/build_local_model_image.sh
```

Do not commit model weights or generated `output/` artifacts. Local benchmark
results are proxy evidence, not hidden leaderboard claims.

Gemma-via-Fireworks is used as an optional judge/repair/arbitration layer for
uncertain medium-risk local answers. It uses only Gemma model IDs present in
`ALLOWED_MODELS`; if unavailable or malformed, the router skips it and falls back
safely.

## Development Workflow

Before meaningful code or behavior changes, read:

1. `AGENTS.md`
2. `docs/PROJECT_BRIEF.md`
3. `docs/ARCHITECTURE.md`
4. `docs/TASKS.md`
5. `docs/DECISIONS.md`
6. `docs/EVAL_REPORT.md`

Useful commands:

```bash
make test
make lint
make eval
.venv/bin/python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
```

## Submission Notes

The hidden leaderboard is the authoritative measurement. Local fixtures are useful for regression testing and route calibration, but they should not be presented as hidden benchmark performance.

Useful submission docs:

- `docs/SUBMISSION.md`
- `docs/SUBMISSION_CHECKLIST.md`
- `docs/SUBMISSION_SECURITY_WORKFLOW.md`
- `docs/DOCKER_V2_LOCAL_MODEL_IMAGE.md`

Use explicit release tags:

```bash
git tag submission-v2
docker tag tokentriage-agent:test futurecontingents/tokentriage-agent:v2
docker push futurecontingents/tokentriage-agent:v2
```

For lablab, update the GitHub repository URL, exact Docker image tag, title,
short description, long description, video, cover image, pitch deck, license,
and any post-score notes with accuracy and token count.
