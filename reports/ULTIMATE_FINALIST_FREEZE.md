# Ultimate Finalist Freeze

Frozen before generation of the final independent seal. No finalist behavior
may change after this point, and task-level final-seal failures may not be used
for tuning.

## Evidence used for selection

- Retired public control: 5/10 rubric passes at 2,514 provider tokens.
- Corrected rubric development focused screen: hybrid P0 30/32; MiniMax P0
  29/32; MiniMax P2 27/32; Kimi P2 26/32.
- Independent rubric validation: hybrid P0 58/64 at 12,836 provider tokens.
- Code validation: compact Kimi P0 48/48 at 4,707 provider tokens.
- Local easy screen: best generative local model 11/16, below the 99% gate.
- Proof-backed Python on the new rubric sets: zero acceptances and zero false
  acceptances. Existing exact-tool evidence remains available but does not
  justify broadening its grammar.

## Frozen finalists

| Candidate | Required role | Remote policy | Local policy |
|---|---|---|---|
| `CONTROL_MM_KIMI_V1` | immutable control | MiniMax CONTROL general, Kimi CONTROL_KIMI code | existing proof whitelist |
| `ZERO_PYTHON_LOCAL_V1` | zero-token | none | existing proof whitelist, otherwise abstain |
| `HYBRID_P0_GATE_V1` | <=4,000 and max-accuracy finalist | MiniMax P0 general, Kimi P0 code | existing proof whitelist; no generative local model |

All candidates use prompt-only classification, temperature zero, no visible
reasoning, plain text for remote answers, exact runtime model authorization,
and the durable ordered public-output lifecycle. The two remote candidates use
a 220-token research cap. The public result schema remains exactly
`task_id`/`answer`.

## Model files and thresholds

No GGUF file is part of any finalist. Local model hashes are therefore not
applicable. Production local acceptance retains the existing `safe_proof`,
full-input-consumption, answer-contract, and verifier gates at source commit
`b43833c99adb40be0d1ec5067a134d4eda0a8f04`.

## Freeze integrity

The machine-readable configuration is
`benchmarks/ultimate_token/finalists.json`. Its SHA-256 is recorded in the
fresh-seal manifest and final reports after seal generation. The final seal does
not yet exist at the time of this freeze.
