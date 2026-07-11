# Local Release Handoff

## Release decision

`LOCAL_SAFE_TOKEN_RELEASE_PASSED`

The immutable runtime release remains source commit
`4d3e45a409b213b21bb349b71837506b5b972726`, containing runtime-profile commit
`32c78db96615796c8a31453bb57465124939a25c`. The release-metadata commit that
updates this report does not change any Docker-copied or runtime file.

## Exact submission values

Docker image:
`futurecontingents/tokentriage-agent:local-safe-token-32c78db-single-amd64`

GitHub:
`https://github.com/Futurecontingents/-tokentriage-agent/tree/codex/local-architecture-lab`

## Published artifacts

- branch: `codex/local-architecture-lab`
- runtime source commit: `4d3e45a409b213b21bb349b71837506b5b972726`
- runtime profile commit: `32c78db96615796c8a31453bb57465124939a25c`
- annotated tag: `local-safe-token-32c78db`
- tag target: `4d3e45a409b213b21bb349b71837506b5b972726`
- Docker digest: `sha256:9853772f99ab8ab493f87cb943fc576d523251f1b7beb0f2b0a3dbe7d5341672`
- remote media type: `application/vnd.oci.image.manifest.v1+json`
- remote platform: `linux/amd64`
- remote manifest: one image manifest; no attestation or `unknown/unknown` child
- remote pull and minimal-environment smoke: passed

## Frozen architecture

The image keeps the measured route exactly:

```text
strict input and early typed checkpoint
-> proof-backed fully consumed quantity whitelist
-> exact contract-verified local answer when accepted
-> otherwise one generic strict-final/no-reasoning Kimi K2P6 request
-> contract-native parsing with sole-candidate preservation
-> atomic output checkpoint
```

The effective image uses `RUN_MODE=router`, `ACCURACY_MODE=true`, and
`MAX_REMOTE_ATTEMPTS=1`. In this repository, accuracy mode is the gate that
restricts deterministic routing to the proof-backed whitelist; setting it to
false would not reproduce the frozen candidate. There is no separate
`ENABLE_DETERMINISTIC_QUANTITY` setting and no `FIREWORKS_TEMPERATURE` setting;
the quantity path is selected by the accuracy-mode router and the provider call
uses its code-level temperature-zero default.

## Verification summary

- full pytest: 208 passed
- candidate-owned changed-path Ruff: passed
- `git diff --check`: passed
- repository-wide Ruff: 22 inherited findings outside the candidate-owned path;
  not modified for this release
- corrected-77 fresh reproduction: 70/77 strict, 73 calls, 7,865 provider
  tokens, 84 seconds wall, 38.53 MiB sampled peak memory
- local quantity accepts: 4/4 strictly correct, zero observed false accepts
- maximum remote attempts observed per task: one
- output-safe Docker matrix: 19/19 cases passed
- focused quantity/fallback/schema probe: passed
- rebuilt image: 46,607,604 bytes, `linux/amd64`, explicit Python entrypoint
- image leakage/history inspection: passed
- remote manifest and fresh-pull smoke: passed

Provider drift improved the frozen reproduction from the measured 69/77 to
70/77 and changed tokens from 7,846 to 7,865. The route, four local accepts,
call count, one-attempt behavior, and public contract remained unchanged.

## Rollback

`futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64`

## Evaluator interpretation

- If scored successfully above C0/V6, the exact quantity route likely recovered
  at least one hidden task.
- If scored successfully at the same accuracy with fewer tokens, the local exact
  bypass remains useful for token reduction.
- If scored successfully with lower accuracy, investigate hidden-distribution
  mismatch or unsafe quantity recognition and revert.
- If `OUTPUT_MISSING`, capture evaluator timing and environment evidence; the
  release failed despite the output-safe matrix.
- If `INFRA_ERROR`, recheck remote-manifest and evaluator compatibility.
- If timeout occurs, reduce provider/global budgets while preserving early
  output and finalization reserve.

The competition website was not opened, edited, or submitted by this release.
