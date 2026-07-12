# Final Public Security Audit

Date: 2026-07-12
Scope: all files added or changed for the stable public reconstruction.

## Policy

The public tree and Docker context must exclude API keys, `.env`, raw
authorization headers, private/sealed expected-answer keys, private competition
answers, machine-specific absolute paths, raw provider responses, temporary
Docker output, and model weights.

## Port decisions

- No `benchmarks/**/key.restricted.json`, rubric/keys directory, sealed answer,
  raw provider output, or failure-pool artifact was ported from the research branch.
- The paper source was scanned before reuse and rewritten from aggregate data.
- Research reports containing machine-specific paths or local env sourcing were not
  copied; portable final reports replace them.
- `.env`, `output/`, `models/`, `*.gguf`, caches, and local build products remain
  ignored or excluded by the stable `.dockerignore`.
- Docker uses an explicit runtime module copy list and contains no research data.

## Final scan results

The final pre-commit scan found no credential values, private keys, machine-
specific absolute paths, raw authorization values, restricted-key files, raw
provider artifacts, or tracked model weights in the publication set. Local
`.env` and five GGUF files exist only as ignored workstation files and were not
staged. The only expected-answer fixtures added are synthetic, manually authored
development/validation tests from the stable commit; no sealed or competition
answer key was ported. Expected documentation mentions of variable names such
as `FIREWORKS_API_KEY` and “authorization headers” are policy text, not values.

The stable Docker rebuild transferred 161.11 kB of explicitly filtered context
and reproduced manifest digest
`sha256:7a90a20b319404c415fe05d7b6ebe52d4131e63cc8bb7d08dbc07ca717dfdb16`.
