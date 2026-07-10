# Semantic NER Source-Span Paired Evaluation

## Status

No new credentialed Fireworks paired evaluation was run. The previous explicit
authorization covered the completed N0 experiment, not this distinct semantic
component, and the repository still lacks an agent-inaccessible sealed final.
No provider call, provider token, provider latency, parser error, truncation,
or task flip is therefore attributable to this component in this task.

## Offline evidence

The component's own manually reviewed fixtures achieved 17/17 supported strict
development cases and 11/11 supported strict validation cases with zero observed
semantic false accepts. Those figures are not a generic-Kimi A/B and must not be
used as a promotion substitute. The exact component can remove a provider call
only for its narrow, source-complete recognized requests.

## Owner-run next measurement

After an independent owner creates the sealed final described in
`benchmarks/semantic_ner/SEALED_FINAL_OWNER_TEMPLATE.md`, they should run two
cache-disabled, same-order generic-Kimi arms with only `ENABLE_SEMANTIC_NER`
changed. The evaluator must strip expected answers and validators before passing
tasks to the router, preserve per-task semantic evidence separately, and report
strict correctness, semantic false accepts, provider calls/tokens/latency,
truncation, and flips. Do not tune the component after inspecting that run.

`SEMANTIC_COMPONENT_GATE_FAILED`

The component remains disabled because no authorized paired Kimi measurement or
sealed-final result exists. This is an evidence-gate outcome, not a semantic
failure of the reviewed offline fixtures.
