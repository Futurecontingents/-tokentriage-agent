# V4 Fireworks strategy comparison

Only the current allowlisted model, `accounts/fireworks/models/kimi-k2p6`, was
called. Each row is a direct-provider benchmark: no router, cache,
deterministic solver, local model, or fallback participated.

| Variant | Dataset | Strict | Contract-valid | Truncated | Calls | Provider tokens | Result |
|---|---:|---:|---:|---:|---:|---:|---|
| B0, V3 A3 control (baseline, contract-native, default reasoning) | V4 development | 53/88 | 41/88 | 39/88 | 88 | 15,612 | Control |
| strict-final, contract-native, reasoning none, temperature 0 | V4 development | 87/88 | 72/88 | 0/88 | 88 | 7,016 | Best V4 development result |
| strict-final, contract-native, reasoning none, temperature 0.7 | V4 development | 86/88 | 73/88 | 0/88 | 88 | 7,016 | No gain; one additional JSON-format miss |
| strict-final, contract-native, reasoning none, temperature 0 | V4 holdout | 43/44 | 40/44 | 0/44 | 44 | recorded in artifact | Holdout result |
| strict-final, contract-native, reasoning none, temperature 0 | hard-80 stress | 47/80 | 68/80 | 0/80 | 80 | 8,106 | Not production-ready |

## Root cause

With default reasoning, Kimi frequently places long visible deliberation in
`content`, then terminates with `finish_reason=length` before a final answer.
`reasoning_effort=none` prevents that failure mode. It improves structural
completion reliability but does not make the single model strong enough on the
hard stress set, especially structured NER, constrained summaries, and JSON
formatting.

## Paired comparison

The temperature-0.7 sample did not improve the temperature-0 result. The two
outputs disagreed on one formatting task; the deterministic structure signal
favored the temperature-0 JSON object. Both produced the same accent-equivalent
factual spelling on the sole V4-development strict mismatch. This is evidence
against blind self-consistency with repeated same-model samples.

Raw sanitized call records and failures are isolated under
`output/v4/fireworks/`; they contain no credentials or authorization headers.
