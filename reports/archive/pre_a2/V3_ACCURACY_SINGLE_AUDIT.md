# V3 Accuracy-Single Audit

Date: 2026-07-10

## Repository state

- Branch/commit at resume: `main` / `1a244e9`.
- Remote: `git@github.com:Futurecontingents/-tokentriage-agent.git`.
- The local baseline is ahead of `origin/main`; the V3 work remains uncommitted.
- `tokentriage/models/__init__.py`, `local_gguf.py`, and `local_llm.py` are
  tracked and importable. `.gitignore` correctly ignores root `/models/` weight
  artifacts without hiding `tokentriage/models/` source. `.dockerignore` also
  excludes root model weights.

## Confirmed pre-V3 root causes

1. `fallback_best_local` could return a candidate that had already failed the
   policy/verifier gate.
2. Remote output was returned and cached even when validation was not accepted.
3. The provider collapsed error detail into a generic unavailable error.
4. Eval required `--allow-remote`, making `ALLOW_REMOTE=true` insufficiently
   visible and allowing a local-only-looking run to be misread as remote.
5. Category aliases were incomplete and duplicated across code paths.

## V3 changes

- Added canonical aliases, answer-contract inference, conservative parser,
  structural validators, formal deterministic whitelist, and sanitized JSONL
  diagnostics.
- `ACCURACY_MODE=true` never invokes local GGUF, local drafting, or Gemma.
- Validated remote attempts are limited to two; invalid/rejected candidates are
  not returned or cached.
- Model selection uses the first `FIREWORKS_MODEL_RANKING` entry present in
  `ALLOWED_MODELS`, otherwise the first allowed ID. Strict mode rejects an
  explicit out-of-allowlist model.

## Remaining risks

No credentialed Fireworks request was authorized, so real provider availability,
model quality, latency, and ranking are still unknown. The Linux image result is
reported separately in `V3_ACCURACY_SINGLE_BUILD.md`.
