# M9 Release File Classification

Audited branch: `codex/emergency-accuracy-architecture` at `76217bc`.
No path was reset, cleaned, restored, or discarded.

## Production-required

- `.dockerignore`, `.env.example`, `Dockerfile`
- `configs/fireworks_model_registry.json`
- `tokentriage/answer_contract.py`, `tokentriage/code_execution.py`,
  `tokentriage/config.py`, `tokentriage/features.py`,
  `tokentriage/model_registry.py`, `tokentriage/quantity_solver.py`,
  `tokentriage/router.py`, `tokentriage/providers/fireworks.py`, and
  `tokentriage/local_solvers/deterministic.py`

## Test-required

- Modified: `tests/test_accuracy_contracts.py`, `tests/test_benchmark_validators.py`,
  `tests/test_fireworks_experiment.py`, `tests/test_quantity_solver.py`,
  `tests/test_router.py`, `tests/test_runtime_output.py`, `tests/test_solvers.py`,
  `tests/test_specialist_prompts.py`
- New: `tests/test_code_execution.py`, `tests/test_emergency_exact_tools.py`,
  `tests/test_explicit_json_fields.py`, `tests/test_model_registry.py`
- `scripts/benchmark_fireworks_models.py` and
  `benchmarks/emergency_accuracy/*.json`: test-only replay fixtures and the
  harness asserted by the tracked suite. They are excluded by `.dockerignore`
  and must never enter the runtime image.

`tokentriage/benchmark_validators.py` is evaluator-only support and must not be
copied into the image, even though its modified test coverage may remain in a
source commit.

## Documentation-required

- `CHANGELOG.md`, `PLANS.md`, `README.md`, `docs/ARCHITECTURE.md`,
  `docs/DECISIONS.md`, `docs/EVAL_REPORT.md`, `docs/RUNBOOK.md`, and
  `docs/TASKS.md`
- This report and all `reports/M9_*.md` reports created for release review.
- `reports/M9_CERTIFICATION_MATRIX.json` is the frozen machine-readable
  25-case specification. `scripts/run_m9_allowlist_matrix.py` is the
  credential-free harness for its seven allowlist/rejection cases; both are
  release-evidence tooling and are excluded from the runtime image.

## Research-only or generated; remain untracked

- `scripts/audit_fireworks_endpoint.py` and
  `scripts/generate_fresh_hidden_like_suite.py`: research harnesses.
- `reports/COMPETITOR_*`, `reports/EMERGENCY_*`, `reports/FIREWORKS_*`,
  `reports/FRESH_HIDDEN_LIKE_VALIDATION.md`, `reports/GEMMA_*`, and
  `reports/MULTI_MODEL_*`: experiment ledgers and historical evidence.
- `output/**`: generated evaluator inputs, expected answers, responses,
  diagnostics, provider usage, and temporary artifacts; remain untracked.

No credentials, model downloads, GGUF files, cached provider responses, or
benchmark expected answers are eligible for staging.

On 2026-07-11, all classified research-only files were preserved outside this
repository under `/tmp/tokentriage-m9-research-archive-20260711211216` before
the clean Git-archive build. The archive is not part of the release candidate.
The executed matrix's raw case inputs, public outputs, and diagnostics remain
outside Git under `/tmp/m9-43443be-certification-20260711214105`.
