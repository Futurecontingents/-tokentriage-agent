# Runbook

## Track 1 actual-model release candidate

The organizer's runtime `ALLOWED_MODELS` is the authorization source of truth.
Leave `FIREWORKS_MODEL` empty to allow the measured prompt-only route. The
release uses MiniMax M3 for general/uncertain prompts and Kimi K2P7 Code for
prompts classified as code. If only one family is supplied, every unresolved
task safely falls back to that exact authorized model.

```bash
docker build --platform linux/amd64 --provenance=false --sbom=false \
  -t tokentriage-agent:track1-actual-models-local .
docker run --rm --platform linux/amd64 --memory=4g --cpus=2 \
  -v "$PWD/input:/input:ro" -v "$PWD/output:/output" \
  -e FIREWORKS_API_KEY -e FIREWORKS_BASE_URL -e ALLOWED_MODELS \
  -e FIREWORKS_MODEL= \
  tokentriage-agent:track1-actual-models-local
```

Supported allowlist encodings include scalar, quoted scalar,
comma/space/newline lists, JSON arrays, and Python string lists. Supplied IDs
are not prefixed or aliased except for the two directly proven MiniMax/Kimi
short/full compatibility pairs. All Gemma probes returned HTTP 404, so a
Gemma-only run is expected to preserve valid fallback output and report model
unavailability rather than invent another model.

The baked winner profile is:

```text
RUN_MODE=router
ACCURACY_MODE=true
MAX_REMOTE_ATTEMPTS=1
FIREWORKS_PROMPT_STYLE=track1_actual
FIREWORKS_RESPONSE_MODE=plain_text
FIREWORKS_REASONING_MODE=none
FIREWORKS_MAX_TOKENS_*=512
REMOTE_CONNECT_TIMEOUT_S=5
REMOTE_READ_TIMEOUT_S=25
GLOBAL_DEADLINE_S=570
FINALIZATION_RESERVE_S=30
```

The sections below describe historical candidates and experiments. Do not copy
their old model IDs, prompt profiles, or secondary-repair settings into the
actual-model release.

## Emergency accuracy image

The local emergency image keeps its baked one-call Kimi profile and requires
only the official Fireworks variables. Do not pass benchmark category labels.

```bash
docker build --platform linux/amd64 --provenance=false --sbom=false \
  -t tokentriage-agent:emergency-accuracy-local .
docker run --rm --platform linux/amd64 --memory=4g --cpus=2 \
  -v "$PWD/input:/input:ro" -v "$PWD/output:/output" \
  -e FIREWORKS_API_KEY -e FIREWORKS_BASE_URL -e ALLOWED_MODELS \
  tokentriage-agent:emergency-accuracy-local
```

The Python-output exact path starts a separate `python -I -S` child. A missing
child interpreter, unsafe AST, nonzero exit, stderr, timeout, or oversized output
causes abstention and normal Kimi fallback; it must never crash the batch.

Gemma is not available on the currently authenticated endpoint. Do not hardcode
public Gemma model IDs or claim the partner-prize candidate. Refresh instructions
are in `reports/GEMMA_RELEASE_HANDOFF.md`.

## C0 output-safe image

The C0 candidate bakes its non-secret behavior controls. A production run should
pass only `FIREWORKS_API_KEY`, `FIREWORKS_BASE_URL`, `ALLOWED_MODELS`, and the
optional official `FIREWORKS_MODEL`; do not add category, semantic, retry, local
model, or reasoning overrides. The image reads `/input/tasks.json`, checkpoints
`/output/results.json` before and after remote work, and emits only `task_id` and
`answer` by default. See `reports/C0_OUTPUT_SAFE_CONFIG.md` for the audited
effective profile.

## Output-safe runtime contract

The production module validates `/input/tasks.json`, creates ordered fallback
rows, and atomically writes `/output/results.json` before constructing the router
or making a provider call. It checkpoints after every task. Public rows contain
only `task_id` and `answer`; typed JSON answers are preserved. Diagnostics are
optional and never required for startup.

Exit codes:

- `0`: valid input was processed and a final checkpoint was written, including
  controlled provider/task fallbacks;
- `1`: unexpected top-level runtime failure; the last completed checkpoint is
  preserved;
- `2`: invalid or unreadable input; no result is fabricated;
- `3`: output directory or atomic replacement failure, reported as an output
  error rather than a provider failure.

