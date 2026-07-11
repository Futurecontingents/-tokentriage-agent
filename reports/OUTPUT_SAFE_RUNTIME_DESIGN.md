# Output-safe runtime design

## Lifecycle

Production execution is intentionally ordered:

```text
construct lightweight settings
-> read UTF-8 input
-> require official top-level list, unique non-empty IDs, and prompts
-> infer safe non-null fallback shapes
-> atomically write complete ordered fallback list
-> construct router/provider objects
-> process one task inside its failure boundary
-> replace only that task's fallback after a complete result exists
-> atomically checkpoint the complete list
-> repeat while work budget remains
-> final atomic write inside the reserved window
```

Fallbacks are `[]` for list/array contracts, `{}` for object contracts, and `""`
for scalar/numeric/boolean/code/prose/unknown contracts. They are not hidden
answers and never depend on task IDs. `null` is not emitted by initialization.

## Atomic writer

`write_results` first constructs and validates the entire payload in memory. It
requires non-empty unique string IDs, exact `task_id`/`answer` public keys, and
JSON-serializable typed answers with no NaN/Infinity. It serializes UTF-8 to the
deterministic sibling `results.json.tmp`, flushes and fsyncs the file, then uses
`os.replace` and best-effort parent-directory fsync. Any existing valid public
file remains until replacement succeeds. A stale temp file is overwritten and
removed; a failed replacement attempts only temp cleanup.

## Failure boundaries

- Input failures are classified before initialization and exit 2 without a
  fabricated or partially written output.
- Output filesystem failures exit 3 and retain any earlier valid checkpoint.
- Provider failures keep their existing typed fallback through router metadata.
- An unexpected task exception is reported to stderr and optional diagnostics;
  the row is unchanged, the full list is checkpointed, and later tasks continue.
- An unexpected top-level failure exits 1; because every completed replacement
  is atomic, the last valid checkpoint remains.
- Diagnostics are optional. An unavailable diagnostics path is reported but
  cannot invalidate a completed public result.

`BaseException` is not caught. In particular, `KeyboardInterrupt`, `SystemExit`,
`SIGKILL`, and kernel OOM retain normal termination behavior; early/checkpointed
output rather than cleanup handlers protects the contract.

## Deadlines

All deadlines use monotonic clocks.

| Bound | Default |
|---|---:|
| Evaluator-facing global budget | 570 s |
| Finalization reserve | 30 s |
| Work deadline | 540 s after start |
| Per-task budget | 110 s |
| Provider connect timeout | 5 s |
| Provider read timeout | 45 s |
| Maximum attempts | 2 |

The router receives the smaller of the work deadline and per-task deadline. It
does not start an attempt unless 50 seconds remain. Retry-after sleep is capped
so a subsequent complete call budget remains. The provider also clips its
connect/read tuple to the active task deadline as a defensive bound.

## Docker startup and defaults

The image starts with:

```dockerfile
ENTRYPOINT ["python", "-m", "tokentriage.main"]
```

It needs no shell, benchmark, migration, download, test, model installation, or
research path. Defaults are `/input/tasks.json`, `/output/results.json`, public
debug metadata off, category prompts off, accuracy mode on, and semantic NER on.
Semantic NER is safe for this intended probe because it is standard-library-only,
loads no model at startup, performs no network calls, and is enclosed by the
task boundary. Diagnostics are not required or enabled by an image default.

## Minimal release contents

The Dockerfile copies only `requirements.txt` and `tokentriage/`. `.dockerignore`
also excludes `.env*`, Git metadata, tests, examples, benchmarks and expected
answers, configs, docs, reports, scripts, caches, output, model weights, and
temporary build contexts.
