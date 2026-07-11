# Ultimate Accuracy-Token Pareto Frontier

| Candidate | Sealed accuracy | Estimated correct/19 | Calls/19 | Tokens/19 | Local coverage | Runtime/19 | RAM |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZERO_PYTHON_LOCAL_V1 | 0/96 | 0.0 | 0 | 0 | 0% accepted | <1s | <0.1 GB |
| CONTROL_MM_KIMI_V1 | 72/96 | 14.25 | 19 | 3762 | 0% on seal | 21.4s | production no-model |
| HYBRID_P0_GATE_V1 | 86/96 | 17.02 | 19 | 3804 | 0% on seal | 23.2s | production no-model |

No credible zero-token or <=2,500-token architecture passes the observed gate.
The hybrid is the <=4,000 aggregate and maximum-accuracy Pareto winner.