Production input is stricter than legacy local fixture loading: it must be a
top-level list, each row must have a non-empty `task_id`, and each row must
contain a prompt. Duplicate IDs are preserved in input order; the runtime never
uses an ID-keyed dictionary to construct output. `[]` is valid and writes `[]`.

`ALLOWED_MODELS` may be a plain/quoted scalar, comma/space/newline-separated
list, JSON array, or Python-style string list. Normalization preserves exact
authorization values and removes only clearly non-chat IDs. Optional registry
records are capability evidence and never narrow the runtime list. Set
`DIAGNOSTICS_PATH` only when aggregate, prompt-free runtime telemetry is desired.

Runtime bounds default to:

```text
REMOTE_CONNECT_TIMEOUT_S=5
REMOTE_READ_TIMEOUT_S=25
TASK_DEADLINE_S=110
GLOBAL_DEADLINE_S=570
FINALIZATION_RESERVE_S=30
MAX_REMOTE_ATTEMPTS=1
```

The work deadline is the global deadline minus the reserve. A new provider call
is skipped unless the complete connect-plus-read budget remains. Do not set the
global value to the evaluator's full kill limit; retain at least 30 seconds for
checkpointing and clean exit.

The minimal production image uses
`ENTRYPOINT ["python", "-m", "tokentriage.main"]`. It includes the runtime
package and Python dependency manifest only: benchmarks, expected answers,
reports, docs, scripts, tests, caches, `.env`, and Git metadata are excluded.

## V3 accuracy-single image

The primary image uses `ACCURACY_MODE=true`, `STRICT_ALLOWED_MODELS=true`,
`MAX_REMOTE_ATTEMPTS=2`, and `LOCAL_MODEL_ROLE=disabled`. A router eval respects
`ALLOW_REMOTE` from the environment; use `--allow-remote` to explicitly require
configured Fireworks and fail fast if credentials/model configuration are absent.
`remote_all` also fails fast when Fireworks is unavailable. Use `--no-remote` or
`local_only` for a deliberate Fireworks-disabled run.

The selected Kimi A1 completion profile is `256` simple, `1024`
default/reasoning, `1536` code, and `512` structured/summarization. Keep
`FIREWORKS_PROMPT_STYLE=baseline`, `FIREWORKS_RESPONSE_MODE=contract_native`, and
`FIREWORKS_REASONING_MODE=default` unless running a separately recorded direct
provider experiment.

## N0 paired specialist validation

N0 is implemented but disabled by default. Use a frozen external validation set
that contains evaluator-only expected answers and is not imported by production
code. Run the generic and specialist variants against the same file with cache
disabled. These commands make live Fireworks calls and therefore require
separate user authorization before execution.

```bash
export N0_VALIDATION_PATH=/absolute/path/to/frozen-n0-validation.json

ACCURACY_MODE=true DISABLE_CACHE=true \
ENABLE_CATEGORY_PROMPTS=false \
ALLOWED_MODELS=accounts/fireworks/models/kimi-k2p6 \
FIREWORKS_MODEL=accounts/fireworks/models/kimi-k2p6 \
FIREWORKS_PROMPT_STYLE=baseline \
FIREWORKS_RESPONSE_MODE=contract_native \
FIREWORKS_REASONING_MODE=default \
python -m tokentriage.eval.run_eval \
  --input "$N0_VALIDATION_PATH" --mode remote_all \
  --metrics-output output/n0/generic-metrics.json \
  --decision-log-output output/n0/generic-decisions.jsonl \
  --failure-report-output output/n0/generic-failures.json \
  --calibration-output output/n0/generic-calibration.json

ACCURACY_MODE=true DISABLE_CACHE=true \
ENABLE_CATEGORY_PROMPTS=true \
ALLOWED_MODELS=accounts/fireworks/models/kimi-k2p6 \
FIREWORKS_MODEL=accounts/fireworks/models/kimi-k2p6 \
FIREWORKS_PROMPT_STYLE=baseline \
FIREWORKS_RESPONSE_MODE=contract_native \
FIREWORKS_REASONING_MODE=default \
python -m tokentriage.eval.run_eval \
  --input "$N0_VALIDATION_PATH" --mode remote_all \
  --metrics-output output/n0/specialist-metrics.json \
  --decision-log-output output/n0/specialist-decisions.jsonl \
  --failure-report-output output/n0/specialist-failures.json \
  --calibration-output output/n0/specialist-calibration.json
```

