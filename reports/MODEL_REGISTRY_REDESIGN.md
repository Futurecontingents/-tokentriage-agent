# Model Registry Redesign

Date: 2026-07-13
Branch: `codex/generalization-tournament`
Scope: runtime discovery and selection only

## Outcome

The executable Fireworks registry is now built entirely from
`Settings.allowed_models`, parsed from evaluator-injected `ALLOWED_MODELS`.
No static file or locally selected model ID participates in authorization or
selection.

No model was called, benchmarked, deployed, or submitted during this change.

## Removed assumptions

- Deleted `configs/fireworks_model_registry.json`.
- Removed production loading of `MODEL_REGISTRY_PATH`.
- Removed `FIREWORKS_MODEL` as a default/override source.
- Removed `FIREWORKS_MODEL_RANKING` and configured priority selection.
- Removed `FIREWORKS_SECONDARY_MODEL`; alternate selection is dynamic.
- Removed the short/full ID compatibility map and request-ID rewriting.
- Removed named-family prompt branching.
- Generalized the optional judge so it selects a runtime capability model and
  does not require a particular family.

Legacy environment variables are ignored by current `Settings`; they cannot add
or prioritize a model. Historical reports can still mention the exact models
that were actually measured, but those records are not executable configuration.

## New design

```text
runtime ALLOWED_MODELS
  -> tolerant scalar/list parser
  -> trim empty entries and exact duplicates
  -> preserve every remaining ID exactly
  -> infer soft ID-derived capabilities
  -> select by task capability
  -> validate selected ID is in the runtime registry
  -> send the exact injected ID to Fireworks
```

The immutable `RuntimeModelRegistry` records each exact ID and a capability set.
Every ID receives `general`. Recognized tokens may add:

- `reasoning`
- `code`
- `cheap`
- `strong`
- `gemma`
- `kimi`
- `minimax`

Family labels are descriptive hints, not authorization and not required for
selection. An unknown future ID remains a valid general model.

## Selection behavior

| Task type | Preferred capabilities |
|---|---|
| code debugging/generation | code, strong, reasoning, general |
| math/logic | reasoning, strong, general |
| factual QA | strong, reasoning, general |
| summarization | strong, general, reasoning |
| sentiment/NER/formatting | cheap, general, strong |
| unknown | strong, reasoning, general |

Selection is deterministic and independent of allowlist ordering. Capability
matches are ranked first; the case-folded exact model ID is the final tie-break.
A code specialist receives a penalty on non-code/non-reasoning tasks when a
general alternative is available.

Alternate-model repair or model-specific failover uses the same registry with
the current model excluded. With only one model, no alternate is attempted.

## Compatibility cases

- **One model:** selected for every remote task, including an unknown ID.
- **Two models:** capability selection chooses a primary and can choose the other
  as a dynamic alternate.
- **Ten models:** all unique IDs are preserved and participate in selection.
- **Reordered input:** selection is unchanged for the same set of IDs.
- **Duplicate IDs:** the first occurrence is retained; later exact duplicates
  are discarded.
- **Empty input:** remote execution is unavailable before any request.
- **Unknown future model:** retained with `general` capability.

## Production integration

The final A2 router uses the registry to select its semantic parser and any bounded
retry parser. Remote access remains provider-centralized, deadline-bounded, and
output-safe. Public output is exactly `task_id` plus string `answer`.

## Remaining limitations

- ID-token inference is heuristic; it cannot establish actual quality, price,
  context length, structured-output support, or endpoint health.
- A misleading model name can receive an imperfect capability label.
- `ALLOWED_MODELS` authority does not prove every injected ID is operational;
  provider errors still use existing bounded fallback behavior.
- Order-independent lexical tie-breaking is deterministic but not a quality
  ranking when two models have identical inferred capabilities.
- Capability inference remains a heuristic and does not establish hidden accuracy.
