# C0 output-safe evaluation

## Method

The frozen oracle-free corrected-77 runtime file contained only `task_id`,
`prompt`, and public `category`. It ran through `tokentriage.main`,
`tokentriage.runtime`, and the durable per-task checkpoint path. The untouched
corrected suite and `scripts/grade_public_results.py` graded public output after
the runtime exited. No production module imported expected answers or benchmark
validators, and no tuning followed observed answers.

The first run scored 68/77 in 71.53 s but pre-existing sanitized diagnostics
omitted provider usage. A telemetry-only change added numeric usage fields; the
unchanged second run reproduced the same nine failures and is the reported run.

## Reproduction

| Metric | Result |
|---|---:|
| Tasks / provider calls | 77 / 77 |
| Strict correct | 68/77 |
| Strict accuracy | 88.31% |
| Contract-valid | 55/77 |
| Preserved nonempty candidates after failed contract validation | 22 |
| Prompt / completion / total tokens | 6,770 / 1,475 / 8,245 |
| Truncations | 0 |
| p50 / p95 latency | 0.7119 s / 4.4082 s |
| Slowest call | 5.8067 s |
| Wall time | 82.99 s |
| Completed before deadline | 77/77 |
| Durable writes | initial + 77 per-task checkpoints + final |

The result is two strict tasks below the historical 70/77 while token usage is
effectively identical (8,245 versus 8,246). Both fresh unchanged runs produced
the same nine failures. This is consistent with model/backend drift between the
historical and current Fireworks runs, not a route, task-file, or grader change.
It remains above the historical V6 result on the same corrected suite.

## Same-suite comparison

| Candidate | Route | Strict accuracy | Calls | Tokens | Wall time | Main risk |
|---|---|---:|---:|---:|---:|---|
| Output-safe V6 | semantic NER hybrid | 50/77 (64.94%) | 110 | unavailable | 522 s | routing/regression |
| Output-safe C0 | direct strict-final Kimi | 68/77 (88.31%) | 77 | 8,245 | 82.99 s | token cost/model drift |

The V6 row is the previously graded corrected-77 run using the same suite and
external grader. Its diagnostics did not expose provider tokens, so no token
number is imputed.

Corrected-77 is a stress suite. The official hidden task count is not known.
At the measured sequential rate, 77 calls fit comfortably within 570 seconds;
if future calls slow materially, the unchanged 30-second finalization reserve
keeps remaining typed fallback rows valid.
