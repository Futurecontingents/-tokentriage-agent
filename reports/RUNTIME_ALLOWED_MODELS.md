# Runtime `ALLOWED_MODELS`

Date: 2026-07-13

## Contract

The evaluator-injected `ALLOWED_MODELS` value is the sole source of remote model
IDs. Current source code does not infer authorization from endpoint visibility,
public catalogs, local `.env` files, previous experiments, or static registries.

The parser accepts common runner representations:

- one scalar ID;
- comma-, whitespace-, or newline-delimited IDs;
- JSON arrays;
- Python-style quoted lists retained for legacy runner compatibility.

Empty values, `null`/`None`, and exact duplicates are removed. Other nonempty
strings are preserved exactly and in first-occurrence order.

## Runtime examples

These examples are synthetic and do not claim organizer authorization:

```text
ALLOWED_MODELS=runtime/models/general-large
```

```text
ALLOWED_MODELS=runtime/models/general-large,runtime/models/future-code-pro
```

```text
ALLOWED_MODELS=["new-provider/models/alpha", "new-provider/models/beta"]
```

## Authorization invariant

For every provider request:

```text
requested model ID must be an exact member of parsed ALLOWED_MODELS
```

The provider does not prepend an account path, map a short ID, choose an
endpoint-visible substitute, or fall back to a repository default. Internal
task overrides are used only for a dynamically selected alternate already in
the same runtime registry.

## Capability inference

Capability labels are derived from tokens in each ID. They are soft routing
hints only:

| Label | Purpose |
|---|---|
| `general` | universal fallback; assigned to every runtime ID |
| `reasoning` | preferred for math and logic |
| `code` | preferred for debugging and generation |
| `cheap` | preferred for compact classification/extraction work |
| `strong` | preferred for broad or uncertain tasks |
| family labels | descriptive categories for recognized ID families |

An unfamiliar ID receives only `general` and remains selectable. The registry
never rejects a model because its name is new.

## Failure behavior

- Missing/empty `ALLOWED_MODELS`: controlled remote-unavailable result; no call.
- Model override outside the runtime list: rejected before network access.
- One allowed model: use it; a retryable failure may retry that same authorized model once.
- Provider rejects an allowed model: apply the bounded A2 retry policy; use a distinct
  runtime-selected alternate when available.
- No credentials or base URL: controlled remote-unavailable result; no call.

## Operational guidance

Do not add model IDs to `.env.example`, Dockerfiles, configs, or source defaults.
Do not set local model ranking/default/secondary variables. To reproduce an
evaluation, archive a sanitized presence manifest and the non-secret runtime
IDs separately from public output, while never persisting credentials.

No current organizer allowlist is asserted by this report. The implementation
will consume whatever exact value the evaluator injects at runtime.
