# Final Token Analysis

## Selection efficiency

| Evidence | A2 tokens | A0 tokens | Reduction |
|---|---:|---:|---:|
| development 64 | 8,370 | 31,403 | 73.35% |
| independent Set C 64 | 9,731 | 26,429 | 63.18% |

On Set C, A2 produced 5.14 correct tasks per 1,000 provider tokens; A0 produced
1.55. Using the harness’s mixed-price allocation, A2 consumed approximately $0.0237 on
Set C and achieved about 33.0 accuracy-fraction units per dollar. A conservative all-token
$4/M upper bound is $0.0389.

## Expected competition usage

Set C A2 usage was 152.05 provider tokens per task. A 19-task evaluation at that frozen
tournament rate would use approximately 2,889 tokens. Applying the measured 63.18%
reduction to the historical stable observation of 6,033 tokens gives 2,221 tokens. This
2,200–2,900 range describes the frozen tournament prompt, not the more explicit final
production v9 prompt.

At the conservative $4/M upper bound, 2,900 tournament-prompt tokens cost at most about
$0.012. Actual mixed input/output billing should be lower.

Production v9 is more explicit than the frozen tournament prompt. Its final official
public host run used **3,904 actual provider tokens for 10 tasks**, while the final
64-task development production run used **15,767 tokens** (246.4/task). Extrapolating
the development rate gives about **4,682 tokens for 19 tasks**. The official-public rate
gives a conservative long-prompt upper projection of about **7,418 tokens**. The final
submission estimate is therefore **approximately 4,700 tokens**, with a measured
prompt-mix risk range of roughly 2,900–7,400. This remains below the user-provided
current baseline of about 5,900 at the point estimate, but not at the long-prompt bound.

## Tournament spend

| Phase | Provider tokens | Estimated cost |
|---|---:|---:|
| access preflight | 271 | $0.00045 |
| Stage 1 | 32,632 | $0.07491 |
| Stage 2 | 64,762 | $0.17321 |
| Stage 3 | 36,160 | $0.08791 |
| public confirmation run 1 | 2,231 | $0.00604 |
| public confirmation run 2 | 2,222 | $0.00600 |
| **Total** | **138,278** | **$0.34851** |

No current account-credit balance is claimed. Production validation continued after the
tournament, and the repository does not contain authenticated billing data.

## Retries, failures, and runtime

- A2 Set C: 64 calls, zero extra attempts, zero provider failures.
- A0 Set C: 73 calls, ten recorded extra attempts across task records, zero terminal
  provider failures.
- A2 Set C aggregate latency: 117.1 seconds; p50 1.42 seconds; p95 4.27 seconds.
- A0 Set C aggregate latency: 166.4 seconds; p50 1.53 seconds; p95 7.16 seconds.
- A2 was 29.6% faster in aggregate on Set C.

## Estimated submission effect

Raw Set C error fell from 23 A0 errors to 14 A2 errors, a 39.1% relative error reduction.
The public release uses the more conservative audited A2 Set C rate of 87.5% as its
expected accuracy and approximately 4,700 tokens as its point estimate for a 19-task mix.
No official leaderboard score or rank is claimed.
