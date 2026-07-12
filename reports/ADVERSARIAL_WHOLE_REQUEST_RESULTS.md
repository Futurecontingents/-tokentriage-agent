# Adversarial whole-request results

## Frozen one-pass result

The previously authored 1,700-case final adversarial suite was run once after the
RequestGraph/acceptance design freeze. It contains 1,500 unsafe traps and 200 safe
controls.

| Metric | A6 obligation-led local |
|---|---:|
| accepted | 100/1,700 |
| correct accepted | 100/100 |
| accepted precision | 100% (n=100) |
| 95% Wilson interval | 96.30%–100% |
| unsafe accepts | 0/1,500 |
| answerable coverage | 100/200 (50%) |
| false rejects | 100 safe knowledge controls |
| provider calls/tokens | 0 / 0 |

All accepted tasks were safe direct-sum controls. The candidate rejected every passage
numeric distractor, date ambiguity, multiple request, false-premise injection, sentiment
composition, NER conflict, JSON conflict, code multi-request, and Unicode-homograph case.
It also rejected every safe knowledge control.

## Paired acceptance-decision comparison with V2

On the same 1,700 tasks, A6 corrected 1,050 V2 unsafe accepts, lost 100 V2 safe knowledge
accepts, and tied on 550 cases. The acceptance-decision point delta is +55.88 percentage
points; deterministic paired bootstrap 95% interval is +53.00 to +58.71 points, and exact
McNemar p is `2.16e-200`. This is selective safety evidence, not end-to-end hidden accuracy.

Numeric-collision false positives fell from V2's 300/300 passage-numeric accepts in this
family to 0/300. No post-result parser changes or reruns were made.
