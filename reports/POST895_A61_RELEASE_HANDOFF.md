# TokenTriage A6.1 Release Handoff

## Validation

- Focused classification: 12 positive, 16 negative, and 15 label-blind routing cases passed.
- Full suite: 371 passed.
- Fresh seal: 119/128, 92.97%, 24,140 provider tokens, 14 truncations.
- Paired versus A6: three wrong-to-correct and three correct-to-wrong.
- Code debugging: 16/16; code generation: 16/16; all 32 routed to Kimi.
- Explicit two-model image smoke: three Kimi and five MiniMax calls, 1,441 tokens, 10 seconds.
- Docker profiles: 16/16; output-safety matrix: 19/19.
- Simulated 19-task mixtures: 1,839-4,399 provider tokens, one call per task.

## Candidate

A6.1 changes only prompt-only code-generation recognition. Models, P0, C0-C12
caps, deterministic solvers, one-call behavior, provider settings, and all other
routing remain unchanged.

## Publication

Use the commit-derived annotated tag and immutable single-amd64 image recorded
after the clean release commit. Keep
`futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64` as rollback.