Evaluate the promotion gate from the two failure reports:

```bash
python - <<'PY'
import json
from pathlib import Path

generic = json.loads(Path("output/n0/generic-failures.json").read_text())
specialist = json.loads(Path("output/n0/specialist-failures.json").read_text())
generic_wrong = set(generic["incorrect_task_ids"])
specialist_wrong = set(specialist["incorrect_task_ids"])
wrong_to_correct = sorted(generic_wrong - specialist_wrong)
correct_to_wrong = sorted(specialist_wrong - generic_wrong)
categories = set(generic["task_type_breakdown"]) | set(specialist["task_type_breakdown"])
category_delta = {
    category: specialist["task_type_breakdown"].get(category, {}).get("correct", 0)
    - generic["task_type_breakdown"].get(category, {}).get("correct", 0)
    for category in sorted(categories)
}
net_gain = len(wrong_to_correct) - len(correct_to_wrong)
print(json.dumps({
    "wrong_to_correct": wrong_to_correct,
    "correct_to_wrong": correct_to_wrong,
    "category_correct_delta": category_delta,
    "net_gain": net_gain,
}, indent=2))
if net_gain < 2 or any(delta < 0 for delta in category_delta.values()):
    raise SystemExit("N0 promotion gate failed")
PY
```

Passing this mechanical check is necessary but not sufficient: inspect the
sanitized decisions and confirm that no gain comes from leakage, malformed
contracts, or duplicated template families before enabling N0 by default.

## Semantic NER source-span offline evaluation

The exact semantic NER component is disabled unless `ENABLE_SEMANTIC_NER=true`.
Run its evaluator offline; expected answers remain in evaluator-only fixture
records and are never supplied to the production router:

```bash
.venv/bin/python scripts/evaluate_semantic_ner.py \
  --input benchmarks/semantic_ner/development.json \
  --output output/semantic_ner/development.json
.venv/bin/python scripts/evaluate_semantic_ner.py \
  --input benchmarks/semantic_ner/validation.json \
  --output output/semantic_ner/validation.json
```

Do not run a credentialed paired test from these visible fixtures. An
independent owner must create and keep the sealed final outside the workspace,
following `benchmarks/semantic_ner/SEALED_FINAL_OWNER_TEMPLATE.md`, then provide
only aggregate results for a separately authorized A/B decision.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

## Run example

```bash
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
cat /tmp/results.json
```

## Track 1 IO contract

The official harness reads a JSON array from `/input/tasks.json`:

```json
[
  {"task_id": "t1", "prompt": "Summarise this in one sentence: ..."}
]
```

TokenTriage writes a JSON array to `/output/results.json`:

```json
[
  {"task_id": "t1", "answer": "..."}
]
```

Local fixtures may still use wrapper objects such as `{ "tasks": [...] }` and legacy
identifier keys such as `id`, but `task_id` wins when present and all public results
emit `task_id`.

## Run eval

```bash
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode local_only
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode remote_all
```

With metrics and decision logs:

```bash
python -m tokentriage.eval.run_eval \
  --input examples/tasks.json \
  --mode router \
  --metrics-output output/router_metrics.json \
  --decision-log-output output/router_decisions.jsonl \
  --failure-report-output output/router_failures.json \
  --calibration-output output/router_calibration.json

python -m tokentriage.eval.run_eval \
  --input examples/tasks.json \
  --mode local_only \
  --metrics-output output/local_only_metrics.json \
  --decision-log-output output/local_only_decisions.jsonl \
  --failure-report-output output/local_only_failures.json \
  --calibration-output output/local_only_calibration.json

python -m tokentriage.eval.run_eval \
  --input examples/tasks.json \
  --mode remote_all \
  --metrics-output output/remote_all_metrics.json \
  --decision-log-output output/remote_all_decisions.jsonl \
  --failure-report-output output/remote_all_failures.json \
  --calibration-output output/remote_all_calibration.json
```

Extended synthetic fixture eval:

