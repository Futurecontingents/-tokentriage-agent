# Track 1 implementation notes for Codex

## Must preserve

- `/input/tasks.json` default input path.
- `/output/results.json` default output path.
- Minimal output: `id`, `answer`.
- Debug metadata behind a flag.
- Fireworks usage through provider only.

## Common high-value improvements

1. Better math word-problem parser.
2. Code verifier with syntax and sandboxed tests.
3. Local Gemma backend.
4. Remote JSON repair retry.
5. Route logs for threshold tuning.
6. Eval dataset expansion.
