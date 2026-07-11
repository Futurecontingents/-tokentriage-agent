# Local Accuracy / Token Pareto

| Candidate | Strict | Accuracy | Calls | Provider tokens | Wall time | Frontier |
|---|---:|---:|---:|---:|---:|---|
| H0 fresh frozen C0 | 68/77 | 88.31% | 77 | 8,245 | 82.99s | dominated by H1 |
| historical direct control | 70/77 | 90.91% | 77 | 8,246 | historical | accuracy reference |
| H1/H7/H8 quantity proof → C0 | 69/77 | 89.61% | 73 | 7,859 | 61.13s | Pareto |
| LOCAL_SAFE_TOKEN linux/amd64 | 69/77 | 89.61% | 73 | 7,846 | 85.45s task-latency sum | Pareto |
| H9 quantity proof local-only | 4/77 | 5.19% | 0 | 0 | <1s | zero-token diagnostic |
| Granite direct local | 6/16 | 37.50% | 0 | 0 | corrected prefix only | rejected |

H1 saves 386 provider tokens (4.68%), four calls (5.19%), and 21.86 seconds
while gaining one strict task versus the fresh C0 reproduction. It remains one
task below the historical direct artifact, satisfying the requested within-one
integrated gate. Accuracy-per-GB is not meaningful for H1 because the promoted
runtime bundles no local model; its memory/image footprint stays near C0.
