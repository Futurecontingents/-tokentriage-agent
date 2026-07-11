# Track 1 model tournament

Callable current models were evaluated with matched temperature-zero prompts.
Gemma variants were inaccessible and are not assigned simulated scores.

| Model/profile | Validation | OOD | Contracts | Aggregate | Tokens |
|---|---:|---:|---:|---:|---:|
| MiniMax M3 P0 | 110/112 | 70/70 | 66/72 | 246/254 | 42,136 |
| Kimi K2P7 Code P3 | 111/112 | 70/70 | 66/72 | 247/254 | 17,121 |

Kimi was the strongest single nonsealed model. Its only advantage over MiniMax
was one algebra task; MiniMax had no unique correct task on these suites. The
fresh seal changed the architectural decision: routing general work to MiniMax
and classifier-selected code to Kimi reached 119/136 versus Kimi direct at
113/136.

No provider errors or truncations occurred in validation/OOD/contracts.
