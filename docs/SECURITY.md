# Security

## Secrets and authorization

- Keep `FIREWORKS_API_KEY`, `FIREWORKS_BASE_URL`, and `ALLOWED_MODELS` in runtime
  environment variables.
- Never commit `.env`, API keys, authorization headers, private keys, or model weights.
- Treat endpoint visibility as discovery only; production authorization comes exclusively
  from runtime `ALLOWED_MODELS`.
- Preserve injected model IDs exactly and never add a local fallback ID.

## Provider boundary

- All remote calls go through `tokentriage/providers/fireworks.py`.
- Unit tests use dependency injection and mocks; they do not make live provider calls.
- Provider errors are sanitized before they reach diagnostics.
- A retry can use only another ID from the same runtime registry.

## Input and deterministic execution

- Benchmark input is untrusted.
- Production arithmetic execution accepts only a bounded AST subset of numeric literals,
  signs, parentheses, addition, subtraction, multiplication, and division.
- Calls, names, imports, attributes, non-finite results, division by zero, and oversized
  expressions are rejected.
- Benchmark Python validators are test tooling, not a general-purpose sandbox.

## Image boundary

The submitted Docker image excludes credentials, `.env`, static allowlists, exact model
IDs, benchmark keys, reports, generated output, Git metadata, local paths, and model
weights. Its public digest is recorded in [SUBMISSION.md](SUBMISSION.md).
