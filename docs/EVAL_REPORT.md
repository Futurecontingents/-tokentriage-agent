# Evaluation Report

## Evidence policy

Numerical results are classified using the taxonomy in
`research/data/evidence_registry.csv`. Competition observations, sealed local
evaluations, opened-seal regressions, diagnostics, synthetic stress, container
smoke, tests, access probes, and estimates are never pooled into one accuracy
series.

## Final stable release

The production identity is commit `53c4f85`, image
`futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64`, and
digest `sha256:7a90a20b319404c415fe05d7b6ebe52d4131e63cc8bb7d08dbc07ca717dfdb16`.

| Evidence | Tasks | Correct | Accuracy | Provider tokens | Classification |
|---|---:|---:|---:|---:|---|
| competition observation | 19 | ~17 | ~89.5% | 6,033 | `HISTORICAL_COMPETITION_OBSERVATION` |
| gate-optimized fresh seal | 96 | 86 | 89.58% | 19,220 | `SEALED_LOCAL_EVALUATION` |
| frozen control on same seal | 96 | 72 | 75.00% | 19,010 | `SEALED_LOCAL_EVALUATION` |

The competition row is user-provided historical evidence; no exact leaderboard
export is archived here. The local seal is project-generated and cannot verify
the hidden competition distribution.

Release-time reliability evidence recorded 330/330 unit tests, 18/18 output-
safety scenarios, and 16/16 Docker routing profiles. Current reconstruction
results are recorded in `reports/FINAL_STABLE_RELEASE_RECONSTRUCTION.md`.

## Post-release research

| Candidate | Suite | Correct | Accuracy | Provider tokens | Evidence | Promotion |
|---|---|---:|---:|---:|---|---|
| A0 | post895 seal128 | 115/128 | 89.84% | 25,798 | sealed local | control |
| A6 | post895 seal128 | 119/128 | 92.97% | 23,634 | sealed local | research-only |
| A6.1 | opened post-fix seal128 | 119/128 | 92.97% | 24,140 | opened-seal regression | rejected |

A6.1's competition gate failed and its score is unavailable. This must not be
reported as zero accuracy, and its 92.97% local figure is not an official result.
The central external-validity finding is that a local improvement did not
transfer reliably enough to justify promotion.

## Other diagnostic evidence

- M9 reached 77/77 and 6,143 tokens on a consumed corrected77 diagnostic, then
  failed production integration because allowlist forms could produce an empty
  usable-model intersection.
- MiniMax M3 scored 246/254 and Kimi K2P7 Code 247/254 on the same nonsealed
  model-screen aggregate, using 42,136 and 17,121 tokens respectively.
- On corrected77, Kimi K2P6 with reasoning disabled scored 68/77 using 8,198
  tokens; provider-default reasoning scored 67/77 using 48,463 tokens with ten
  truncations.
- Proof-backed quantity and explicit-literal paths were 4/4 and 24/24 on their
  accepted diagnostic cases. These are selective-precision results, not broad
  accuracy estimates.
- Compact local GGUF models did not meet quality/resource promotion gates.
- Six documented Gemma endpoint variants returned sanitized 404 responses.
  This is an access probe, not a Gemma quality evaluation.

Complete rows, sources, and limitations are in the two append-only registries.
