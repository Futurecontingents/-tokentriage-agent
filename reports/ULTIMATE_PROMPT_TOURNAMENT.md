# Ultimate Prompt Tournament

The corrected focused screen selected minimal P0. The original v1 tiny screen
was invalidated because its generator excluded the keyed logic answer; all 112
calls remain in the cost ledger but not in selection evidence.

## Retired-public MiniMax screen

| Candidate | Pass | Tokens |
|---|---:|---:|
| minimax-P0 | 5/10 | 2793 |
| minimax-P1 | 6/10 | 2851 |
| minimax-P2 | 6/10 | 2781 |
| minimax-P3 | 5/10 | 2781 |
| minimax-P4 | 6/10 | 2711 |

## Corrected 32-task focused screen

| Candidate | Pass | Accuracy | Tokens |
|---|---:|---:|---:|
| hybrid-P0-focused | 30/32 | 93.75% | 6348 |
| kimi-P2-focused | 26/32 | 81.25% | 4055 |
| minimax-P0-focused | 29/32 | 90.62% | 7196 |
| minimax-P2-focused | 27/32 | 84.38% | 7318 |

Winner: `HYBRID_P0_GATE_V1`, MiniMax P0 for general and Kimi P0 for code,
with the exact system instruction `Solve the task exactly as requested.`
