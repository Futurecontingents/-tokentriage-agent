# Long-context results

Kimi P3 full 60-task result:

| Input bucket | Correct | Tokens | Errors | p50 latency |
|---|---:|---:|---:|---:|
| 250–500 | 12/12 | 23,727 | 0 | 1.61 s |
| 1k–2k | 12/12 | 103,707 | 0 | 1.44 s |
| 3k–5k | 12/12 | 305,307 | 0 | 3.87 s |
| 8k–12k | 10/12 | 742,123 | 0 | 8.64 s |
| 15k–25k | 11/12 | 1,219,259 | 1 timeout | 16.13 s |

Aggregate: 57/60, 2,394,123 tokens, 4.72 s p50, 23.24 s p95, and no
truncations. A bucket-stratified MiniMax P0 sample was 20/20 with 836,975
tokens and materially lower latency. A full MiniMax long-context run was not
made because it would violate the frozen 5M research-token ceiling.
