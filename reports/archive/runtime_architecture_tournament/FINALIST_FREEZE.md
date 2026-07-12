# Finalist Freeze

Frozen before Set C execution. No candidate behavior, prompt, token cap, model role,
grader, or task may change after this point. Set C failures may not be used for tuning.

## Development evidence

- Stage 1 SHA-256: `2412ba4848a71d44a1a58e4caeb973ac2b1c435a2dc13752fe18f56d28206698`
- Stage 2 SHA-256: `9cb14b0d83645ed3e17aaacd844da76f6b0f51beb7a084d31443caec38ab64dd`
- A2-Kimi development: 50/64 correct.
- A0 development: 45/64 correct.
- A3, A1, A4, A2-MiniMax, and A5 are eliminated.

## Frozen Set C

- Runtime SHA-256: `e611ce23556244ee14c1add4115d39f8c1b4e274ef593f1a85a48f68fbb273e0`
- Key SHA-256: `3b99cd32f30cf458b4b8e460a31eccee0c6d096f5ddaece12174f154edbb9fcc`

## Finalists

1. A2 semantic parser using the runtime Kimi specialist, followed by deterministic
   graph rendering.
2. A0 frozen stable production control.

The exact IDs in the adjacent experiment manifest record this observed runtime only;
production authorization and selection remain runtime-registry driven.
