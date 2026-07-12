# Super Router Stable Baseline Audit

Date: 2026-07-12

Research base: `2bf24c983b827150cd73a4f5b33dcc4ff464a696` (`origin/main`)

Stable production source: `53c4f850b91378719264cc04c40ee6361cf8a3ea`

Stable image: `futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64`

## Audit status

The current `origin/main` runtime source referenced by `Dockerfile` is byte-equivalent to
the stable production commit: `git diff 53c4f85..HEAD -- Dockerfile tokentriage
requirements.txt` is empty. Documentation and research registries have advanced since
the production commit, but the executable production tree has not.

This audit reconstructs the stable runtime before any super-router implementation. It
does not reproduce the historical competition score because the exact leaderboard
export and hidden tasks are not archived. The historical approximately 17/19 result and
6,033 provider-token total therefore remain
`HISTORICAL_COMPETITION_OBSERVATION`, not fresh evidence.

## Runtime contract

- Input is a top-level ordered JSON array at `/input/tasks.json`.
- Production requires each row to contain a nonempty `task_id` and a `prompt`.
- The normalizer can recognize legacy keys, but `tokentriage.main` disables legacy
  wrappers and requires `task_id` for the production entrypoint.
- Duplicate task IDs are preserved as ordered rows; there is no task-ID-based routing or
  answer selection.
- Output is atomically written to `/output/results.json` as an ordered JSON array with
  exactly `task_id` and string `answer` in public mode.
- Non-string candidate answers are serialized onto the string-only public boundary.
- Route, confidence, model, proof, token use, and diagnostics are excluded unless an
  explicit debug or separate diagnostics path is used.

## Classification and contract inference

`tokentriage/features.py` performs prompt-only classification after normalizing any
explicit local fixture type. Production runtime inputs expose only `task_id` and
`prompt`, so evaluator category metadata is not a routing dependency. The classifier
covers math, logic, code debugging, code generation, factual QA, sentiment, NER,
summarization, formatting, and unknown.

`tokentriage/answer_contract.py` separately infers structural contracts including
labels, scalar types, lists, JSON objects/arrays, code, and constrained prose. The
contract parser extracts label sets and selected length constraints. Existing
verification is primarily structural; it must not be interpreted as broad semantic
correctness proof.

## Stable routing flow

```text
strict input normalization
  -> initialize durable fallback rows
  -> prompt-only classification and contract inference
  -> exact cache lookup (disabled in the release profile)
  -> proof-backed safe deterministic solver
  -> structural/domain verification
  -> one authorized Fireworks request when unresolved
  -> answer normalization
  -> atomic per-task checkpoint
  -> final pending-row conversion and schema verification
```

The router exclusively owns escalation. No solver calls a provider. All Fireworks
requests pass through `tokentriage/providers/fireworks.py`.

## Existing deterministic routes

The source contains deterministic engines for arithmetic and constrained quantity
problems, literal/JSON formatting, small factual mappings, narrow finite logic forms,
sentiment patterns, source-span NER, extractive summaries, bounded code output, and
small code-generation/debugging patterns. In stable accuracy mode only candidates from
the formal safe whitelist may bypass remote inference, and acceptance additionally
requires:

- `safe_proof` metadata;
- `entire_input_consumed` metadata;
- a known inferred contract; and
- successful independent validation.

Historical selective evidence is 4/4 accepted quantity cases and 24/24 accepted
explicit-literal cases. These are accepted-set precision diagnostics, not broad
coverage or hidden-accuracy estimates.

## Remote routing and allowlist behavior

The stable image uses prompt-classified role routing:

- MiniMax M3 for general, uncertain, factual, logic, math, NER, sentiment, and
  summarization tasks;
- Kimi K2P7 Code for code debugging and code generation.

The provider intersects role selection with exact evaluator-supplied
`ALLOWED_MODELS`. Clearly non-chat modalities are excluded. It does not authorize a
model merely because the endpoint exposes it. A missing credential, base URL,
allowlist, or usable allowlist intersection produces a controlled remote-unavailable
path. Known short/full compatibility aliases are request mappings only; they do not
expand authorization.

