# Track 1 architecture tournament

Nonsealed validation/OOD/contracts:

| Candidate | Correct | Wrong→correct vs Kimi | Correct→wrong |
|---|---:|---:|---:|
| best single Kimi | 247/254 | 0 | 0 |
| MiniMax general + Kimi code | 246/254 | 0 | 1 |
| MiniMax primary + Kimi objective fallback | 246/254 | 0 | 1 |
| objective two-model selector | 247/254 | 0 | 0 |
| deterministic + Kimi | 253/254 | 6 | 0 |
| maximum objective ensemble | 253/254 | 6 | 0 |

Same-model Kimi repair and cross-model MiniMax repair each triggered on 24
proof-backed literal cases and repaired only 18; the deterministic proof handled
24/24. Kimi P5 tested final serialization and was dominated by P3. Two-model
selection changed three host-ranked answers but produced no net gain. More calls
were therefore rejected unless an objective selector existed.

Fresh sealed results reversed the nonsealed routed ordering: the frozen
MiniMax-general/Kimi-code candidate won 119/136. It is the release architecture.
Gemma architectures G0-G5 and heterogeneous H3-H6 are access-blocked, not
silently degraded.
