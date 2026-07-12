# Final Architecture

## Release identity

The submitted production architecture is **A2**.

- Image: `futurecontingents/tokentriage-agent:final`
- OCI index digest: `sha256:7aa408f8e39d4559ca69ca71b83e75d04f3b4f01ab24ce38e2191004bd8909fc`
- Platform: `linux/amd64`
- Entrypoint: `python -m tokentriage.main`
- Input: `/input/tasks.json`
- Output: `/output/results.json`

Older A0, A1, A3, A4, A5, A6, M9, local-model, and super-router designs are historical
records. They are not selectable production architectures in the submitted Docker profile.

## End-to-end flow

```mermaid
flowchart TD
    A["Read and validate tasks"] --> B["Initialize one non-empty fallback row per task"]
    B --> C["Classify task and infer answer contract"]
    C --> D["Build registry from runtime ALLOWED_MODELS"]
    D --> E["Select semantic parser by capability"]
    E --> F["One Fireworks A2 parser call"]
    F --> G["Parse structured RequestGraph"]
    G --> H["Deterministic local execution"]
    H --> I["Contract verification and normalization"]
    I --> J["Atomic public checkpoint"]
    F -. retryable failure .-> K["Exclude failed ID and select next allowed parser"]
    K --> G
    K -. terminal failure .-> L["Non-empty contract-safe fallback"]
    L --> J
    J --> M["Final ordered results.json"]
```

Normal tasks use one remote request. The second remote path is available only after a
retryable provider failure and remains the same A2 parser architecture.

## 1. Runtime registry

`Settings.allowed_models` is parsed only from the process-level `ALLOWED_MODELS` value.
`tokentriage/model_registry.py` then:

1. removes empty values and exact duplicates;
2. preserves every remaining ID byte-for-byte;
3. infers soft capabilities from ID tokens;
4. assigns every unknown model the general capability;
5. ranks candidates deterministically and independently of input ordering; and
6. returns no remote candidate when the runtime list is empty.

Soft capabilities include `general`, `reasoning`, `code`, `cheap`, and `strong`.
Separator- and case-tolerant family detection recognizes MiniMax, Kimi, and Gemma, but
family detection never grants authorization. No endpoint listing, local file, static JSON
registry, default model, configured ranking, or compatibility rewrite can add a model.

The A2 primary role requests `semantic_parser`. On a retryable model-specific failure,
the retry excludes the failed ID and asks the same registry for the next parser-capable
runtime model. If the evaluator supplies only one model, that authorized model is retried.

## 2. Semantic parser

All remote calls pass through `tokentriage/providers/fireworks.py`. Solvers do not call
the API directly.

The A2 request uses:

- the runtime-selected exact model ID;
- temperature `0`;
- reasoning effort `none`;
- JSON-object response mode;
- a 384-token completion cap; and
- one compact schema-constrained instruction.

The expected graph contains:

```json
{
  "task_type": "...",
  "obligations": ["..."],
  "output_contract": "...",
  "calculation_steps": [],
  "final_answer": "..."
}
```

The model produces semantic structure and a candidate final answer. It does not control
authorization, retry policy, public output, checkpointing, or deadline behavior.

## 3. Deterministic local execution

`tokentriage/a2.py` is the local executor and renderer. It performs no network access.

It:

- unwraps `final_answer` and legacy `answer` envelopes;
- preserves valid direct JSON objects and arrays instead of returning an empty value;
- evaluates only bounded arithmetic AST nodes containing numeric literals, parentheses,
  unary signs, addition, subtraction, multiplication, and division;
- rejects calls, names, attributes, imports, non-finite results, oversized expressions,
  division by zero, and unsafe magnitudes;
- corrects a mismatched arithmetic final result when safe execution is available;
- preserves multi-result and final-only contracts;
- normalizes explicit one-label-only answers;
- preserves quoted evidence when a sentiment task requests a reason; and
- always returns a non-empty string.

No benchmark task ID or expected answer is embedded in production code.

## 4. Verification and output normalization

The router infers an `AnswerContract` and runs the local verifier after deterministic
rendering. Verification records validity, reasons, parse mode, selected model, provider
usage, and execution diagnostics outside the public schema.

A2 preserves a complete non-empty rendered answer even when a general semantic verifier
cannot prove it. Objective contracts such as JSON shape, exact enum output, numeric form,
and code syntax are normalized or checked locally. There is no remote critic, judge,
verifier, or repair call in the production path.

Public rows are always normalized to:

```json
{"task_id":"...","answer":"..."}
```

Debug metadata appears only when explicitly enabled and is not part of the evaluator
output.

## 5. Fallback and reliability

Before router construction, `tokentriage/runtime.py` writes a valid ordered checkpoint
containing one non-empty fallback for every task. Each completed result atomically replaces
its row.

Failure behavior:

- malformed input fails before inference;
- a task exception cannot remove or corrupt other rows;
- a retryable provider failure receives at most one additional A2 attempt;
- if both remote attempts fail, a verified safe deterministic candidate is used when
  available;
- otherwise a non-empty contract-shaped safe failure is retained;
- pending rows are finalized before process exit; and
- provider errors are sanitized before diagnostics are written.

The scheduler uses a 570-second work deadline and reserves 30 seconds for final output.
Task-level provider calls remain below the competition request boundary.

## Container and security boundary

The Dockerfile copies only runtime Python modules and `requirements.txt`. It does not copy:

- `.env` files or credentials;
- evaluator allowlists;
- tests, reports, benchmark keys, or generated output;
- model weights;
- local virtual environments; or
- Git metadata.

Final verification used `--platform linux/amd64 --cpus=2 --memory=4g`. The official
retired task run completed in 20.628 seconds, used 58 MiB in the observed snapshot,
produced ten answers with zero retries, and exited successfully.

## Non-production research

Research modules, datasets, and reports remain in the repository for provenance. They are
excluded from the submitted image and do not affect production selection. See
[`reports/archive/README.md`](../reports/archive/README.md) for the historical boundary.
