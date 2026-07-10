# V4 failure analysis

## V4 generated-suite residuals

- Development: `v4-fact-04` returned `Brasília`; the frozen strict expected
  literal is `Brasilia`.
- Holdout: `v4-arithmetic-10` returned `47.6666666667`; the frozen exact
  numeric literal retains a different repeating-decimal representation.

These are semantically correct answers that do not satisfy the frozen strict
normalization. The validators and expected values were not changed to create a
100% claim.

## Hard-80 failure taxonomy

| Category | Strict | Main observed issue |
|---|---:|---|
| structured NER | 0/10 | Model returns structurally acceptable but benchmark-incorrect extraction. |
| constrained summarization | 4/10 | Semantic/constraint misses remain after truncation is removed. |
| JSON formatting | 4/10 | Validity is higher than exact benchmark correctness. |
| multi-step words | 6/10 | Reasoning-quality mistakes remain. |
| logic | 8/10 | Residual task-quality errors. |
| unknown/mixed | 8/10 | Residual task-quality errors. |
| code debugging | 8/10 | Residual task-quality errors. |
| code generation | 9/10 | Strongest hard category, with parser telemetry caveat. |

The complete per-task matrix, including raw final answers, parser state,
finish reason, and strict outcome, is `output/v4/fireworks/S_reasoning_none_hard80/calls.jsonl`.
