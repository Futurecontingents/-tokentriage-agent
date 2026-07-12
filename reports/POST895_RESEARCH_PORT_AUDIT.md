# Post-89.5% Research Port Audit

Date: 2026-07-12
Source branch: `origin/codex/post-895-pareto-optimization`
Audited head: `a8453a49c80451f5229068c6e01aec737519e331`

The branch was inspected without merging. It contains 193 paths under
`paper/`, `research/`, and `reports/`, plus later runtime, test, documentation,
benchmark, and generated-output work. The classifications below govern every
port category.

| Asset | Classification | Disposition |
|---|---|---|
| paper LaTeX structure, bibliography, Makefile | `REUSE_AFTER_REWRITING` | ported, then recentered on stable production |
| figure/table generation scripts | `REUSE_AFTER_REWRITING` | ported; data and graphics rebuilt |
| generated A6.1 paper PDF, figures, and tables | `HISTORICAL_ONLY` | regenerated; not accepted as final artifacts |
| A6/A6.1 aggregate results | `REUSE_AFTER_REWRITING` | retained with sealed/opened-seal labels and non-promotion status |
| A6.1 production/release claims | `INVALID_FOR_FINAL_PRODUCTION` | removed and prohibited by claim validation |
| A6.1 runtime, dynamic caps, and classifier implementation | `DO_NOT_PORT` | excluded from production source |
| stable-era aggregate reports | `REUSE_AFTER_REWRITING` | summarized through registries and reconstruction report |
| M9 and negative-result reports | `HISTORICAL_ONLY` | summarized; not linked as production |
| local GGUF measurements | `REUSE_AFTER_REWRITING` | aggregate rows retained; model weights excluded |
| Gemma access probes | `REUSE_AFTER_REWRITING` | described as access-constrained, with no score |
| unit and output-safety concepts | `REUSE_UNCHANGED` | evidence classes retained; counts tied to their candidate |
| README, changelog, architecture, runbook | `REUSE_AFTER_REWRITING` | rewritten from stable source of truth |
| research branch tests | `HISTORICAL_ONLY` | stable `53c4f85` tests used instead |
| benchmark generation and grading scripts | `DO_NOT_PORT` | excluded from final navigation and production image |
| restricted keys, rubrics, expected answers, private prompts | `SENSITIVE_OR_LEAKING` | excluded |
| raw provider outputs and failure pools | `SENSITIVE_OR_LEAKING` | excluded |
| reports containing machine-specific absolute paths or local env sourcing | `DO_NOT_PORT` | excluded; portable summaries written instead |
| credentials, authorization headers, model weights, temporary output | `SENSITIVE_OR_LEAKING` | excluded |

The imported paper tree passed a pre-port scan with no machine-specific paths, raw
authorization headers, credential values, or restricted-key references. It was
still classified `REUSE_AFTER_REWRITING` because its narrative incorrectly
treated A6.1 as production.

The A6.1 competition gate failed. Its score is unavailable and is not converted
to zero. Its branch and historical tags remain preserved. The final production
rollback target is the stable `53c4f85` image.
