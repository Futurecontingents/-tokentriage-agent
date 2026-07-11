# C0 output-safe configuration

The image bakes the profile below, so the submission UI needs only the official
Fireworks variables. `FIREWORKS_MODEL` remains optional and must be in
`ALLOWED_MODELS`.

| Setting | Effective value |
|---|---|
| `INPUT_PATH` | `/input/tasks.json` |
| `OUTPUT_PATH` | `/output/results.json` |
| `INCLUDE_DEBUG_METADATA` | `false` |
| `RUN_MODE` | `remote_all` |
| `ALLOW_REMOTE` | `true` |
| `ACCURACY_MODE` | `false` |
| `STRICT_ALLOWED_MODELS` | `true` |
| `MAX_REMOTE_ATTEMPTS` | `1` |
| `FIREWORKS_PROMPT_STYLE` | `strict_final` |
| `FIREWORKS_REASONING_MODE` | `none` |
| `FIREWORKS_RESPONSE_MODE` | `contract_native` |
| provider request temperature | `0.0` |
| `ENABLE_CATEGORY_PROMPTS` | `false` |
| `ENABLE_SEMANTIC_NER` | `false` |
| `ENABLE_FORMAT_REPAIR` | `false` |
| `ENABLE_ADAPTIVE_RESAMPLING` | `false` |
| `ENABLE_ADJUDICATION` | `false` |
| `PRESERVE_REMOTE_CANDIDATE` | `true` |
| `DISABLE_CACHE` | `true` |
| `LOCAL_MODEL_ROLE` / `LOCAL_MODEL_PROVIDER` | `disabled` |
| `ENABLE_LOCAL_GGUF` / `GEMMA_JUDGE_ENABLED` | `false` |

`PRESERVE_REMOTE_CANDIDATE` is the only new switch because no prior setting
represented the measured direct-control behavior. After parsing, the router
records contract validation. A valid answer follows the normal route; a
nonempty invalid answer is retained as the sole direct C0 candidate and is not
cached. Provider/configuration/timeout failures retain the output-safe typed
fallback. Cache identity includes run mode, prompt/response/reasoning modes,
attempt count, preservation/repair/resampling/adjudication choices, local path
state, semantic state, model, and contract.

Per-call bounds remain 5 s connect plus 45 s read. Task/global/finalization
bounds remain 110/570/30 seconds.
