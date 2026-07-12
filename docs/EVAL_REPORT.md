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

## Local super-router research evidence

The independently generated super-router framework contains 19,000 tasks with 40
family IDs per domain and disjoint development/validation/sealed family ranges. The
integrity audit found no duplicate prompts, family overlap, runtime answer fields,
task-ID leakage, invalid expected answers, ambiguous tasks, or production-code imports
from validators.

| Candidate | Split | Correct/total | Local coverage | Accepted precision | False accepts | Provider tokens | Evidence |
|---|---|---:|---:|---:|---:|---:|---|
| S2 knowledge + exact | development | 11,199/11,416 | 98.10% | 100% | 0 | 0 | synthetic family-disjoint development |
| S2 knowledge + exact | validation | 3,654/3,792 | 96.36% | 100% | 0 | 0 | synthetic family-disjoint validation |

Validation coverage/precision by domain: factual 77%/100%, math 100%/100%,
logic 100%/100%, code 100%/100%, NER 100%/100%, sentiment 100%/100%, summary
100%/100%, formatting 100%/100%, and explicit mixed-choice 100%/100%. The
classifier reached 100% macro precision, recall, and F1 on validation.

These figures are generator-specific and not directly comparable to the stable fresh96
seal or competition observation. No Fireworks credential or runtime allowlist was
injected into the isolated worktree, so remote S3-S10 experiments are not reported as
executed.

The frozen one-pass local seal produced S1 3,192/3,792 (84.18%) and S2
3,764/3,792 (99.26%), both at 100% accepted precision and zero provider tokens. S2 had
572 paired gains and zero regressions versus S1. The same generated-suite limitation
applies, and S0/S3-S10 were unavailable on the seal. The clean-archive linux/amd64 S2
image passed a representative 19-task 4 GB/2 CPU offline smoke at 19/19 with valid public
output; this is container smoke evidence, not hidden accuracy.

## Whole-request architecture tournament

The frozen A6 obligation-led local tier was evaluated once on two independently authored
post-freeze suites. On 1,700 adversarial/control tasks it accepted 100/100 safe arithmetic
controls correctly, rejected all 1,500 unsafe traps, and rejected 100 safe knowledge
controls. Accepted precision was 100% at n=100 (95% Wilson 96.30%-100%); answerable-control
coverage was 50%. On a 3,500-task source-native external suite it accepted zero tasks,
including zero of 3,177 answerable tasks.

No Fireworks calls were possible because credentials, base URL, and runtime allowlist were
absent. Actual provider usage for this program is therefore 0 calls/0 tokens due
unavailability, not a token-efficiency success. A1-A5 and remote A8 remain unavailable.

Twelve 500-task constrained linux/amd64 runs of both stable and research-control images
had valid minimal outputs and one repeated output hash per image (the same hash across
both). Research-control p95 was 3.955 seconds with 48.57 MiB peak RSS. This certifies
offline mechanical determinism only. Final decision: `TOKENTRIAGE_NOT_READY`.
