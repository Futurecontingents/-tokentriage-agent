# Local Final Candidates

## LOCAL_SAFE_TOKEN / LOCAL_MAX_ACCURACY

Both names resolve to the same evidence-backed architecture:

```text
strict input and early output checkpoint
-> proof-backed quantity whitelist
-> if accepted, external-contract verification and local answer
-> otherwise one generic strict-final/no-reasoning Kimi call
-> preserve the sole nonempty parsed candidate as C0 does
-> atomic checkpoint
```

Measured corrected-77 result: 69/77, 73 calls, 7,859 provider tokens, 61.13
seconds, four local accepts, zero local false accepts. No local model is bundled.
The Docker profile bakes `RUN_MODE=router` and `ACCURACY_MODE=true`; no custom
submission flag is required.

## LOCAL_AGGRESSIVE_TOKEN

Not built. Granite direct answers (6/16) and sentiment classification (6/8
validation) would trade away too much accuracy. The honest aggressive evidence
point is H9 local-only at 4/77.

## Decision

`LOCAL_PARTIAL_IMPROVEMENT`. The quantity component is independently promoted;
all generative local-model components are rejected. Final release eligibility
depends on full regression, Ruff, diff checks, and constrained linux/amd64
Docker validation.
