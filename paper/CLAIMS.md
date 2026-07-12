# Claim map

| Public claim | Canonical evidence | Classification |
|---|---|---|
| Production is commit `53c4f850b91378719264cc04c40ee6361cf8a3ea` | Git object and stable reconstruction report | `UNIT_TEST_RESULT` |
| Stable image is `futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64` | registry config/history and reconstruction report | `CONTAINER_SMOKE` |
| Stable digest is `sha256:7a90a20b319404c415fe05d7b6ebe52d4131e63cc8bb7d08dbc07ca717dfdb16` | registry inspection | `CONTAINER_SMOKE` |
| Stable competition observation is about 17/19 and 6,033 tokens | `research/data/evidence_registry.csv` EV001 | `HISTORICAL_COMPETITION_OBSERVATION` |
| Stable local seal is 86/96 and 19,220 tokens | EV002 and historical `ULTIMATE_SEALED_RESULTS.md` | `SEALED_LOCAL_EVALUATION` |
| Stable reliability record is 330/330 tests, 18/18 output safety, 16/16 profiles | EV004--EV006 | test and smoke evidence |
| A0 is 115/128 and 25,798 tokens | EV007 | `SEALED_LOCAL_EVALUATION` |
| A6 is 119/128 and 23,634 tokens | EV008 | `SEALED_LOCAL_EVALUATION` |
| A6.1 is 119/128 and 24,140 tokens | EV009 | `OPENED_SEAL_REGRESSION` |
| A6.1 failed the competition gate and was not promoted | EV010 and research-port audit | `UNVERIFIED_HISTORICAL_RECORD` |
| M9's 77/77 was a consumed diagnostic and not production | EV011 | `DIAGNOSTIC_LOCAL_EVALUATION` |
| Gemma was access-constrained and has no quality score | EV025 | `MODEL_ACCESS_PROBE` |

The claim validator rejects A6.1-as-production language, A6.1 gate-passing
language, officialization of the local 92.97%, Gemma-as-final language, stable
image/tag drift, and registry/table contradictions.
