# Ultimate Fresh Sealed Results

All finalists ran once before task-level inspection. Runtime SHA-256:
`75f9ed9a2460aeffcffead1f63bc6c33a250179fb96c26bf468f22ffd9b5e6d5`.

| Candidate | Rubric/strict | Semantic | Format | Completeness | Calls | Tokens | Errors | Truncations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CONTROL | 72/96 | 80/96 | 88/96 | 80/96 | 96 | 19010 | 0 | 1 |
| ZERO | 0/96 | n/a | n/a | n/a | 0 | 0 | 0 | 0 |
| HYBRID P0 | 86/96 | 86/96 | 96/96 | 86/96 | 96 | 19220 | 0 | 9 |

Paired control -> hybrid: wrong-to-correct 21, correct-to-wrong 7,
unchanged correct 65, unchanged wrong 3, net
gain 14. No rerun or post-seal behavior change occurred.

| Candidate | code debug | code generation | factual | logic | math | NER | sentiment | summarization |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| control | 11/12 | 12/12 | 10/12 | 8/12 | 11/12 | 12/12 | 3/12 | 5/12 |
| hybrid | 12/12 | 12/12 | 11/12 | 6/12 | 10/12 | 12/12 | 11/12 | 12/12 |
