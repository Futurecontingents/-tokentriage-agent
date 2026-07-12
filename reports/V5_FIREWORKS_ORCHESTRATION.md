# V5 Fireworks orchestration

Only the repository's actual allowlist entry,
`accounts/fireworks/models/kimi-k2p6`, was called. Credentials were loaded
locally and neither printed nor written to reports.

## H0 control: A3-style direct Kimi hard-16

| Metric | Value |
|---|---:|
| Real provider calls | 16 |
| Strict correct | 9/16 (56.25%) |
| Contract-valid | 13/16 |
| Truncated (`length`) | 3/16 |
| Prompt / completion / total provider tokens | 1,309 / 6,290 / 7,599 |
| p50 / p95 provider latency | 3.4485 s / 14.7298 s |

Kimi was correct on both multi-step math, code generation, and code debugging
tasks, but 0/2 NER and 0/2 constrained-summary tasks. The control therefore
does not pass the desired safety margin even before accounting for the missing
sealed evaluation.

H7 is implemented as a non-mutating local review record: a local critic may
report a concrete defect after an accepted Kimi response, but cannot replace it
without independent proof. The only available compact critic has no such proof,
so no additional Kimi repair was authorized or selected. This avoids spending a
second remote call merely to manufacture same-model agreement.

Previous V4 direct-provider evidence remains relevant context, not a new V5
measurement: strict-final/no-reasoning reached 47/80 hard stress despite 87/88
on generated development, so it is not promoted as a production winner.
