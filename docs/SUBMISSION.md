# Track 1 Submission Record

## Status

The competition submission is complete. This document records the submitted artifact; it
is not an instruction to create a new candidate.

| Field | Submitted value |
|---|---|
| Project | TokenTriage |
| Track | AMD Developer Hackathon ACT II — Track 1 |
| Registry | Docker Hub |
| Image | `futurecontingents/tokentriage-agent:final` |
| OCI index digest | `sha256:7aa408f8e39d4559ca69ca71b83e75d04f3b4f01ab24ce38e2191004bd8909fc` |
| Platform | `linux/amd64` |
| License | MIT |
| GitHub | [Futurecontingents/-tokentriage-agent](https://github.com/Futurecontingents/-tokentriage-agent) |

Pull command:

```bash
docker pull --platform linux/amd64 futurecontingents/tokentriage-agent:final
```

## Submitted architecture

```text
runtime ALLOWED_MODELS registry
  -> capability-selected semantic parser
  -> compact A2 RequestGraph
  -> deterministic local execution
  -> contract verification and normalization
  -> atomic results.json
  -> one bounded parser fallback only after retryable provider failure
```

No exact model ID is hardcoded. The evaluator's injected `ALLOWED_MODELS` value is the
sole source of model authorization.

## Track 1 contract

- Input: `/input/tasks.json`
- Output: `/output/results.json`
- Public row: `{"task_id":"...","answer":"..."}`
- Platform: linux/amd64
- Limits: 2 vCPU, 4 GB memory, 10 minutes
- Credentials: runtime environment only
- Model weights: none
- Local filesystem dependencies: none

## Final measured verification

- official retired tasks: 10/10;
- every task ID exactly once;
- every answer a non-empty string;
- zero provider retries in the final clean run;
- zero crashes, safe failures, or pending rows;
- 20.628-second runtime for ten tasks;
- 58 MiB observed memory;
- clean anonymous pull succeeded; and
- pulled digest matched the verified build.

The corresponding host run used 3,904 provider tokens. The schema-only Docker run did not
collect token diagnostics.

## Claims policy

Measured values are reported as measured. The 87.5% expected hidden-style accuracy and
approximately 4,700 expected provider tokens are estimates, not official results. The
78.9% / approximately 5,900-token prior submission is a historical user-provided baseline.

Historical research is preserved under [`reports/archive/`](../reports/archive/README.md)
and does not describe the submitted runtime.
