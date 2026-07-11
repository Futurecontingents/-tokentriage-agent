# M9 Deadline Root Cause and Scheduler Repair

## Root cause

The failed Kimi-only run routed 63 of 77 rows and left the final 14 as durable
fallback rows. The old runtime only stopped at the global work deadline, but it
gave every started task up to `TASK_DEADLINE_S=110` seconds. The router then
refused a primary provider call whenever less than the full 50-second
connect-plus-read timeout remained. This is the old condition at
`tokentriage/router.py:158-177`; the task deadline was propagated without a
batch primary-coverage calculation at the former runtime loop.

Full M9 happened to complete because its model mix and successful local routes
consumed less wall-clock time. Kimi-only needed more general-primary calls and
encountered the global reserve first. The 50-second late-call gate was a
worst-case timeout allocation, not a measured Kimi estimate: the frozen C0
reference was about 83 seconds total with p50 about 0.7 seconds and p95 about
4.4 seconds.

## Repair

`DeadlineScheduler` in `tokentriage/runtime.py:17-69` uses a 4.5-second
initial primary estimate, p75 plus a rolling p75 after observations, a bounded
8-second maximum estimate, and a 0.5-second minimum reservation for each
future primary attempt. Before every task, `run_tasks` at lines 94-131 reserves
the 30-second finalization window, assigns a bounded primary-call deadline, and
permits optional repair only when enough conservative primary capacity remains.

The router now uses the supplied primary budget for its late-call guard at
`tokentriage/router.py:158-177`. It disables optional repair before coverage
is lost, and never attempts DeepSeek summary repair when DeepSeek is outside
the runtime registry intersection (`router.py:242-260`).

## Safety argument

The initial and per-task atomic checkpoints are unchanged. The finalization
reserve remains 30 seconds. A slow request is bounded to one adaptive primary
allowance and cannot consume the former 110-second task budget; later rows keep
their own primary opportunity. Deterministic simulations cover 19, 64, 77, and
100 tasks, mixed latency, a 10-second outlier, reserve preservation, and
optional-work shutdown before primary coverage.

## Fresh evidence

The linux/amd64 4 GB / 2 CPU pre-cert Kimi-only run completed all 77 rows with
51 Kimi calls, 26 exact local routes, zero deadline fallbacks, valid public
schema, 5,774 provider tokens, and a sampled 55.33 MiB peak. External frozen
grading was 75/77; the two misses were provider-answer drift, not scheduling.

The release continuation independently reran the deterministic 19-, 64-, 77-,
100-task, mixed-latency, and 10-second-outlier simulations through the full
277-test suite. All passed; the 25-case clean-image matrix also recorded zero
runtime deadline fallback failures in its credential-free safety cases.
