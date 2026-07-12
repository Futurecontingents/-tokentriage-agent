# V3 Kimi Truncation Experiment

Date: 2026-07-10

## Scope and guardrails

This direct-provider experiment used only
`accounts/fireworks/models/kimi-k2p6` and the frozen 12-task hard suite. It did
not instantiate the router, cache, deterministic solvers, local model, Gemma,
ensemble, judge, or adaptive multi-call logic. API credentials and authorization
headers were neither printed nor written to artifacts.

The benchmark now has opt-in controls for category token caps, prompt style,
response mode, and reasoning mode. Each planned or completed variant writes
`metrics.json`, `calls.jsonl`, `failures.json`, and `summary.md` in its isolated
ignored directory. Completed calls also carry sanitized finish, usage, parser,
contract, strict-validator, and reasoning-presence telemetry.

## Results

| Variant | Configuration | State | Strict correctness | Contract-valid | Length termination | Reliability | Notes |
|---|---|---|---:|---:|---:|---:|---|
| A0 | recorded V3 baseline caps and JSON-object mode | recorded | 3/12 (25.0%) | 3/12 (25.0%) | 6/12 (50.0%) | 12/12 provider success | Source: `V3_FIREWORKS_MODEL_BENCHMARK.md`. |
| A1 | simple 256; default/reasoning 1024; code 1536; structured/summarization 512; baseline prompt/JSON/default reasoning | completed | 7/12 (58.3%) | 8/12 (66.7%) | 5/12 (41.7%) | 12/12 provider success | Canonical artifact: `A1_pretelemetry`; 7,053 total tokens; p50/p95 4.63s/10.45s. |
| A2 | A1 caps + `strict_final` | completed | 6/12 (50.0%) | 8/12 (66.7%) | 5/12 (41.7%) | 12/12 provider success | 8,007 total tokens; p50/p95 4.48s/10.57s. |
| A3 | A1 caps + `contract_native` | completed | 8/12 (66.7%) | 9/12 (75.0%) | 3/12 (25.0%) | 12/12 provider success | **Selected**; 7,079 total tokens; p50/p95 4.87s/10.47s. |
| A4 | A1 caps + strict final + contract-native + reasoning none | completed | 6/12 (50.0%) | 9/12 (75.0%) | 0/12 (0.0%) | 12/12 provider success | 2 parser failures; 1,184 total tokens; p50/p95 0.82s/1.84s. |
| A5 | A3 modes + summary 1536, reasoning/unknown 2048 | completed | 7/12 (58.3%) | 8/12 (66.7%) | 4/12 (33.3%) | 12/12 provider success | Regressed versus A3; 9,815 total tokens; p50/p95 5.36s/24.03s. |

## Per-task strict / finish matrix

`Y`/`N` is strict benchmark correctness; the suffix is the provider finish
reason. A0 task-level finish records were not retained.

| Task | Category | A1 | A2 | A3 | A4 | A5 |
|---|---|---|---|---|---|---|
| hard-mswp-01 | multi-step word problem | Y/stop | Y/stop | Y/stop | N/stop | Y/stop |
| hard-logic-01 | logic puzzle | Y/stop | Y/stop | Y/stop | Y/stop | Y/stop |
| hard-codegen-01 | code generation | Y/stop | Y/stop | Y/stop | Y/stop | Y/stop |
| hard-codedebug-01 | code debugging | Y/stop | Y/stop | Y/stop | N/stop | Y/stop |
| hard-summary-01 | summarization constraints | N/length | N/length | N/length | N/stop | N/length |
| hard-ner-01 | structured NER | N/length | N/stop | N/stop | N/stop | N/stop |
| hard-format-01 | formatting JSON | N/length | N/length | Y/stop | Y/stop | Y/stop |
| hard-unknown-01 | unknown/mixed | N/length | N/length | N/length | N/stop | N/length |
| hard-mswp-02 | multi-step word problem | Y/stop | N/length | Y/stop | Y/stop | N/length |
| hard-logic-02 | logic puzzle | N/length | N/length | N/length | N/stop | N/length |
| hard-codegen-02 | code generation | Y/stop | Y/stop | Y/stop | Y/stop | Y/stop |
| hard-codedebug-02 | code debugging | Y/stop | Y/stop | Y/stop | Y/stop | Y/stop |

## Per-category strict / contract matrix

| Category | A1 | A2 | A3 | A4 | A5 |
|---|---:|---:|---:|---:|---:|
| multi-step word problem | 2/2 | 1/1 | 2/2 | 1/2 | 1/1 |
| logic puzzle | 1/2 | 1/2 | 1/2 | 1/2 | 1/2 |
| code generation | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| code debugging | 2/0 | 2/0 | 2/0 | 1/0 | 2/0 |
| summarization constraints | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| structured NER | 0/0 | 0/1 | 0/1 | 0/1 | 0/1 |
| formatting JSON | 0/1 | 0/1 | 1/1 | 1/1 | 1/1 |
| unknown/mixed | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |

Each value is `strict correct / contract-valid` across the category’s tasks.

## A1 call-level findings

A1 preserved parser and provider reliability: all 12 calls were nonempty, all
were HTTP 2xx, and none had a parser error. Its five `length` terminations were
`hard-summary-01`, `hard-ner-01`, `hard-format-01`, `hard-unknown-01`, and
`hard-logic-02`. The recorded A0 aggregate retained only the count of its six
truncations, not the task-level mapping, so task-by-task recovery from A0 cannot
be claimed. The A1 artifact is the authoritative per-call evidence.

The remaining A1 strict failures were the five length-terminated tasks. A1 also
showed that a strict benchmark pass and the structural contract check differ:
the two code-debugging answers passed their task validator but were not accepted
by the generic Python-code contract, so no validator was loosened or changed.

## Root cause and selection

The completed matrix separates the controls. Contract-native output (A3) recovered
formatting JSON and reduced truncation to three tasks while improving strict and
contract-valid results over A1. Strict-final-only (A2) did not improve strict
accuracy. Disabling reasoning (A4) removed length terminations, but reduced
strict accuracy and introduced two parser failures in code generation; it is
not an accuracy winner. Targeted larger caps (A5) also regressed strict and
contract results while increasing p95 latency.

The selected runtime profile is therefore **A3**: A1 budgets; `baseline` prompt;
`contract_native` response mode; and `default` reasoning behavior. The runtime
changes only its default response mode from universal JSON-object to
contract-native. No validator, expected answer, model allowlist, local-model
setting, retry bound, or router architecture changed.

## Limits

- This is a 12-task stress sample, not a hidden leaderboard estimate.
- The selected one-model allowlist is adequate for this single-model test, but
  a broader allowlist is still needed to determine whether Kimi itself is the
  limiting model on the remaining summary, NER, unknown, and logic failures.
- The final A3-profile image built locally and passed a remote smoke, but the
  hard-suite score remains only 8/12; a leaderboard test should remain a single
  controlled measurement rather than a quality claim.
