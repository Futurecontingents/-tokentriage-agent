# V4 maximum-accuracy interim conclusion

## Measured result

The strongest measured single-call Kimi configuration on the generated V4
suite is strict-final prompting, contract-native response mode, and
`reasoning_effort=none`. It reached 87/88 development and 43/44 untouched
holdout with zero truncations.

## Why this is not a production winner

The same configuration reached 47/80 on the pre-existing hard stress suite.
The apparent near-100% generated-suite result is therefore a format-completion
signal, not reliable evidence for hidden leaderboard accuracy. The V3 A3
production default remains unchanged.

## Remaining risk and required next step

The sole remote allowlist entry prevents independent-model adjudication. The
best next external requirement is a broader Fireworks allowlist with a measured
second model, or a stronger manually authored hidden-style validation suite
before a category-specific multi-call architecture is implemented.

No Docker image was built, no existing image tag was overwritten, and no
leaderboard submission, Git commit, Git push, or Docker push occurred.

Decision: `BLOCKED_BY_MODEL_QUALITY_OR_ALLOWLIST`
