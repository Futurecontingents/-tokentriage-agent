# Project Brief

> Production note (2026-07-12): the final verified release is the gate-optimized
> `53c4f85` image. A6 and A6.1 are non-promoted post-release research; A6.1
> failed the competition evaluation gate.

## Track

Track 1: Hybrid Token-Efficient Routing Agent.

## Objective

Build an autonomous agent that solves a fixed set of benchmark tasks while minimizing remote Fireworks token usage after passing the accuracy gate. The agent should use local/deterministic approaches first for safe tasks, then escalate to Fireworks when local confidence or prompt risk makes a local answer unsafe.

## Winning hypothesis

A transparent cascade beats a single-model baseline:

1. deterministic solvers remove easy tasks at zero remote cost;
2. risk assessment prevents weak local guesses on hidden-eval-style tasks;
3. optional local GGUF experiments handle medium-complexity tasks only after
   benchmark evidence shows they fit the runtime budget;
4. verifier catches unsafe local answers;
5. optional Gemma judge/repair/arbitration checks uncertain medium-risk answers
   when an allowed Gemma Fireworks model is available;
6. remote fallback protects accuracy threshold;
7. logs and eval reports tune thresholds and risk rules over time.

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
