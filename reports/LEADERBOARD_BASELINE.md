# Leaderboard Baseline

Date: 2026-07-10

Source: user-provided observation from the live AMD Track 1 leaderboard. These
values should be refreshed manually before final submission.

## Known Scores

| Entry | Tokens | Accuracy | Notes |
|---|---:|---:|---|
| TokenTriage previous submission | unknown | 21.1% | `ACCURACY_GATE_FAILED`. |
| Route AI | 4,268 | 84.2% | Passing entry. |
| Divine caption agent test v7 | 5,092 | 84.2% | Passing entry. |
| Routing-Agent-That-Works-I-Guess? | 5,108 | 84.2% | Passing entry. |
| NovaAI | 5,234 | 84.2% | Passing entry. |
| TokenForge Router | 5,251 | 84.2% | Passing entry. |
| Lazy Lives track 2 - v5.2 | 6,192 | 89.5% | Higher accuracy tier. |
| ApexFlow | 10,522 | 89.5% | Higher accuracy tier. |

## Interpretation

The visible percentages suggest, but do not prove, a hidden batch around 19 tasks:
4/19 is 21.1%, 16/19 is 84.2%, and 17/19 is 89.5%.

The reliable conclusion is simpler: zero-token deterministic-only behavior is
not enough. The v2 policy should spend Fireworks tokens to pass the accuracy gate,
then reduce tokens after a passing score is confirmed.

## V2 Target

- Primary target: at least 84.2% hidden accuracy.
- Token target after accuracy: roughly 4k to 8k Fireworks tokens.
- Future v3 target: reduce token count after v2 crosses the gate.