```bash
python -m tokentriage.eval.run_eval \
  --input examples/tasks_extended.json \
  --mode router \
  --metrics-output output/router_extended_metrics.json \
  --decision-log-output output/router_extended_decisions.jsonl \
  --failure-report-output output/router_extended_failures.json \
  --calibration-output output/router_extended_calibration.json

python -m tokentriage.eval.run_eval \
  --input examples/tasks_extended.json \
  --mode local_only \
  --metrics-output output/local_only_extended_metrics.json \
  --decision-log-output output/local_only_extended_decisions.jsonl \
  --failure-report-output output/local_only_extended_failures.json \
  --calibration-output output/local_only_extended_calibration.json

python -m tokentriage.eval.run_eval \
  --input examples/tasks_extended.json \
  --mode remote_all \
  --metrics-output output/remote_all_extended_metrics.json \
  --decision-log-output output/remote_all_extended_decisions.jsonl \
  --failure-report-output output/remote_all_extended_failures.json \
  --calibration-output output/remote_all_extended_calibration.json
```

For local dry-runs that must not call Fireworks, blank provider env vars for the
command:

```bash
FIREWORKS_API_KEY= FIREWORKS_BASE_URL= ALLOWED_MODELS= FIREWORKS_MODEL= \
python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode remote_all
```

Modes:

- `router`: default local-first cascade with Fireworks fallback only when needed.
- `local_only`: deterministic/local tiers only; never calls Fireworks.
- `remote_all`: sends every task directly to Fireworks for the cost/quality upper-bound baseline.

Router strategy:

- `ROUTER_STRATEGY=accuracy_first`: default submission strategy; high-risk tasks
  prefer Fireworks after local verification fails or when a deterministic answer
  is not trusted enough to accept before remote fallback.
- `ROUTER_STRATEGY=token_first`: experimental mode that keeps local fallbacks
  more aggressively to save tokens.

Without `FIREWORKS_API_KEY`, `FIREWORKS_BASE_URL`, and `ALLOWED_MODELS` or
`FIREWORKS_MODEL`, `remote_all` returns `remote_unavailable` dry-run results and
does not call the network. Do not treat those dry-run metrics as a real remote baseline.
Dry-run records keep `remote_total_tokens=0` while still recording estimated input
tokens for comparison.

Credentialed Fireworks baseline:

```bash
python -m tokentriage.eval.run_eval \
  --input examples/tasks.json \
  --mode remote_all \
  --metrics-output output/remote_all_real_metrics.json \
  --decision-log-output output/remote_all_real_decisions.jsonl \
  --failure-report-output output/remote_all_real_failures.json \
  --calibration-output output/remote_all_real_calibration.json
```

Before running it, confirm only presence, never values:

```bash
python - <<'PY'
import os
from tokentriage.config import Settings
from tokentriage.providers.fireworks import FireworksProvider, RemoteUnavailable

settings = Settings()
for name in ("FIREWORKS_API_KEY", "FIREWORKS_BASE_URL", "ALLOWED_MODELS", "FIREWORKS_MODEL"):
    print(f"{name} present: {bool(os.getenv(name))}")
try:
    print(f"selected factual model: {FireworksProvider(settings).select_model_for('factual_qa')}")
    print(f"selected math/code model: {FireworksProvider(settings).select_model_for('math')}")
except RemoteUnavailable as exc:
    print(f"selected model unavailable: {exc}")
PY
```

The first credentialed small-fixture run used
`accounts/fireworks/models/kimi-k2p6` and recorded 6 remote calls, 1115 provider
tokens, and 1/6 exact-match accuracy. Keep this as a baseline. Do not present it
as a broad model-quality conclusion; strict fixture formatting can make exact-match
accuracy lower than semantic answer quality.

Optional route policy override:

```bash
python -m tokentriage.eval.run_eval \
  --input examples/tasks.json \
  --mode router \
  --route-policy config/route_policy.json \
  --calibration-output output/router_calibration.json
```

The policy file is JSON. It may contain either top-level task-type entries or a
`task_types` object.

Hidden-style calibration fixture:

```bash
FIREWORKS_API_KEY= FIREWORKS_BASE_URL= ALLOWED_MODELS= FIREWORKS_MODEL= \
python -m tokentriage.eval.run_eval \
  --input examples/tasks_hidden_style.json \
  --mode router \
  --allow-remote \
  --metrics-output output/router_hidden_style_remote_dry_metrics.json \
  --decision-log-output output/router_hidden_style_remote_dry_decisions.jsonl \
  --failure-report-output output/router_hidden_style_remote_dry_failures.json \
  --calibration-output output/router_hidden_style_remote_dry_calibration.json
```

This fixture is intentionally mixed. With blank Fireworks env it should show
controlled `remote_unavailable` rows for prompts the risk classifier considers
too risky for a confident local-only answer.

