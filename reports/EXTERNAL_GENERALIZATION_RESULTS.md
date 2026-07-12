# External generalization results

## Source-native external suite

The frozen A6 obligation-led local tier was run once on the independently authored
3,500-task source-native suite at SHA-256
`41ccc712f2ef3ce8d3e41f1386c9b33bd86ec71f9d38af7619ca9843775286e3`.
It accepted 0/3,500 tasks, including 0/3,177 answerable tasks.

| Metric | Result |
|---|---:|
| accepted | 0/3,500 |
| answerable coverage | 0/3,177 (0%) |
| correct accepted | 0 |
| accepted precision | undefined (n=0) |
| false accepts | 0 |
| provider calls/tokens | 0 / 0 |

This prevents a false semantic-success claim but provides no accuracy or token benefit to
the hybrid. High abstention is not success. No task-level result was used to modify or
rerun the implementation.

## Generalization conclusion

A6/A8 do not clear Gate A or Gate D: there is no positive external paired accuracy
estimate and no authorized remote fallback with which to measure end-to-end behavior.
The prior Kimi-only architectures also had zero paired improvement on the consumed seal.
No new sealed evaluation is justified.

Task-level public results and graph/verification traces are under
`reports/generalization_tournament/runs/new_independent_a6/`.
