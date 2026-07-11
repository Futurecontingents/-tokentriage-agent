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

The host corrected-77 result was 69/77, 73 calls, 7,859 provider tokens, and
61.13 seconds. The constrained linux/amd64 image reproduced 69/77 with 73 calls
and 7,846 provider tokens; recorded task latencies summed to 85.45 seconds.
Four local answers were accepted with zero false accepts. No model is bundled.
The Docker profile bakes `RUN_MODE=router` and `ACCURACY_MODE=true`; no custom
submission flag is required.

## LOCAL_AGGRESSIVE_TOKEN

Not built. Granite direct answers (6/16) and sentiment classification (6/8
validation) would trade away too much accuracy. The honest aggressive evidence
point is H9 local-only at 4/77.

## Decision

`LOCAL_PARTIAL_IMPROVEMENT`. The quantity component is independently promoted;
all generative local-model components are rejected. Full regression,
changed-path Ruff, diff checks, linux/amd64 packaging, 4 GB/2 CPU smoke, the
output-safe matrix, and corrected-77 container reproduction pass.
