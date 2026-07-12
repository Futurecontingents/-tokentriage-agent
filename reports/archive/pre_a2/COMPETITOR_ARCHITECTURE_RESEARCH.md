# Competitor Architecture Research

Date: 2026-07-10

## Scope

This is public-product research for a later architecture review. It does not
change the controlled A2–A4 Kimi experiment, production router, benchmark
answers, validators, or model policy. No competitor code was copied.

## Public evidence

Primary public source: [TERA: Token-Efficient Routing Agent](https://lablab.ai/ai-hackathons/amd-developer-hackathon-act-ii/brute-force/tera-token-efficient-routing-agent).
The linked presentation URL was provided by the user; its PDF could not be
independently fetched in this environment, so claims below are attributed only
to the public submission page unless otherwise noted.

| Claim | Publicly verified | Source | Potential relevance | Risk / uncertainty |
|---|---|---|---|---|
| Eight-category hybrid routing engine | Yes, claimed by submission | Public submission page | Compare category normalization and measurement coverage later | Marketing claim; implementation is not public evidence. |
| Deterministic local arithmetic interception | Yes, claimed by submission | Public submission page | Consistent with this repository’s safe deterministic whitelist | Cannot infer coverage or correctness conditions. |
| Exact-prompt semantic cache | Yes, claimed by submission | Public submission page | Cache-key and accepted-answer policy can be reviewed later | “Semantic” may mean more than exact caching; deployment details unknown. |
| Category-aware output budgets | Yes, claimed by submission | Public submission page | Supports testing caps only after accuracy is established | Claimed savings/accuracy are not independently reproducible here. |
| Prompt compression by regex cleanup | Yes, claimed by submission | Public submission page | Candidate for later controlled ablation only | May alter meaning; not appropriate for the current frozen experiment. |
| Model selection from `ALLOWED_MODELS` | Yes, claimed by submission | Public submission page | Later allowlist/model-tier research | No model names, selection rule, or fallback behavior were verified. |
| “100% accuracy” / token-efficiency result | Claimed by submission | Public submission page | Shows that accuracy-first evidence should precede token minimization | Leaderboard state and hidden-eval methodology require independent verification. |

## Reasonable architectural inferences

- A high-performing router likely needs a measurable separation between safe
  deterministic tasks and remote-only tasks, not a single static completion cap.
- Category budgets and prompt constraints should be evaluated only after a
  model/prompt configuration has proven accuracy; otherwise token savings can
  hide an accuracy regression.
- Exact-request caching is compatible with the current accepted-answer cache
  boundary, but any broader semantic matching needs an isolated accuracy study.

## Claims not independently verified

- The provided presentation’s detailed diagrams and implementation specifics.
- Dynamic cheap/strong/code-specialist model tiers, cross-model fallback, and
  reasoning-tag behavior.
- Exact leaderboard score/token totals, task distribution, and hidden-eval
  methodology.

## Later-review inputs

After the single-model A0–A4/A5 decision is complete, a separate architecture
review can compare: deterministic acceptance evidence, cache identity, category
budget calibration, multi-model allowlist policy, bounded fallback, and prompt
compression risk. None should be implemented from this report alone.
