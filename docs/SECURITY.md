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
- Do not execute arbitrary code from tasks unless a sandbox policy is implemented.
- The initial code solver does syntax checks only; deeper execution must be explicitly sandboxed.
