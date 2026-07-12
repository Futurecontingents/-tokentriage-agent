# A6.1 Code-Generation Routing Root Cause

## Failed runtime task

- Task ID: `post895-fresh-seal-v1-code_generation-000`
- Prompt: `Answer the task below. Return Python code only defining shift_values_0(items) to return a new list with 2 added to each item. Use only the standard language.`
- Inferred category before fix: `unknown`
- Selected model before fix: `accounts/fireworks/models/minimax-m3`
- Expected category: `code_generation`
- Expected model: `accounts/fireworks/models/kimi-k2p7-code`

## Trace

The defect was in prompt-only task classification. `features.py` recognized only
the literal generation phrases `write code`, `generate code`, and `implement`.
The runtime prompt used `Return Python code only defining ...`, so it fell
through to `unknown`. Category normalization, router assignment, allowlist
enforcement, and model-role lookup all selected Kimi correctly when given
`code_generation`.

## Fix boundary

The classifier now recognizes explicit imperative requests to write, create,
generate, produce, return, complete, implement, define, or fill in code-bearing
artifacts. It does not treat code output prediction, debugging, explanation,
complexity analysis, JSON extraction, math, logic, NER, or summaries as code
generation.
