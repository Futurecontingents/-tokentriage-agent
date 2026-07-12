# V5 benchmark audit

Date: 2026-07-11. This report distinguishes evaluator-only truth from runtime
inputs; no expected answer, benchmark validator, or `hard-` task identifier is
imported by the production router.

## Inventory and integrity decision

| Split / fixture | Size | Status | Allowed use |
|---|---:|---|---|
| Legacy local benchmark | 121 | Generated, balanced, no immutable holdout | Development proxy only |
| V4 generated development | 88 | Repeated/simple templates | Regression signal only |
| V4 generated holdout | 44 | Previously observed during V4 work | Validation proxy, not sealed |
| hard-80 | 80 | Broad stress set, but no factual QA/arithmetic/sentiment | Stress only |
| hard-16 / hard-32 | 16 / 32 | Literal hard-80 prefixes | Fast smoke only; never independent validation |

The repository has no valid template-family-disjoint, manually reviewed sealed
final holdout. Therefore no V5 result can establish hidden accuracy or a
credible gate margin. The V4 generated 88/44 scores are specifically not used
as hidden-readiness evidence; the same remote strategy reached 47/80 on hard-80.

## V5 evaluator boundary

`scripts/benchmark_hybrid_architectures.py` gives the router only `task_id`,
prompt, and `task_type="unknown"`; it classifies from the prompt. Category,
validator, and expected answer remain in the evaluator record. The new
`--failure-pool-output` in `tokentriage.eval.run_eval` writes evaluator-only
records with expected answer, candidate list, proof level, route, and failure
class. It is not a production input.

The benchmark also exposed two prompt-only classifier bugs and adds regressions:
`Return JSON` no longer looks like code merely because of `return`, and `runner`
no longer matches the NER abbreviation `ner` as a substring.

## Consequence

Development is the legacy/generated fixtures; validation is the existing V4
generated 44 plus hard-80 stress; sealed final holdout is **missing**. V5 can
eliminate unsafe local branches and establish Docker feasibility, but it cannot
make a gate-passing claim.
