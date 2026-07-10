# N0 Specialist-Prompt Paired A/B Evaluation

**Date:** 2026-07-11
**Decision:** `N0_GATE_FAILED`

## Scope and frozen input

This is the authorized N0 gate only. No Phase 2 work, prompt tuning, grader
change, cache use, local model, committee, judge, or submission occurred.

- Frozen task file: `benchmarks/v4_holdout.json`
- SHA-256: `5b6f5d1a0d04d288617d48b5bf4b0a71f6bb684c5bd70a5fb59760a8ff93c6e6`
- Tasks: 44, in the same persisted order for both variants.
- Model: `accounts/fireworks/models/kimi-k2p6` (the sole allowlisted model).
- Expected-answer isolation: the evaluator retained each `validator` only for
  post-run grading and stripped `validator`, `expected`, `expected_answer`, and
  `answer` from every runtime `Task.raw`. The router/provider path does not
  access benchmark validators or expected answers.

The V4 holdout is a frozen synthetic benchmark, not a hidden-leaderboard proxy.

## Fixed procedure

Both runs used `remote_all`, `ACCURACY_MODE=true`, cache disabled, the same
model, `MAX_REMOTE_ATTEMPTS=2`, format repair enabled, baseline prompt style,
contract-native response mode, default reasoning mode, temperature `0.0`, and
completion caps `256/1024/1024/1536/512/512` for
simple/default/reasoning/code/structured/summarization. The only configuration
difference was `ENABLE_CATEGORY_PROMPTS=false` versus `true`.

The isolated worktree had no `.env`; the original repository-local `.env` was
sourced without copying or printing the key. Its non-secret configuration had
the required API key and base URL present and allowed only Kimi K2P6.

```zsh
set -a
source /Users/namem/Documents/tokentriage-agent/.env
set +a

COMMON=(
  ACCURACY_MODE=true ALLOW_REMOTE=true DISABLE_CACHE=true
  STRICT_ALLOWED_MODELS=true ENABLE_FORMAT_REPAIR=true
  ENABLE_ADAPTIVE_RESAMPLING=false ENABLE_ADJUDICATION=false
  GEMMA_JUDGE_ENABLED=false ENABLE_LOCAL_GGUF=false LOCAL_MODEL_ROLE=disabled
  ALLOWED_MODELS=accounts/fireworks/models/kimi-k2p6
  FIREWORKS_MODEL=accounts/fireworks/models/kimi-k2p6
  FIREWORKS_PROMPT_STYLE=baseline FIREWORKS_RESPONSE_MODE=contract_native
  FIREWORKS_REASONING_MODE=default
  FIREWORKS_MAX_TOKENS_SIMPLE=256 FIREWORKS_MAX_TOKENS_DEFAULT=1024
  FIREWORKS_MAX_TOKENS_REASONING=1024 FIREWORKS_MAX_TOKENS_CODE=1536
  FIREWORKS_MAX_TOKENS_STRUCTURED=512 FIREWORKS_MAX_TOKENS_SUMMARIZATION=512
  MAX_REMOTE_ATTEMPTS=2
)

env "${COMMON[@]}" ENABLE_CATEGORY_PROMPTS=false \
  DIAGNOSTICS_PATH=output/n0_ab/generic/diagnostics.jsonl \
  /Users/namem/Documents/tokentriage-agent/.venv/bin/python -u \
  output/n0_ab/run_n0_ab.py --tasks benchmarks/v4_holdout.json \
  --output output/n0_ab/generic/run.json --variant generic

env "${COMMON[@]}" ENABLE_CATEGORY_PROMPTS=true \
  DIAGNOSTICS_PATH=output/n0_ab/specialist/diagnostics.jsonl \
  /Users/namem/Documents/tokentriage-agent/.venv/bin/python -u \
  output/n0_ab/run_n0_ab.py --tasks benchmarks/v4_holdout.json \
  --output output/n0_ab/specialist/run.json --variant specialist
```

Dry runs recorded the same 44 IDs/order and 88 maximum planned calls per
variant, with zero network calls. Both real-run evaluators persisted their JSON
after every completed task and wrote separate sanitized diagnostics JSONL.

