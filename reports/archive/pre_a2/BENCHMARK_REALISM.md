# Benchmark Realism Report

Date: 2026-07-10

## Question

The hard benchmark should be useful for local GGUF strategy selection without
pretending to be the hidden leaderboard. The official failed submission score
available for calibration was 21.1%.

## Old-Agent Proxy Runs

These runs used `deterministic_only` as an old-agent proxy. No Fireworks calls
were made.

| Dataset | Correct | Accuracy | Valid output rate | Verdict |
|---|---:|---:|---:|---|
| `benchmarks/hard_model_benchmark_tasks_16.json` | 0/16 | 0.0000 | 0.4375 | Too strict for old-agent score proxy. |
| `benchmarks/hard_model_benchmark_tasks_32.json` | 0/32 | 0.0000 | 0.2812 | Too strict for old-agent score proxy. |
| `benchmarks/hard_model_benchmark_tasks.json` | 0/80 | 0.0000 | 0.2750 | Too strict for old-agent score proxy. |
| `examples/tasks_hidden_style.json` | 18/36 | 0.5000 | 0.7778 | Easier than failed-score proxy; useful as risk-routing fixture. |

The hard-suite proxy score is below the prompt's 10% warning threshold and far
below the 21.1% failed-score reference. The hard suite should therefore be kept
as a stress benchmark, not treated as a realistic hidden-score estimator.

## Category Signal

On the full 80-task hard suite, deterministic-only scored 0/10 in every hard
category: multi-step word problems, logic puzzles, code generation, code
debugging, summarization constraints, structured NER, formatting/JSON, and
unknown/mixed.

On `examples/tasks_hidden_style.json`, deterministic-only scored:

| Category | Accuracy |
|---|---:|
| code_debug | 0.7500 |
| code_generation | 0.5000 |
| factual_qa | 0.7500 |
| logic | 0.5000 |
| math | 0.3333 |
| ner | 0.0000 |
| sentiment | 0.5000 |
| summarization | 0.7500 |
| unknown | 0.5000 |

## Verdict

Do not add harder tasks now. The hard suite is already stricter than the failed
submission proxy and is best used to expose brittle local-model behavior,
formatting failures, timeout risk, and category-specific weaknesses.

Recommended follow-up: add a small hidden-failure-calibration fixture with
anchor tasks that place the old-agent proxy closer to the 20% to 35% range,
while keeping the current hard suite as a separate stress benchmark.
