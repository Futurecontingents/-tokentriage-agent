# Final Stable Release Reconstruction

Date: 2026-07-12

## Identity

| Item | Verified value |
|---|---|
| source commit | `53c4f850b91378719264cc04c40ee6361cf8a3ea` |
| existing annotated tag | `track1-gate-optimized-53c4f85` |
| image | `futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64` |
| registry digest | `sha256:7a90a20b319404c415fe05d7b6ebe52d4131e63cc8bb7d08dbc07ca717dfdb16` |
| manifest | single OCI image manifest, `linux/amd64` |
| compressed size | 46,617,881 bytes |
| workdir / entrypoint | `/app` / `python -m tokentriage.main` |

The tag is annotated and dereferences to the exact source commit. Registry
configuration and image history were inspected locally on 2026-07-12. The
Dockerfile at the commit uses explicit runtime copies, not a repository-wide
copy.

## Stable production policy

- Classifier: prompt-only; evaluator categories are not trusted runtime input.
- Deterministic path: proof-backed exact solvers only, followed by verification.
- General model: `accounts/fireworks/models/minimax-m3`.
- Code model: `accounts/fireworks/models/kimi-k2p7-code` for code debugging and
  code generation; MiniMax handles all other and uncertain work.
- Prompt: `ultimate_p0`, whose instruction is `Solve the task exactly as requested.`
- Reasoning/response: reasoning `none`; `plain_text` response mode.
- Completion limits: 220 tokens for simple, default, reasoning, code,
  structured, and summarization classes.
- Calls/retries: one remote attempt; no format repair, alternate model repair,
  adaptive resampling, adjudication, or second call.
- Cache/local models: cache disabled; GGUF, local model roles, semantic NER, and
  Gemma judge disabled.
- Timeouts: connect 5 s; read 25 s; task 110 s; global 570 s; final reserve 30 s.
- Failure behavior: initialized fallback rows, per-task isolation, sanitized
  provider errors, atomic checkpoints, and final public schema validation.

## IO and resources

Input is an ordered JSON array of `task_id` / `prompt` objects at
`/input/tasks.json`. Output at `/output/results.json` is an ordered array with
exactly `task_id` and string `answer`. The release certification used a
`linux/amd64` container under 4 GB memory, 2 CPU, and a 600-second envelope.

## Evidence

The stable local seal recorded 86/96 and 19,220 provider tokens, versus 72/96
and 19,010 for its frozen control. This is `SEALED_LOCAL_EVALUATION` evidence.
The historical competition observation is approximately 17/19 (89.5%) and
6,033 provider tokens. Because no exact leaderboard export is archived, it is
`HISTORICAL_COMPETITION_OBSERVATION` and not a fully reproduced official result.

Release reports recorded 330/330 unit tests, an 18/18 output-safety matrix, and
16/16 Docker profiles. The public image contains no tests, reports, benchmark
answers, weights, outputs, or credentials.

## Reconstruction method

Production modules, scripts, and regression tests were selectively restored
from the stable Git object; post-89.5% runtime code was not merged. The exact
Docker-referenced source set is compared byte-for-byte with `53c4f85` during
final validation. Documentation and paper commits occur later on `main` and do
not retag the production binary.

Primary historical sources are the Dockerfile/runtime at `53c4f85`, image
configuration/history, and `ULTIMATE_LOCAL_RELEASE_HANDOFF.md`,
`ULTIMATE_DOCKER_CERTIFICATION.md`, `ULTIMATE_FINAL_DECISION.md`,
`ULTIMATE_SEALED_RESULTS.md`, and `ULTIMATE_GEMMA_STATUS.md` at that commit.
