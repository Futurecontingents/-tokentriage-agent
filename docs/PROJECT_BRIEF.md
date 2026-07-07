# Project Brief

## Track

Track 1: Hybrid Token-Efficient Routing Agent.

## Objective

Build an autonomous agent that solves a fixed set of benchmark tasks while minimizing remote Fireworks token usage. The agent should use local/deterministic approaches first, then escalate to Fireworks only when local confidence is not high enough.

## Winning hypothesis

A transparent cascade beats a single-model baseline:

1. deterministic solvers remove easy tasks at zero remote cost;
2. local model handles medium-complexity tasks;
3. verifier catches unsafe local answers;
4. remote fallback protects accuracy threshold;
5. logs and eval reports tune thresholds over time.

## User-visible product

A containerized benchmark runner:

```bash
docker run --rm -v ./input:/input -v ./output:/output --env-file .env tokentriage-agent
```

The runner writes `results.json` with one answer per task.

## Design priorities

1. Correctness first.
2. Token efficiency second.
3. Reproducibility third.
4. Simple extension points for local models and new solvers.
5. Documentation that stays in sync with code.
