# Project Brief

## Final status

TokenTriage was submitted to AMD Developer Hackathon ACT II Track 1 as the public
linux/amd64 image `futurecontingents/tokentriage-agent:final`.

## Track objective

Track 1 rewards an agent that clears the accuracy requirement while minimizing Fireworks
provider tokens under a 2 vCPU, 4 GB, 10-minute container envelope.

## Submitted approach

The final A2 system is a runtime-driven semantic-parser pipeline:

```text
evaluator ALLOWED_MODELS
  -> dynamic capability registry
  -> semantic parser selection
  -> compact structured RequestGraph
  -> deterministic local execution
  -> contract verification and output normalization
  -> bounded parser fallback on retryable provider failure
```

The runtime does not assume a fixed model name or family. It uses only exact IDs injected
through `ALLOWED_MODELS`, while unknown future models remain eligible as general models.

## Product contract

The container reads `/input/tasks.json` and writes `/output/results.json`. Every valid
input task receives exactly one non-empty string answer, and public rows contain only
`task_id` and `answer`.

## Priorities

1. Correctness and complete task coverage.
2. Output and container reliability.
3. Runtime authorization safety.
4. Provider-token efficiency.
5. Reproducible evidence with measured, estimated, and historical results kept separate.

## Evidence boundary

The final official retired-task verification measured 10/10 with zero retries. The
87.5% expected hidden-style accuracy and approximately 4,700 expected provider tokens
are estimates based on internal tournament evidence, not official leaderboard results.
Historical architectures are preserved under `reports/archive/` and are not production.
