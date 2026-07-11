# Actual Track 1 model access

Probe artifact: ignored `output/track1_rebuild/model_probes.jsonl`. The endpoint
catalog returned seven historical IDs, but direct current-model probes produced:

| Documented model | Short form | Full form | Endpoint list | Structured | Production viability |
|---|---|---|---|---|---|
| MiniMax M3 | HTTP 404 | HTTP 200 | not listed | success | viable through proven full-path compatibility |
| Kimi K2P7 Code | HTTP 404 | HTTP 200 | not listed | success | viable through proven full-path compatibility |
| Gemma 4 31B IT | HTTP 404 | HTTP 404 | not listed | unavailable | `GEMMA_RUNTIME_BLOCKED` |
| Gemma 4 26B A4B IT | HTTP 404 | HTTP 404 | not listed | unavailable | `GEMMA_RUNTIME_BLOCKED` |
| Gemma 4 31B NVFP4 | HTTP 404 | HTTP 404 | not listed | unavailable | `GEMMA_RUNTIME_BLOCKED` |

Successful responses exposed normal chat `choices` and `usage` schemas with
prompt/completion/total token fields. No response text, credential, header, or
secret-bearing payload is committed.

Production authorization still comes only from runtime `ALLOWED_MODELS`. The
two short/full mappings are bijective and tested; no Gemma or arbitrary prefix
mapping is permitted.
