# Security

## Secrets

- Store Fireworks keys in environment variables only.
- Never commit `.env`.
- Never paste real keys into docs, tests, issues, or prompts.
- Redact provider errors if they include request headers.

## Remote calls

- Unit tests must not make live remote calls.
- Use dependency injection and mocks for provider behavior.
- Keep `ALLOW_REMOTE=false` for local tests unless intentionally running integration tests.

## Input handling

- Treat benchmark tasks as untrusted input.
- Do not execute arbitrary code from tasks in the production router unless a sandbox policy is implemented.
- Benchmark Python-function validators use AST checks, a small builtins allowlist,
  and a timeout for synthetic local benchmark candidates. Treat this as benchmark
  tooling, not a general-purpose security sandbox.
- The production code solver keeps execution-free syntax and pattern checks unless
  a stronger sandbox is added and documented.
