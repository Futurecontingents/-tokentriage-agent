# Scientific Paper Source Audit

## Scope and frozen identity

The paper documents production commit
`3ac4e76bf503c09506c319ec07d9762d7c3394ef`, annotated tag
`post895-a61-3ac4e76`, and the published A6.1 image. The tag was checked locally
and against `origin`; both dereference to the production commit. The paper is a
new research artifact after that release and does not modify routing, prompts,
caps, models, deterministic tools, provider behavior, Docker runtime, or image.

The repository archaeology covered 127 report files and 276 files under the
main report/output/script/test inventory, plus Git history across the local
TokenTriage worktrees. The canonical public architecture file is
`docs/ARCHITECTURE.md`; no root `ARCHITECTURE.md` exists in this checkout.

## Primary numerical sources

| Evidence | Primary source | Paper treatment |
|---|---|---|
| A0 128-task seal | `output/post_895/sealed128_A0.json` | local sealed |
| A6 128-task seal | `output/post_895/sealed128_A6.json` | local sealed |
| A6.1 128-task post-fix run | `output/post_895_a61/sealed128_A61.json` | local sealed post-fix regression |
| A6.1 Docker routing profiles | `output/post_895_a61/final_docker_profiles.json` | container smoke |
| A6.1 output-safety matrix | `output/post_895_a61/final_output_safe_matrix.json` | container smoke |
| Cap tournament | `reports/POST895_CONTRACT_CAP_TOURNAMENT.md` and frozen JSON outputs | diagnostic local evaluation |
| Model tournament | `reports/TRACK1_MODEL_TOURNAMENT.md` | diagnostic local evaluation |
| Compact local models | `reports/LOCAL_MODEL_RESOURCE_PREFLIGHT.md` | diagnostic local evaluation |
| Output durability | `reports/OUTPUT_SAFE_FAILURE_MATRIX.md` | container/failure evidence |
| Release identity | Git tag inspection and Docker registry manifest inspection | live verification on 2026-07-12 |

The paper's canonical machine records are:

- `paper/data/experiment_registry.csv`: 29 experiment records;
- `paper/data/evidence_registry.csv`: 22 headline claim records;
- task-level derived aggregates in `primary_results.csv`,
  `per_domain_results.csv`, and `paired_results.csv`;
- suite-specific model, cap, reasoning, local-model, contract, reliability,
  timeline, error, and Pareto CSV files.

## Paired reconstruction

Task IDs aligned exactly across A0 and A6.1 (128/128). Recomputed pass/fail
counts were:

| A0 | A6.1 | Count |
|---|---|---:|
| wrong | wrong | 7 |
| wrong | correct | 6 |
| correct | wrong | 2 |
| correct | correct | 113 |

The exact two-sided McNemar p-value is 0.2890625. A deterministic 100,000-sample
task bootstrap with seed 20260712 produced a 95% percentile interval of
[-0.78125, 7.8125] percentage points for the accuracy difference. The interval
includes zero. A6 to A6.1 has three gains and three losses; its exact McNemar
p-value is 1.0.

## Evidence conflicts and resolutions

1. **Official/public versus local sealed.** A6.1's 119/128 (92.97%) is local
   sealed evidence. It is never labeled an official competition score.
2. **Historical public observation.** The post-89.5 reports retain a 6,033-token
   hidden observation, and the task brief identifies 17/19 (89.5%). The
   repository lacks an independently archived leaderboard export. The paper
   classifies the observation as `OFFICIAL_PUBLIC_RESULT` with verification
   status `USER_PROVIDED_NOT_INDEPENDENTLY_ARCHIVED`; it is not pooled with
   local seals.
3. **A6 versus A6.1 domain totals.** `POST895_SEALED_RESULTS.md` reports A6
   domains. A6.1 domains were recomputed from the post-fix JSON and are reported
   separately. In particular, A6 logic was 16/16 while A6.1 logic was 14/16.
4. **Generated-suite generalization.** V4's high generated-fixture result fell
   to 47/80 on hard stress. The high result is retained as a diagnostic and not
   as hidden-readiness evidence.
5. **M9 77/77.** This was a consumed corrected diagnostic. A later allowlist
   integration failure made it unsuitable as a deployable/public accuracy
   result.
6. **Local-model memory.** Earlier whole-file hashing inflated role-run peak RSS.
   Withdrawn values are excluded; the paper uses corrected resource-preflight
   values and clearly labels prior reconstructed measurements.
7. **Reasoning totals.** The five-model matched reasoning experiment retained
   tokens and truncations but no aggregate accuracy. The table uses `--` rather
   than imputing accuracy.
8. **Error causality.** The A6.1 artifact supports nine domain-level failures but
   not defensible task-level causal labels. The paper does not assign knowledge,
   routing, truncation, or validator causes without evidence.

## External references

Related work uses primary papers or official documentation only:

- FrugalGPT (`arXiv:2305.05176`);
- RouteLLM (`arXiv:2406.18665`, ICLR 2025);
- Expert Choice routing (NeurIPS 2022);
- selective classification (NeurIPS 2017) and SelectiveNet (ICML 2019);
- Toolformer (NeurIPS 2023);
- Synchromesh (ICLR 2022);
- JSONSchemaBench (`arXiv:2501.10868`);
- chain-of-thought prompting (NeurIPS 2022);
- McNemar's paired test and Efron's bootstrap papers;
- official Fireworks chat/API documentation;
- the official AMD ACT II challenge page.

No competitor marketing page is used as scientific evidence.

## Unresolved records

- No independent repository snapshot of the historical public leaderboard row.
- No evaluator logs or hidden task distribution.
- No immutable provider deployment/version identifier for exact remote reruns.
- No repeated-seed task-level records for most historical experiments.
- No prompt-level adjudication of the nine remaining A6.1 errors.
- No authorized Gemma model result; endpoint failures are availability evidence
  only.

These records are disclosed in the evidence registry and threats-to-validity
section rather than filled with estimates.
