# Final Evaluation Report

## Evidence policy

This document separates direct measurements, estimates, and historical observations.
Results from different datasets are not pooled or presented as official hidden scores.

## Measured final evidence

### Architecture tournament

| Candidate | Dataset | Correct | Accuracy | Provider tokens | Failures |
|---|---|---:|---:|---:|---:|
| A2 semantic parser | development 64 | 50/64 | 78.13% | 8,370 | 0 |
| A0 stable control | development 64 | 45/64 | 70.31% | 31,403 | 0 |
| A2 semantic parser | independent Set C | 50/64 raw | 78.13% | 9,731 | 0 |
| A0 stable control | independent Set C | 41/64 raw | 64.06% | 26,429 | 0 |

The paired raw Set C comparison had 12 A2-only wins and 3 A0-only wins; exact McNemar
`p=0.0352`. A2 used 63.18% fewer provider tokens on that set.

An offline audit corrected objective grader defects involving list-valued JSON comparison,
integer dictionary keys serialized through JSON, and one omitted factual synonym. It did
not rerun inference. The audited results were A2 56/64 and A0 42/64.

### Final production verification

| Check | Result |
|---|---|
| Source tests | 378/378 passed |
| Ruff | passed |
| Official retired Track 1 tasks, host | 10/10; 3,904 provider tokens; 0 failures; 0 retries |
| Official retired Track 1 tasks, submitted image | 10/10; 0 failures; 0 retries |
| Container runtime | 20.628 seconds for 10 tasks |
| Observed container memory | 58 MiB |
| Public schema | exact `task_id` + string `answer` |
| Coverage | every task ID exactly once; no empty answers |
| Platform constraints | linux/amd64, 2 vCPU, 4 GB |
| Public pull | anonymous clean-daemon pull succeeded |
| Security scan | no embedded key, `.env`, allowlist, private key, model ID, or model weight |

The schema-only Docker verification deliberately did not include debug metadata, so
provider tokens were not collected from that run. The 3,904-token number is from the
corresponding final host production run.

## Estimated submission behavior

| Estimate | Value | Basis |
|---|---:|---|
| Expected accuracy | 87.5% | conservative audited A2 Set C rate |
| Expected provider tokens for 19 tasks | approximately 4,700 | final development production rate |
| Prompt-mix token range | approximately 2,900–7,400 | tournament and public validation rates |
| Expected change from prior submission | +8.6 percentage points | 87.5% estimate versus 78.9% historical baseline |

These figures are projections. The repository does not claim an official final leaderboard
score or rank.

## Historical observations

- The prior production submission was user-reported as 78.9% and approximately 5,900
  provider tokens.
- Older A0/A6/M9/local-model/super-router results used different datasets, prompts, or
  evaluator conditions.
- Endpoint-visible models were never treated as authorized unless present in runtime
  `ALLOWED_MODELS`.
- Gemma was not callable in the local development configuration, so no Gemma quality
  result is claimed. Runtime compatibility remains through dynamic family detection.

Historical reports and raw experiment artifacts are indexed at
[`reports/archive/README.md`](../reports/archive/README.md).

## Remaining limitations

- Hidden-distribution transfer remains uncertain.
- Provider latency and wording can vary even at temperature zero.
- A model can still make semantic mistakes that deterministic arithmetic execution cannot
  catch, such as miscounting characters before emitting an expression.
- One bounded fallback call can increase tokens and latency after a retryable failure.
- The public repository preserves research history that is not part of the submitted image.
