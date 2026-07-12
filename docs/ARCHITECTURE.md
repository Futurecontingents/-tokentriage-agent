# Architecture

## Production identity

Production is frozen to commit `53c4f850b91378719264cc04c40ee6361cf8a3ea`
and image `futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64`.
Later A6/A6.1 code is not part of this architecture.

## Runtime flow

```text
strict input normalization
  -> early fallback output initialization
  -> prompt-only task classification
  -> proof-backed deterministic solver and verifier
  -> one authorized Fireworks call when unresolved
  -> string-answer normalization
  -> atomic per-task checkpoint
  -> final schema verification
```

The router owns every escalation. Solvers never call Fireworks. Cache is
disabled in the release profile, so accepted answers cannot be contaminated by
prior evaluator tasks.

## Stable routing policy

- Exact deterministic solvers run only when all relevant prompt content is
  consumed and their verifier accepts the result.
- Kimi K2P7 Code (`accounts/fireworks/models/kimi-k2p7-code`) handles prompt-
  classified code debugging and code generation.
- MiniMax M3 (`accounts/fireworks/models/minimax-m3`) handles general,
  uncertain, factual, logic, math, NER, sentiment, and summarization work.
- The desired role is intersected with the runtime `ALLOWED_MODELS`; an unknown
  or unauthorized ID is never silently substituted.
- The remote policy is one attempt, temperature zero, minimal P0 instruction,
  reasoning disabled, plain-text response mode, and a universal 220-token cap.
- Format repair, alternate-model repair, adaptive resampling, adjudication,
  semantic NER, local GGUF, and Gemma judging are disabled.

The provider prompt is intentionally short: `Solve the task exactly as
requested.` The original task prompt is supplied as user content. Public output
normalization enforces a string `answer` regardless of provider scalar type.

## Output-safe lifecycle

`tokentriage/runtime.py` writes an ordered fallback result for every valid input
before remote work begins. Each successful task replaces one row through an
atomic temporary-file rename. Per-task exceptions preserve the prior row, while
task/global deadlines and a 30-second finalization reserve prevent work from
consuming the output window. The final writer revalidates the `task_id` +
string-`answer` contract.

## Container profile

- platform: `linux/amd64`
- base: `python:3.11-slim`
- entrypoint: `python -m tokentriage.main`
- input/output: `/input/tasks.json` and `/output/results.json`
- evaluation envelope used in certification: 4 GB memory, 2 CPU, 600 seconds
- task/global/finalization timing: 110 / 570 / 30 seconds
- Fireworks connect/read timeout: 5 / 25 seconds

Only runtime Python modules and `requirements.txt` are copied into the stable
image. Tests, reports, benchmark keys, model files, local output, and `.env` are
excluded by `.dockerignore` and the explicit Dockerfile copy list.

## Research boundary

A6 added dynamic answer-contract caps and expanded Kimi routing; A6.1 added a
narrow code-generation classifier correction. Their local results remain
valuable experiments, but A6.1 failed the competition gate. They are documented
in registries and the paper and are not enabled in production.
