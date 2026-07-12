# Final Architecture Decisions

Pre-submission ADRs are preserved in
[`docs/archive/PRE_SUBMISSION_DECISIONS.md`](archive/PRE_SUBMISSION_DECISIONS.md). The
decisions below define the submitted release.

## ADR-024 — Runtime `ALLOWED_MODELS` is authoritative

**Status:** accepted

The production registry is built only from evaluator-injected `ALLOWED_MODELS`. Exact IDs
are preserved, duplicates and empty values are removed, and soft capabilities are inferred
without granting authorization. Static registries, endpoint discovery, configured default
models, compatibility rewrites, and local rankings cannot add an ID.

Consequences:

- one, many, reordered, duplicate, and unknown future model IDs are safe;
- an empty registry fails closed before network inference;
- MiniMax, Kimi, and Gemma family detection is advisory capability metadata only; and
- a local `.env` is development configuration, never evaluator evidence.

## ADR-026 — A2 is the submitted architecture

**Status:** accepted and submitted

A2 uses one runtime-selected semantic parser, a compact structured graph, deterministic
local execution, contract verification/normalization, and atomic non-empty output. A
retryable provider failure may trigger one additional A2 parser attempt using the next
allowed parser-capable ID when available.

The submitted profile disables remote critics, judges, verifiers, repairs, adjudication,
local GGUF, semantic NER, and the experimental super-router path.

Submitted artifact:

```text
futurecontingents/tokentriage-agent:final@sha256:7aa408f8e39d4559ca69ca71b83e75d04f3b4f01ab24ce38e2191004bd8909fc
```

## ADR-027 — Historical research is archived, not production

**Status:** accepted

Retired A0/A1/A3/A4/A5/A6/M9, local-model, super-router, and earlier tournament reports
remain available for provenance under `reports/archive/`. They are removed from the
release landing path and clearly labeled historical. No archived result, model ID, prompt,
or TODO changes the submitted runtime.

Measured, estimated, and historical evidence must remain separate in public claims.
