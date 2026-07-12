# Research Notes

This project follows the LLM cascade/router literature rather than a single-model prompting approach.

## Papers and ideas to use

| Work | Project takeaway |
|---|---|
| FrugalGPT | Use cascades and cheaper approximations before expensive API calls. |
| RouteLLM | Treat routing as a learned or calibrated decision between weak/local and strong/remote models. |
| AutoMix | Use local/self verification before escalation. |
| Mixture-of-Thoughts / LLM cascades for reasoning | Use local consistency as a signal for math/logic difficulty. |
| Token-level uncertainty in cascades | Avoid naive length-biased confidence; combine validators and features. |
| SelectLLM | Use query-aware model/strategy selection by task type. |
| GraphRouter | If multiple remote models are allowed, choose by cost/quality graph instead of always strongest. |
| LLMRouterBench | Evaluate against strong baselines and report cost-quality Pareto, not just average accuracy. |

## Practical design translation

- Deterministic solvers = cheapest tier.
- Local model = weak model.
- Fireworks = strong model.
- Verifier = safety gate.
- Eval logs = data for a future trained router.

## Experiments to run

1. `remote_all`: all tasks to Fireworks.
2. `deterministic_then_remote`: deterministic solvers first, otherwise remote.
3. `local_then_remote`: local LLM before remote.
4. `verified_local`: local answers accepted only after verifier gate.
5. `trained_router`: logistic/GBM classifier trained on local eval logs.
