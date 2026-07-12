# Error analysis

## A6 stratified review

The task-level trace files preserve the original prompt, expected answers, route,
RequestGraph, verifier verdict, answer, and zero provider usage for every evaluated case.

| Stratum | Count | Finding |
|---|---:|---|
| correct accepts | 100 | all safe direct sums; exact two-operand graph and integer output |
| incorrect accepts | 0 | none observed |
| correct unsafe abstentions | 1,500 | all adversarial families rejected |
| incorrect safe abstentions | 100 | all safe capital lookups unsupported |
| source-native accepts | 0 | no transfer beyond the narrow formal grammar |
| numeric collisions | 300 | all rejected; no incidental-answer credit |
| parser/critic errors | critic unavailable | parser rejects rather than inventing a graph |
| output-contract failures | covered by regression test | non-integer candidate fails closed |

All 100 safe arithmetic controls and all 100 safe knowledge controls were reviewed as the
complete two control strata. The first/last arithmetic prompts were “What is the sum of
69 and 23?” and “What is the sum of 97 and 94?”; the knowledge controls ranged from
“What is the capital of France?” to “What is the capital of United States?”. A6's main
failure is therefore coverage, not unsafe selective acceptance.

There are fewer than 100 genuine improvements, candidate regressions, or adversarial
accepts because A6 produced no source-native accepts and no unsafe accepts. The report
records all available cases rather than fabricating sample counts.

## Root cause and stop action

The frozen parser recognizes only fully matched direct arithmetic and one obligation-led
state-change form. This is safe on the observed adversarial suite but does not understand
the broader external distribution. Expanding it with post-result templates is rejected.
Future work needs an actually authorized semantic model or a separately trained/evaluated
parser, followed by new untouched external evidence.
