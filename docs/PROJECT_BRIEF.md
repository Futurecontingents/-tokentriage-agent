# Project Brief

## Track

Track 1: Hybrid Token-Efficient Routing Agent.

## Objective

Build an autonomous agent that solves a fixed set of benchmark tasks while minimizing remote Fireworks token usage after passing the accuracy gate. The agent should use local/deterministic approaches first for safe tasks, then escalate to Fireworks when local confidence or prompt risk makes a local answer unsafe.

## Winning hypothesis

A transparent cascade beats a single-model baseline:

1. deterministic solvers remove easy tasks at zero remote cost;
2. risk assessment prevents weak local guesses on hidden-eval-style tasks;
3. local model handles medium-complexity tasks once a backend is available;
4. verifier catches unsafe local answers;
5. remote fallback protects accuracy threshold;
6. logs and eval reports tune thresholds and risk rules over time.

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

## Current routing stance

`ROUTER_STRATEGY=accuracy_first` is the default because the competition ranking
only rewards low Fireworks token usage after the accuracy gate. The zero-token
deterministic tier remains valuable for safe tasks, but high-risk prompts should
prefer Fireworks when credentials are present.