## Local model benchmark

Deterministic-only validator baseline:

```bash
python scripts/benchmark_model_strategies.py \
  --tasks benchmarks/local_model_benchmark_tasks.json \
  --strategy deterministic_only \
  --output output/bench_deterministic_only.json
```

Phi one-shot benchmark after placing the GGUF under `models/`:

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

For long benchmark sessions, use `--limit` to sanity-check a small slice first,
`--progress-every` to reduce chatter, `--verbose` for per-task details, and
`--no-continue-on-error` only when you want the run to stop on the first model
error. Progress and load messages print with `flush=True`, so Ctrl+C leaves a
partial report behind whenever the process can catch it cleanly.

The hard benchmark suite uses the 80-task master file plus deterministic 16 and
32 task subsets. A compact multi-model smoke run is available through the
quick-suite shell wrapper:

```bash
scripts/run_local_model_quick_suite.sh
```

The wrapper defaults to Qwen 1.5B, Qwen 3B, and Phi model paths under `models/`
and skips any missing file. Set `INCLUDE_SMOLLM2=1` to add SmolLM2, or override
`QWEN15_MODEL_PATH`, `QWEN3_MODEL_PATH`, `PHI_MODEL_PATH`,
`SMOLLM2_MODEL_PATH`, `BENCHMARK_TASKS`, `OUTDIR`, `N_CTX`, `THREADS`,
`MAX_TOKENS`, and per-model timeout env vars.

TASK-025 selected Phi `phi_one_shot` as the preliminary local candidate. To
re-run the hard-32 confirmation:

```bash
python scripts/benchmark_model_strategies.py \
  --tasks benchmarks/hard_model_benchmark_tasks_32.json \
  --strategy phi_one_shot \
  --model-path models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
  --output output/local_model_top2_hard32/phi_phi_one_shot_hard32.json \
  --n-ctx 1024 \
  --threads 2 \
  --max-tokens 64 \
  --timeout-s 20 \
  --progress-every 1
```

You can also summarize multiple outputs after a manual benchmark session:

```bash
python scripts/summarize_benchmark_results.py \
  output/local_model_quick_suite/deterministic_only_16.json \
  output/local_model_quick_suite/generic_one_shot_16.json \
  output/local_model_quick_suite/generic_majority_3_32.json
```

Docker benchmark with a volume-mounted model:

```bash
docker build --platform linux/amd64 -t tokentriage-agent:bench .
docker run --rm \
  --platform linux/amd64 \
  --memory=4g \
  --cpus=2 \
  -v "$PWD/models:/app/models:ro" \
  -v "$PWD/benchmarks:/app/benchmarks:ro" \
  -v "$PWD/output:/app/output" \
  tokentriage-agent:bench \
  python scripts/benchmark_model_strategies.py \
    --tasks benchmarks/local_model_benchmark_tasks.json \
    --strategy generic_one_shot \
    --model-path /app/models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
    --output output/docker_bench_phi_one_shot.json \
    --n-ctx 2048 \
    --threads 2 \
    --max-tokens 96 \
    --timeout-s 18
```

The normal Docker image does not include `llama-cpp-python`, so mounted-model
stress runs are expected to fail before inference. Build the dedicated v2 local
model image when you want real GGUF inference:

```bash
SELECTED_LOCAL_MODEL_PATH=models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
IMAGE_TAG=futurecontingents/tokentriage-agent:v2-localmodel \
scripts/build_local_model_image.sh
```

Safe Fireworks tiny benchmark dry-run:

```bash
.venv/bin/python scripts/benchmark_fireworks_models.py \
  --dry-run \
  --tasks benchmarks/hard_model_benchmark_tasks_16.json \
  --limit 8 \
  --max-remote-calls 24 \
  --max-total-tokens 5000 \
  --max-estimated-cost-usd 1 \
  --output output/fireworks_tiny_benchmark_dry_run.json
```

Real Fireworks tiny benchmark is gated:

```bash
RUN_REAL_FIREWORKS_BENCH=1 \
.venv/bin/python scripts/benchmark_fireworks_models.py \
  --tasks benchmarks/hard_model_benchmark_tasks_16.json \
  --limit 8 \
  --max-remote-calls 24 \
  --max-total-tokens 5000 \
  --max-estimated-cost-usd 1 \
  --require-confirmation \
  --fail-on-budget-stop \
  --output output/fireworks_tiny_benchmark.json
```

