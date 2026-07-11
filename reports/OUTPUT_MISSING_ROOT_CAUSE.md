# OUTPUT_MISSING root-cause report

## Incident

- Submission: `333 TokenTriage Agent`
- Status: `OUTPUT_MISSING`
- Message: `This submission could not be scored. Review your submission and re-save to try again.`
- First submitted: 2026-07-10 00:00 GMT+9
- Last resubmitted: 2026-07-11 04:26 GMT+9
- Checked: 2026-07-11 05:34 GMT+9
- Image: `futurecontingents/tokentriage-agent:v6-semantic-ner-probe-67cf3ab9d1cd-single-amd64`
- Digest: `sha256:8d3ef5db565803ef346062c876a32ed090ab5601d2d6656e1d85fb1246c97b49`
- Source: `67cf3ab9d1cdda46c19711773b9b13cf0fc74485`

## Exact submitted runtime

Image inspection recorded `linux/amd64`, 46,706,453 bytes, working directory
`/app`, default empty user, no entrypoint, and
`CMD ["python", "-m", "tokentriage.main"]`. Defaults pointed at
`/input/tasks.json`, `/output/results.json`, and
`/output/diagnostics.jsonl`. The image copied the runtime package plus scripts,
benchmarks, README/changelog/agent instructions, and all docs.

## Confirmed root cause

The exact source has a confirmed end-of-batch serialization vulnerability. The
old `tokentriage/main.py` constructed the router, solved the entire list with a
list comprehension, and only then called `write_results`. There was no valid
public file during task execution. Any unhandled exception, evaluator deadline,
`SIGTERM`, `SIGKILL`, or OOM before that single call produced `OUTPUT_MISSING`.

A controlled reproduction used the exact image, the requested 4 GB / 2 CPU
limits, a valid read-only task mount, a writable empty output mount, and a host
endpoint that accepted but held the second task's provider request. The first
safe task completed and wrote diagnostics. The container was then stopped. It
exited `137`, `OOMKilled=false`; diagnostics existed, but `results.json` did not.
This proves the code path and explains why a happy-path smoke missed it.

The platform supplied no container logs or termination reason. Therefore the
specific external trigger in submission 333 is unresolved; it is not honest to
claim that the evaluator definitely timed out or OOM-killed the image.

## Additional reproduced failure paths

| Trigger | Old behavior | Source path | Why the smoke missed it | Repair | Regression evidence |
|---|---|---|---|---|---|
| Malformed JSON | uncaught `JSONDecodeError`, exit 1, no result | old `io_contract.py:load_tasks` then old `main.py` | happy fixture was valid JSON | wrap parse/read errors as `IOContractError`; exit 2 without corrupted output | malformed-input production-main test |
| Diagnostics/output mount read-only | first diagnostic append raised before public write; exit 1, no result | old `router.py:solve_task` -> `diagnostics.py:write_diagnostic` | smoke used a writable host directory | initial public write occurs first; diagnostics errors are non-fatal; true output errors exit 3 | diagnostics and read-only matrix tests |
| Slow provider plus forced termination | exit 137; diagnostic present; result absent | old `main.py` end-only write; provider 5/45 was previously 10/60 and two attempts | happy provider returned within the run | initial atomic write, per-task checkpoints, bounded calls, global reserve | candidate kill test |
| Router/task exception | whole list comprehension aborts before write | old `main.py` list comprehension | no injected failing task | per-task exception boundary retains fallback and continues | forced-task unit and Docker hook tests |
| Router initialization/OOM | no public file exists | old router construction before write | normal initialization was lightweight | initialize and fsync public output before router construction | initialization-order and reduced-memory tests |

## Paths tested but not root causes by themselves

With the exact failed image, missing credentials produced six ordered fallback
rows and exit 0; an empty task list wrote `[]` and exit 0. Missing credentials or
an empty list alone therefore do not reproduce the submitted status.

## Repair locations

- `tokentriage/io_contract.py:21-178`: strict parsing, task/result validation,
  fallback initialization, durable atomic replacement.
- `tokentriage/runtime.py:16-105`: early write, task isolation, checkpoints,
  global deadline, final write, separate runtime diagnostics.
- `tokentriage/main.py:25-62`: documented input/output/runtime boundaries.
- `tokentriage/router.py:143-300`: remote-call budget gate and bounded retry wait.
- `tokentriage/providers/fireworks.py`: deadline-bounded connect/read tuple.
- `Dockerfile`: explicit entrypoint and runtime-only image.

## Conclusion

The confirmed root cause is not a single provider or semantic-NER bug. It is the
old runner's lack of any public checkpoint until every task finished. The exact
platform trigger remains unknowable from the available website status, but all
reproduced routes through that vulnerable lifecycle are covered by the repair.
