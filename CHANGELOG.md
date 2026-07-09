# Changelog

All notable user-visible changes should be documented here.

## Unreleased

- Rewrote submission-facing documentation in English and added `docs/SUBMISSION.md`.
- Documented the credentialed Fireworks `remote_all` baseline on `examples/tasks.json`: model `accounts/fireworks/models/kimi-k2p6`, 6 remote calls, 1115 provider tokens, 1/6 exact-match accuracy.
- Clarified that local fixture results are not hidden leaderboard results and should not be used to claim deterministic solvers are generally stronger than LLMs.
- Added `examples/tasks_extended.json` with 45 synthetic local eval tasks.
- Expanded deterministic solver coverage for percentages, same-unit math, simple word problems, formatting transforms, sentiment negation, NER spans, extractive summaries, constrained Python diagnostics/output, tiny known-fact QA, and simple logic patterns.
- Added eval support for `expected_answer` fixture labels.
- Added centralized route policy defaults with optional JSON override.
- Added failure analysis and calibration eval reports.
- Added optional eval metrics JSON and per-task decision JSONL outputs.
- Added deterministic token accounting with provider usage parsing when remote usage is available.
- Added `router`, `local_only`, and `remote_all` runtime/eval modes.
- Hardened Fireworks provider configuration, model selection, JSON-only prompting, and missing-env errors.
- Aligned public Track 1 result JSON with the official `task_id`/`answer` output contract.
- Updated example tasks to use official `task_id` identifiers while preserving legacy input aliases for local fixtures.

## 0.1.0 — Initial scaffold

- Added local-first routing architecture.
- Added deterministic solvers for simple math, sentiment, NER, summarization, and formatting tasks.
- Added verifier/confidence gate.
- Added Fireworks OpenAI-compatible provider wrapper.
- Added Dockerfile, tests, examples, and AI-first Codex documentation.
