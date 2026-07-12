# Model tournament results

## Outcome

No current model tournament could be executed. At freeze and at final audit,
`FIREWORKS_API_KEY`, `FIREWORKS_BASE_URL`, and `ALLOWED_MODELS` were absent. The exact
competition-authorized model set is therefore empty in this process. Endpoint names from
older runs are not current authorization and were not substituted.

| Role | Current exact model | Status | Evidence |
|---|---|---|---|
| direct answer | — | unavailable | no authorized model |
| semantic parser | — | unavailable | no authorized model |
| parser critic | — | unavailable | no independent authorized model |
| decomposition generator | — | unavailable | no authorized model |
| final answer after decomposition | — | unavailable | no authorized model |
| repair model | — | unavailable | no authorized model |

No best model by role is declared. Repeated-run agreement, substitutions, returned model,
finish reason, actual tokens, retries, timeouts, and schema failures cannot be measured
without an authorized call.

## Binding historical context

A prior, separate runtime exposed only `accounts/fireworks/models/kimi-k2p6` through
`ALLOWED_MODELS`. On the already-consumed corrected 110-task seal, direct F0, two-call K2,
critic/repair KCR, and deterministic-first DF0 all scored 77/110 with zero paired answer
differences. The combined bundle made 185 calls and used 29,820 returned provider tokens.
That negative result rejects claims that same-model resampling or repair was superior; it
does not authorize Kimi now and is not rerun here.

Machine-readable record: `reports/generalization_tournament/model_results.json`.
