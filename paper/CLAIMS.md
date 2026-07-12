# Claim-to-Evidence Map

The machine-readable registry is `data/evidence_registry.csv`. This file maps
the main narrative claims for human review.

| Claim | Evidence | Classification |
|---|---|---|
| A0 scored 115/128 with 25,798 tokens | `output/post_895/sealed128_A0.json` | `SEALED_LOCAL_EVALUATION` |
| A6 scored 119/128 with 23,634 tokens | `output/post_895/sealed128_A6.json` | `SEALED_LOCAL_EVALUATION` |
| A6.1 scored 119/128 with 24,140 tokens and 14 truncations | `output/post_895_a61/sealed128_A61.json` | `SEALED_LOCAL_EVALUATION` |
| A0 to A6.1 had six gains and two losses | paired recomputation from the two frozen JSON artifacts | `SEALED_LOCAL_EVALUATION` |
| A6.1 per-domain counts sum to 119/128 | `paper/data/per_domain_results.csv` and frozen A6.1 JSON | `SEALED_LOCAL_EVALUATION` |
| 371 tests passed | `reports/POST895_A61_RELEASE_HANDOFF.md` | `UNIT_TEST_RESULT` |
| 19/19 output-safety cases passed | `output/post_895_a61/final_output_safe_matrix.json` | `CONTAINER_SMOKE` |
| 16/16 routing profiles passed | `output/post_895_a61/final_docker_profiles.json` | `CONTAINER_SMOKE` |
| A6.1 image is a single linux/amd64 OCI manifest | live registry inspection recorded in the source audit | `CONTAINER_SMOKE` |
| A6.1 image digest is `sha256:6aa901304775ff86aaa692c0e5ea532d52d88afb879050248a124b88881fca08` | live Docker registry inspection | `CONTAINER_SMOKE` |
| The frozen tag dereferences to `3ac4e76bf503c09506c319ec07d9762d7c3394ef` | local and remote Git tag inspection | `UNIT_TEST_RESULT` |
| Historical public observation was 17/19 (89.5%) and 6,033 tokens | `reports/POST895_TOKEN_ACCOUNTING_AUDIT.md` plus user-provided release record | `OFFICIAL_PUBLIC_RESULT`, provenance caveat |

The validator checks the headline values, domain aggregation, release identity,
required generated tables, and prohibited claim patterns:

```bash
python paper/scripts/validate_claims.py
```
