# Generalization tournament plan

Date: 2026-07-13

## Decision objective

Select an architecture only when independent, paired evidence supports a positive hidden-
distribution expectation versus stable production and all integrity, whole-request,
token, variance, and Docker gates are satisfied. Internal generated accuracy alone cannot
promote a candidate.

## Immutable starting point

- frozen implementation reference: `30b867e657c2d49f51ec82b1fcabdd3c71bf0afc`;
- isolated branch: `codex/generalization-tournament`;
- isolated worktree: `/Users/namem/Documents/tokentriage-agent-generalization-tournament`;
- stable source: `53c4f850b91378719264cc04c40ee6361cf8a3ea`;
- stable image: `futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64`;
- stable digest: `sha256:7a90a20b319404c415fe05d7b6ebe52d4131e63cc8bb7d08dbc07ca717dfdb16`;
- existing local Super Router image: `futurecontingents/tokentriage-agent:local-super-router-c5135b0-single-amd64`;
- existing local Super Router digest: `sha256:a4ea1427f9d30c8ce36b52737d2694d1b7fd917324c54e176df29964bd6c24bd`;
- stable/current images are read-only controls and must not be retagged or overwritten.

The complete machine-readable provenance inventory is stored under
`reports/generalization_tournament/provenance/`.

## Binding negative evidence

V2 is disabled. It accepted 54 old external tasks with zero correct answers, reached only
47/760 accepted correctness on the new external suite (30 genuine arithmetic gains and 17
numeric collisions), and accepted 1,050/1,500 unsafe adversarial tasks. The causal defect
is fragment completeness being mistaken for whole-request completeness. Threshold changes
and template multiplication are excluded as remedies.

The previously corrected 110-task seal has already been consumed. Its aggregate result—
F0, K2, KCR, and DF0 all 77/110 with zero paired differences—is historical binding
evidence. This program will preserve its hashes and aggregates but will not inspect its
task-level failures or rerun it for tuning.

## Architecture matrix

| ID | Candidate | Promotion hypothesis | Stop condition |
|---|---|---|---|
| A0 | stable production control | establishes repeatability and variance | exact runtime cannot be reproduced |
| A1 | direct strong remote | strongest simple accuracy ceiling | unauthorized or dominated |
| A2 | remote parser + local executor | typed semantics make formal tasks safe | parse incompleteness/semantic false accepts |
| A3 | parser + independent critic + local executor | critic detects missed obligations | critic duplicates parser or adds no paired value |
| A4 | remote decomposition + remote answer | decomposition improves multi-clause requests | no gain or excess cost |
| A5 | strict-local/parse/direct hybrid | zero-token exact tier helps without regression | selective precision or end-to-end gate fails |
| A6 | lightweight local semantics | conservation checks add incremental safety | ablation shows no value |
| A7 | compact local parser | local parsing is viable under resource limits | accuracy, latency, RAM, or image gate fails |
| A8 | obligation-led goal selection + verifier-guided repair | goal selection before solving prevents fragments | no independent external gain |

No winner is preselected. Every unavailable model/role cell remains explicitly
`UNAVAILABLE`; endpoint visibility never overrides `ALLOWED_MODELS`.

## Evaluation governance

Development permits implementation feedback. Validation permits configuration selection
but not per-example hand tuning. External data must be independently sourced/authored and
must not reuse production generators, ontology, normalization, answer logic, family IDs,
or synonyms. Adversarial data targets both known and novel semantic failures. Sealed data
is opened once only after a committed freeze, and only if nonsealed evidence justifies it.

Candidate runtime sees only `task_id` and `prompt`. Grading keys, validators, categories,
expected answers, and failure labels remain in an external grader process. Runtime images
exclude keys, reports, tests, raw data, secrets, and task-level diagnostic evidence.

## Statistics and metrics

Report end-to-end accuracy, selective precision/coverage with accepted count, false
accepts/rejects, unsafe acceptance, abstention, calls, returned provider tokens, local and
remote latency, total latency, peak RSS, image size, failures, and repeated-run agreement.
Stratify by domain/family/difficulty/adversarial status/confidence/architecture/model.
Use Wilson intervals for proportions, paired deltas and exact McNemar where applicable,
and deterministic bootstrap intervals for accuracy and token differences.

## Promotion gates

The candidate must show no meaningful representative external regression, a positive
paired point estimate with a non-materially-negative lower bound, no catastrophic domain
regression, defensible whole-request precision (normally at least 99%), extremely low
unsafe acceptance, actual-token economics consistent with the competition goal, understood
variance, repeated linux/amd64 success under 2 CPUs/4 GiB/10 minutes, exact public schema,
and no leakage/substitution/unsafe execution. Complexity must survive ablation.

## Current authorization boundary

At program start, `FIREWORKS_API_KEY`, `FIREWORKS_BASE_URL`, and `ALLOWED_MODELS` were not
injected into the process. Model enumeration and credentialed A0-A5/A8 evidence therefore
begin as `UNAVAILABLE`. The harness and mocked/offline checks may proceed, but no actual
remote accuracy or token claim may be fabricated or estimated into a final gate.
