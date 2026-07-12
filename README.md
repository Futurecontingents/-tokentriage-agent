# TokenTriage

TokenTriage is the submitted AMD Developer Hackathon ACT II Track 1 agent. It accepts a
heterogeneous task list, selects an evaluator-authorized Fireworks model at runtime,
parses each request into a compact semantic graph, executes deterministic parts locally,
and writes one schema-safe answer per task.

## Final submission

| Item | Value |
|---|---|
| Status | Submitted |
| Docker image | `futurecontingents/tokentriage-agent:final` |
| Registry | Docker Hub |
| OCI index digest | `sha256:7aa408f8e39d4559ca69ca71b83e75d04f3b4f01ab24ce38e2191004bd8909fc` |
| Runtime platform | `linux/amd64` |
| Public repository | [Futurecontingents/-tokentriage-agent](https://github.com/Futurecontingents/-tokentriage-agent) |
| License | MIT |

The submitted image is public and was pulled anonymously from a clean Docker daemon.
The repository documents that image; historical experiments are retained under
[`reports/archive/`](reports/archive/README.md) and are not production alternatives.

## Architecture

```mermaid
flowchart LR
    I["/input/tasks.json"] --> N["Normalize and initialize safe output"]
    N --> R["Runtime registry from ALLOWED_MODELS"]
    R --> S["Capability-based semantic parser selection"]
    S --> P["Fireworks semantic parser"]
    P --> G["Structured A2 RequestGraph"]
    G --> E["Deterministic local execution"]
    E --> V["Contract verification and normalization"]
    V --> O["Atomic /output/results.json"]
    P -. retryable provider failure .-> F["Next allowed parser-capable model"]
    F --> G
    F -. terminal failure .-> Z["Non-empty safe fallback"]
    Z --> O
```

The production path is A2:

1. Parse `ALLOWED_MODELS` exactly as injected by the evaluator.
2. Infer soft capabilities from runtime IDs without authorizing or rewriting an ID.
3. Select the best available semantic-parser role dynamically.
4. Request one compact JSON graph with reasoning disabled.
5. Render direct JSON, execute safe arithmetic expressions, and normalize explicit
   label/evidence contracts locally.
6. Record verification diagnostics and atomically write a non-empty string answer.
7. On a retryable provider failure only, make one bounded A2 retry. If another runtime
   model exists, exclude the failed ID and select the next parser-capable model.

There is no static production model allowlist, fixed Kimi route, remote critic, remote
verifier, repair ensemble, local GGUF dependency, or benchmark-answer hardcoding.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the complete runtime contract.

## Runtime-driven model selection

`ALLOWED_MODELS` is the sole model registry. `tokentriage/model_registry.py`:

- preserves each unique non-empty runtime ID exactly;
- tolerates one, many, reordered, duplicated, and unknown future IDs;
- infers soft labels such as `general`, `reasoning`, `code`, `cheap`, and `strong`;
- recognizes MiniMax, Kimi, and Gemma family spellings without exact model constants;
- never treats endpoint visibility as authorization; and
- fails safely when no authorized runtime model exists.

The submitted image contains neither `ALLOWED_MODELS` nor credentials. Both are injected
when the container starts.

## Docker usage

Pull the submitted image:

```bash
docker pull --platform linux/amd64 futurecontingents/tokentriage-agent:final
```

Create `input/tasks.json`, a writable `output/` directory, and a local `.env` containing
the runtime values supplied to you:

```dotenv
FIREWORKS_API_KEY=...
FIREWORKS_BASE_URL=...
ALLOWED_MODELS=runtime/model-a,runtime/model-b
```

Run the same public container contract used by the evaluator:

```bash
docker run --rm --platform linux/amd64 \
  --cpus=2 --memory=4g \
  --env-file .env \
  -v "$PWD/input/tasks.json:/input/tasks.json:ro" \
  -v "$PWD/output:/output" \
  futurecontingents/tokentriage-agent:final
```

Input:

```json
[{"task_id":"example-1","prompt":"Return only the requested answer."}]
```

Output:

```json
[{"task_id":"example-1","answer":"..."}]
```

Public output contains exactly `task_id` and a string `answer`. Diagnostics remain outside
`/output/results.json` unless explicitly enabled for local development.

## Repository layout

```text
tokentriage/                 production Python package
  a2.py                      semantic graph prompt and deterministic renderer
  model_registry.py          runtime-only capability registry
  providers/fireworks.py     centralized Fireworks client
  router.py                  A2 orchestration and bounded fallback
  runtime.py                 deadlines and atomic checkpoints
  io_contract.py             evaluator input/output normalization
tests/                       deterministic, no-network regression suite
docs/                        final architecture, runbook, evidence, and submission docs
reports/                     final release reports
reports/archive/             historical research and retired candidates
benchmarks/                  synthetic/public validation fixtures and external keys
Dockerfile                   submitted runtime image definition
```

## Evaluation summary

Evidence classes are intentionally separate.

### Measured

| Evidence | Result | Provider tokens | Notes |
|---|---:|---:|---|
| Frozen A2 tournament development | 50/64 | 8,370 | architecture selection set |
| Frozen A2 tournament Set C | 50/64 raw; 56/64 audited | 9,731 | one independent run; audited only for objective grader defects |
| Frozen A0 control on Set C | 41/64 raw; 42/64 audited | 26,429 | same independent set |
| Final production official retired tasks, host | 10/10 | 3,904 | corrected public rubric, zero failures/retries |
| Final submitted-image clean verification | 10/10 | not collected in schema-only run | 20.628 s, 58 MiB observed, zero retries |
| Source regression suite | 378/378 | 0 | deterministic tests, no live inference |

### Estimated

- Expected hidden-style accuracy: **87.5%**, using the conservative audited A2 Set C rate.
- Expected provider usage for a 19-task mix: **about 4,700 tokens**.
- Measured prompt-mix risk range: approximately **2,900–7,400 tokens**.

These are projections, not an official competition result or leaderboard rank.

### Historical

- The prior submitted production baseline was user-reported as **78.9%** and about
  **5,900 provider tokens**.
- Earlier A0, A6, M9, local-model, and super-router results belong to different suites and
  are preserved only as [historical research](reports/archive/README.md).

Detailed evidence and limitations are in [docs/EVAL_REPORT.md](docs/EVAL_REPORT.md) and
the [final reports index](reports/README.md).

## Runtime constraints

- `linux/amd64`
- 2 vCPU
- 4 GB memory
- 10-minute evaluator envelope
- Python 3.11 slim image
- 46,637,051-byte verified local image
- 5-second connect timeout, 25-second read timeout
- 570-second work deadline with a 30-second finalization reserve

The final clean pull matched the verified OCI digest. The image contains no `.env`, API
key, baked allowlist, model weights, private-key material, or developer filesystem path.

## Source verification

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m ruff check tokentriage tests scripts
python scripts/check_docs_sync.py
git diff --check
```

## Acknowledgements

Built for AMD Developer Hackathon ACT II Track 1 on LabLab, using the evaluator-provided
Fireworks runtime. Thanks to AMD, LabLab, Fireworks AI, the model providers exposed by the
competition runtime, and the Python open-source ecosystem. Runtime model availability is
controlled by the evaluator and is not asserted by this repository.

## License

MIT. See [LICENSE](LICENSE).
