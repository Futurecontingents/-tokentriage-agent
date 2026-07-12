# Super Router Classifier and Contract Report

The prompt-only classifier and contract parser were evaluated on all 3,792 validation
prompts, drawn from 40 family IDs per domain with family-disjoint development,
validation, and sealed splits.

| Metric | Validation result |
|---|---:|
| macro precision | 100.0% |
| macro recall | 100.0% |
| macro F1 | 100.0% |
| unsafe false-route rate | 0.0% |

Development macro F1 was 99.982%. The classifier distinguishes factual, math, logic,
sentiment, summarization, NER, code output, code debugging, code generation, literal JSON,
multiple choice, and unknown. Contract inference extracts required JSON keys, closed label
sets, function signatures, language, word/sentence/character limits, source-span
requirements, and explanation-required/forbidden signals.

These near-perfect figures reflect the generated prompt families and must not be treated
as proof on arbitrary natural-language prompts. Exact local routes remain gated by the
domain solver and verifier even when classification confidence is high.
