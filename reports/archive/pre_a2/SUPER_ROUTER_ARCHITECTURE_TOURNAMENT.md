# Super Router Architecture Tournament

## Nonsealed results

| Candidate | Configuration | Validation correct | Accuracy | Local coverage | Accepted precision | False accepts | Remote calls/tokens | Status |
|---|---|---:|---:|---:|---:|---:|---:|---|
| S0 | stable current control | 86/96 on historical fresh96 | 89.58% | not comparable | not reported | not reported | 96 / 19,220 | historical different suite |
| S1 | exact engines only | 3,192/3,792 | 84.18% | 84.18% | 100% | 0 | 0 / 0 | runnable finalist |
| S2 | knowledge + exact engines | 3,654/3,792 | 96.36% | 96.36% | 100% | 0 | 0 / 0 | runnable finalist |
| S3 | exact + remote | — | — | — | — | — | — | unavailable: no injected remote config |
| S4 | knowledge + exact + remote | — | — | — | — | — | — | unavailable: no injected remote config |
| S5 | S4 + objective remote verification | — | — | — | — | — | — | unavailable: no injected remote config |
| S6 | S5 + bounded repair | — | — | — | — | — | — | unavailable: no injected remote config |
| S7 | S5 + local canonicalizer | — | — | — | — | — | — | unavailable: no promoted local model and no remote config |
| S8 | S5 + local candidate tier | — | — | — | — | — | — | unavailable: no promoted local model and no remote config |
| S9 | full super router | — | — | — | — | — | — | unavailable: remote components cannot be authorized |
| S10 | accuracy-maximized fallback | — | — | — | — | — | — | unavailable: remote components cannot be authorized |

S1 development was 9,615/11,416 (84.22%); S2 development was 11,199/11,416
(98.10%). Both had 100% accepted precision and zero false accepts. The S2 gain is
entirely attributable to exact knowledge coverage on this generated suite.

## Selection and limitations

S1 and S2 are the only runnable configurations and are frozen for the one-pass local
seal. S2 is selected as the stronger local finalist. It cannot replace S0 because the
S0 and S1/S2 rows use different suites and because the hidden/remote fallback behavior is
unmeasured.

No Fireworks credential, base URL, or evaluator `ALLOWED_MODELS` was injected into this
isolated worktree. Endpoint-visible or historically available models are not a substitute
for runtime authorization. S3-S10 therefore remain measured as unavailable, not assigned
fabricated accuracy or token values.

## One-pass sealed local finalists

S1 scored 3,192/3,792 (84.18%). S2 scored 3,764/3,792 (99.26%) with 572
wrong-to-correct changes, zero regressions, 100% accepted precision, and zero provider
tokens. S2 is the local winner. Because S0 and remote candidates were unavailable on the
same seal, this does not satisfy final promotion.