## Docker

```bash
docker build -t tokentriage-agent .
mkdir -p output
docker run --rm \
  -v "$PWD/examples:/input:ro" \
  -v "$PWD/output:/output" \
  tokentriage-agent
cat output/results.json
```

This matches the Track 1 harness shape: read `/input/tasks.json`, write
`/output/results.json`, and exit 0 on success. No `.env` file is required for
local-only/router operation. The image build context excludes `.env`, `.venv`,
cache directories, tests, and ignored output artifacts through `.dockerignore`.

## Submission Output

Generate a public JSON output file from the extended fixture:

```bash
python -m tokentriage.main \
  --input examples/tasks_extended.json \
  --output output/submission_router_extended.json \
  --mode router
```

Validate that every row contains only `task_id` and `answer`:

```bash
python - <<'PY'
import json
from pathlib import Path

payload = json.loads(Path("output/submission_router_extended.json").read_text())
assert all(set(item) == {"task_id", "answer"} for item in payload)
print(f"valid public rows: {len(payload)}")
PY
```

`output/` is ignored by git. Do not force-add generated outputs unless the
competition explicitly requires the artifact to be committed.

## Fireworks setup

1. Set `FIREWORKS_API_KEY` in runner secrets or the local shell.
2. Set `FIREWORKS_BASE_URL` from the runner environment.
3. Set `ALLOWED_MODELS` from the runner environment.
4. Optionally set `FIREWORKS_MODEL` to override model selection. If
   `ALLOWED_MODELS` is set, the override must appear in that list.
5. Keep `ALLOW_REMOTE=true` for scoring.
6. Keep `ROUTER_STRATEGY=accuracy_first` for the accuracy-gated submission path.
7. Keep `GEMMA_JUDGE_ENABLED=true` when Gemma model IDs are present in `ALLOWED_MODELS`.
8. Use debug mode locally to inspect routes, but disable debug metadata for final submission unless allowed.

Recommended Fireworks values for the recorded baseline:

```bash
FIREWORKS_BASE_URL=https://api.fireworks.ai/inference/v1
ALLOWED_MODELS=accounts/fireworks/models/kimi-k2p6
```

For final scoring, no hardcoded model is required; if `FIREWORKS_MODEL` is empty,
TokenTriage chooses from `ALLOWED_MODELS` by task type and falls back to the first
allowed model. Never commit `.env`.

Credentialed Docker run example:

```bash
docker run --rm \
  -v "$PWD/examples:/input:ro" \
  -v "$PWD/output:/output" \
  -e FIREWORKS_API_KEY \
  -e FIREWORKS_BASE_URL \
  -e ALLOWED_MODELS \
  tokentriage-agent
```

## Troubleshooting

### M9 deadline diagnostics

Set `DIAGNOSTICS_PATH=/output/diagnostics.jsonl` during a controlled run to
record selected models, remote usage, and any preserved fallback. Do not mount
validators or expected answers into the production container. The scheduler
retains a 30-second finalization reserve and sheds optional repair before it
stops primary calls.

### Output file is missing

Check that the output directory exists and is writable:

```bash
mkdir -p output
```

### Remote calls are not happening

Check:

```bash
echo "$ALLOW_REMOTE"
echo "$FIREWORKS_API_KEY" | wc -c
echo "$ALLOWED_MODELS"
```

Do not print the full API key.

### Accuracy dropped after threshold tuning

Revert threshold changes, add failure examples to `docs/EVAL_REPORT.md`, and add verifier checks before trying lower thresholds again.

### Local GGUF experiments

The submitted image does not require local model weights. GGUF runtime use is
opt-in:

```bash
ENABLE_LOCAL_GGUF=1
LOCAL_MODEL_PROVIDER=gguf
LOCAL_MODEL_PATH=models/Phi-3.5-mini-instruct-Q4_K_M.gguf
LOCAL_GGUF_N_CTX=2048
LOCAL_GGUF_THREADS=2
LOCAL_GGUF_MAX_TOKENS=96
LOCAL_GGUF_TIMEOUT_S=18
LOCAL_GGUF_TEMPERATURE=0
```

Download helpers are explicit and should not run during tests or Docker builds:

```bash
python scripts/download_phi35mini_gguf.py
python scripts/download_qwen25_15b_gguf.py
python scripts/download_qwen25_3b_gguf.py
python scripts/download_smollm2_17b_gguf.py
```
