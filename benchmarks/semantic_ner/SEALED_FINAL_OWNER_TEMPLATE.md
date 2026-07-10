# Owner-Run Sealed Semantic NER Final

The coding agent must not create, inspect, or grade the sealed-final prompts,
answers, or validators. An independent owner should prepare 8–16 manually
reviewed JSON records using the same schema as `development.json`, then keep the
file outside the repository and outside the agent-visible workspace.

Requirements:

1. Use source/entity values and template families disjoint from development and
   validation.
2. Include explicit source delimiters, supported positive cases, unsupported
   cases, malformed/ambiguous cases, and negatives.
3. Record the file SHA-256, task count, per-family distribution, reviewer, and
   creation date before running the evaluator.
4. Run `scripts/evaluate_semantic_ner.py --input /absolute/sealed.json` in a
   separate owner-controlled environment and disclose only aggregate metrics to
   the coding agent.
5. Do not add sealed prompts, expected answers, validators, or output records to
   Git or to a production import path.

No sealed result is claimed by this task.
