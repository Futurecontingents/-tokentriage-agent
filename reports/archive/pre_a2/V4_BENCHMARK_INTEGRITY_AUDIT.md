# V4 Benchmark Integrity Audit

Date: 2026-07-10

## Measured repository facts

- `main` is clean at `d55cfa1`; V3 A0–A5 artifacts and prior image tags are
  preserved.
- All five local GGUF files exist and their SHA-256 values match the supplied
  manifest.
- The repository-local `.env` has a Fireworks key/base URL and exactly one
  currently allowlisted model: `accounts/fireworks/models/kimi-k2p6`.
- `llama_cpp` is installed locally. Prior backend evidence proves that Phi can
  load and generate on this host, but does not establish answer quality.

## Existing benchmark inventory

| Fixture | Tasks | Categories | Integrity status | Suitable use |
|---|---:|---|---|---|
| `local_model_benchmark_tasks.json` | 121 | 11, balanced at 11 each | Unique IDs/prompts; synthetic; no preserved holdout split | Legacy broad development proxy only |
| `hard_model_benchmark_tasks.json` | 80 | 8, balanced at 10 each | Unique IDs/prompts; omits factual QA, arithmetic, sentiment | Stress/holdout candidate after template audit |
| hard-32 / hard-16 | 32 / 16 | 8 | Literal prefixes of hard-80 | Smoke only; never independent validation |

The current fixtures do not by themselves satisfy V4’s requirement for a broad,
template-disjoint development/holdout design. In particular, hard-80 omits three
capability areas and the legacy 121 fixture has no immutable holdout split.

## Validator and scoring findings

- The benchmark validator supports numeric, label, JSON containment, constrained
  summary, code-output, Python-function, regex, and any-of checks.
- `json_contains` intentionally accepts a required subset rather than an exact
  object, so it measures structural/semantic containment, not strict serialized
  equality.
- `numeric_exact` extracts a numeric span from prose; this is appropriate for a
  numeric task validator but must be reported separately from output-contract
  validity.
- Code-function tests run in a restricted AST/builtin environment with an alarm
  timeout. They are stronger evidence than a syntax-only check but remain local
  proxy tests.

## Leakage and execution-boundary findings

- No benchmark task ID or `hard-` identifier was found in production solver
  code. Existing deterministic solvers are category/pattern based.
- The V3 direct Fireworks benchmark bypasses router, cache, deterministic
  solvers, and local models; this is the correct boundary for provider studies.
- The current local strategy benchmark likewise bypasses router and cache, but
  uses one generic raw-completion prompt for all GGUF models. It is not yet a
  correct-chat-template comparison and will be treated only as a baseline.
- Sourcing the real `.env` before `pytest` exposes a test-isolation defect:
  mocked provider tests inherit its explicit `FIREWORKS_MODEL` and fail before
  the fake request. V4 tests must neutralize ambient provider environment.

## V4 control rules

1. Generate explicit development and untouched-holdout fixtures from disjoint
   templates and keep all expected answers outside runtime input.
2. Benchmark each backend directly against identical task records; record raw
   output, parser result, structural validity, strict validator result, timeout,
   truncation, and model/runtime telemetry separately.
3. Never use fixture IDs, expected answers, or benchmark-specific prompts in
   production router decisions.
4. Treat 100% on a generated suite as a local signal only; hidden leaderboard
   accuracy remains unmeasured until a future authorized submission.