The stable prompt policy is `ultimate_p0` (`Solve the task exactly as requested.`),
reasoning is disabled, response mode is plain text, temperature is zero, and all
contract classes use a 220-token completion cap.

## Attempts, repair, caching, and deadlines

- Stable maximum remote attempts: one.
- Provider retry/alternate model repair: disabled.
- Format repair: disabled.
- Adaptive resampling and adjudication: disabled.
- Semantic NER, local GGUF, and Gemma judge: disabled.
- Cache: disabled.
- Provider connect/read timeouts: 5/25 seconds.
- Per-task/global/finalization settings: 110/570/30 seconds.

The runtime scheduler estimates bounded primary-call latency, stops starting work when
future calls or finalization would be endangered, and gives final output durability
priority over optional work.

## Output-safe lifecycle

Before inference, `runtime.run_tasks` writes one schema-valid fallback row for every
task. Each successful task replaces its row through a flushed, fsynced temporary file
and atomic rename. Task exceptions preserve the initialized row and do not terminate
the batch. Remaining pending rows are converted to safe failures before the final
write. Provider failures are categorized and sanitized; credentials and raw
authorization data do not enter public output.

## Docker boundary

The stable image uses `python:3.11-slim`, runs as `linux/amd64`, and enters through
`python -m tokentriage.main`. The Dockerfile copies only `requirements.txt` and an
explicit runtime module set. `.dockerignore` excludes tests, benchmarks, reports,
scripts, docs, outputs, `.env`, Git metadata, caches, and model weights. Recorded
stable-image facts are:

- digest: `sha256:7a90a20b319404c415fe05d7b6ebe52d4131e63cc8bb7d08dbc07ca717dfdb16`;
- compressed size: 46,617,881 bytes;
- certification envelope: 4 GB RAM, 2 CPU, 600 seconds;
- release-time checks: 330/330 tests, 18/18 output-safety profiles, and 16/16
  Docker routing profiles.

Those release-time counts are historical certification evidence. A fresh source run
from this worktree on Python 3.13.5 passed 339/339 tests. A credential-free local-only
smoke on `examples/tasks.json` produced six ordered rows, zero remote calls, three
nonempty deterministic answers, and 3/6 strict fixture matches. That smoke validates
the current source and IO path; it does not reproduce remote or competition quality.

## Stable strengths

- Exact production/source identity is reconstructible.
- Public IO and atomic checkpoint behavior are explicit and heavily tested.
- Provider access is centralized and allowlist-constrained.
- Exact local bypasses require proof and full-input-consumption evidence.
- Stable policy uses one short remote request and prevents uncontrolled repair loops.
- Docker copies are explicit and exclude evaluator/research material.

## Known limitations and failures

- Historical competition evidence is approximate and not independently reproducible.
- The stable fresh96 seal reached 86/96 (89.58%) and 19,220 tokens, scaling to about
  3,804 tokens per 19 tasks; this exceeds the new preferred 3,000-token target.
- Stable sealed weaknesses were logic (6/12) and math (10/12), while the control was
  particularly weak on sentiment and summarization. The exact distribution may not
  transfer to hidden evaluation.
- Current structural validation can accept well-shaped but semantically wrong remote
  answers.
- Current classifier and contract parser have not been validated on a 2,000-prompt
  family-disjoint adversarial suite.
- Current local solvers are narrow and lack calibrated accepted-precision curves.
- There is no provenance-tracked large runtime knowledge database.
- Compact local GGUF experiments did not pass combined quality/resource gates.
- Multi-model M9 reached 77/77 only on a consumed diagnostic and later failed
  competition integration because usable allowlist intersection could be empty.
- Post-release A6 improved a local seal but A6.1 failed the competition gate, showing
  that local benchmark gains alone are insufficient for promotion.

## Baseline evidence to preserve

The super-router study must use the stable image and exact stable runtime as S0, keep
all new candidates isolated and frozen by manifest, classify suite evidence honestly,
keep evaluator keys outside runtime inputs and Docker, and require a fresh sealed gate
plus Docker certification before any production recommendation.
