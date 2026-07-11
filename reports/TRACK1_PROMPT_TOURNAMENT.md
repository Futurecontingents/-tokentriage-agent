# Track 1 prompt tournament

Corrected balanced 48-task results:

| Model | P0 | P1 | P2 | P3 | P4 | P5 |
|---|---:|---:|---:|---:|---:|---:|
| MiniMax M3 | 48 | 48 | 46 | 48 | 48 | 39 |
| Kimi K2P7 Code | 48 | 48 | 46 | 48 | 48 | 48 |

MiniMax P0 was selected for its 578 ms p50 and 1,395 ms p95. MiniMax P5 had
nine truncations and was rejected. Kimi P3 was selected for 3,505 tokens and
1,062 ms p50, better than its other perfect profiles. Native reasoning added
tokens without accuracy gain for both models. Constraint-first P2 caused two
regressions for each model.