## Aggregate results

| Metric | Generic control | N0 specialists | Delta (N0 - generic) |
|---|---:|---:|---:|
| Strict correct / accuracy | 36 / 44 (81.82%) | 36 / 44 (81.82%) | 0 |
| Contract-valid | 36 / 44 (81.82%) | 36 / 44 (81.82%) | 0 |
| Nonempty | 36 / 44 (81.82%) | 36 / 44 (81.82%) | 0 |
| Truncated tasks | 10 | 8 | -2 |
| Truncated calls | 14 | 12 | -2 |
| Parser-failure tasks | 0 | 0 | 0 |
| Provider-failure calls | 0 | 0 | 0 |
| Fireworks calls | 55 | 52 | -3 |
| Prompt tokens | 6,974 | 5,759 | -1,215 |
| Completion tokens | 14,521 | 14,314 | -207 |
| Total tokens | 21,495 | 20,073 | -1,422 |
| p50 per-task latency | 2,102.896 ms | 1,991.761 ms | -111.135 ms |
| p95 per-task latency | 15,093.165 ms | 15,537.472 ms | +444.307 ms |

All parsed responses used either `complete_json` or `trimmed_text`; no call
reported a provider error. Latency includes all router attempts for the task.

## Per-semantic-category strict comparison

| Frozen category | Tasks | Generic correct | N0 correct | Delta |
|---|---:|---:|---:|---:|
| arithmetic | 4 | 1 | 1 | 0 |
| code_debugging | 4 | 0 | 0 | 0 |
| code_generation | 4 | 4 | 4 | 0 |
| factual_qa | 4 | 4 | 4 | 0 |
| formatting_json | 4 | 4 | 4 | 0 |
| logic_puzzle | 4 | 4 | 4 | 0 |
| multi_step_word_problem | 4 | 4 | 4 | 0 |
| ner | 4 | 4 | 4 | 0 |
| sentiment | 4 | 4 | 4 | 0 |
| summarization | 4 | 3 | 3 | 0 |
| unknown_mixed | 4 | 4 | 4 | 0 |

The prompt-only classifier selected a specialist on 16/44 tasks: math (8),
factual QA (4), and sentiment (4). It selected generic fallback for 28/44.
Every inferred-specialist group also had a strict delta of zero.

## Paired flips and changed-answer inspection

| Flip type | Count | Task IDs |
|---|---:|---|
| Wrong -> correct | 1 | `v4-summary-09` |
| Correct -> wrong | 1 | `v4-summary-08` |
| Correct -> correct | 35 | Persisted in paired table |
| Wrong -> wrong | 7 | Persisted in paired table |

The full paired task-level table (`task_id`, frozen and inferred category,
generic/N0 correctness and validity, tokens, and flip type) is at
`output/n0_ab/paired_task_table.csv`; machine-readable aggregates and the full
flip lists are at `output/n0_ab/paired_analysis.json`.

All four changed answers were semantically summarization tasks, but the N0
classifier marked every one `unknown`; `specialist_enabled` was therefore
`false` in both variants. The `v4-summary-08` regression had two N0 length
terminations versus generic length then stop. The `v4-summary-09` recovery had
two generic length terminations versus one N0 stop. These are paired sampling /
truncation differences on the unchanged generic-prompt path, not evidence of a
better category classification, specialist contract instruction, semantic
improvement, parser interaction, or N0-induced reduction in verbosity.

## Gate decision and limitations

The promotion rule requires at least two net strict-correct tasks and no serious
category regression. Aggregate semantic-category deltas were all zero, but the
net strict improvement was `1 - 1 = 0`, below the required `+2`.

`N0_GATE_FAILED`

Keep `ENABLE_CATEGORY_PROMPTS=false` as the default and do not start Phase 2.
The next action is to retain these artifacts and, only under a new explicit
authorization, design a larger independent frozen holdout with coverage that
actually activates the remaining N0 specialists. Do not tune prompts from this
44-task result.
