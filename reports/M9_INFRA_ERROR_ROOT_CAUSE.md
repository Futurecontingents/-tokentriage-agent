# M9 INFRA_ERROR Root Cause

## Confirmed cause

The candidate tag entered for the M9 submission was not available in Docker
Hub. The audited submitted-candidate value from the release handoff was:

```text
futurecontingents/tokentriage-agent:m9-multi-model-accuracy-43443be-single-amd64
```

On 2026-07-11, both remote manifest inspection and an isolated Docker-config
pull returned `not found`. The local daemon did contain a tag with that name,
but the preceding M9 handoff explicitly recorded that no Docker push occurred.
That local/remote mismatch is sufficient to explain an evaluator `INFRA_ERROR`:
the evaluator could not pull the submitted image.

The competition form itself is not accessible from this task, so the submitted
text cannot be independently read. This diagnosis is conditional only on the
candidate tag provided in the incident brief; no alternate remote tag was found
or inferred.

## Corrected artifact validation

The unchanged runtime commit
`43443be489b7894668e6166dba3c163ba16d588f` was rebuilt from a clean Git archive
as:

```text
futurecontingents/tokentriage-agent:m9-infrafix-43443be-single-amd64
```

It was pushed successfully. Docker Hub reports one OCI image manifest at:

```text
sha256:7abd3d5a29ca1b5de6563c4c1601789476e5df6dc19817e012f81d87a52945ca
```

It is a single `linux/amd64` image built with provenance and SBOM disabled, not
a multi-platform index or an `unknown/unknown` attestation child. An isolated
Docker configuration pulled the tag without credentials and ran a no-network
evaluator-style smoke successfully.

## Ruled out for the corrected artifact

- Entrypoint and imports: `python -m tokentriage.main`; import smoke passed.
- Public I/O: no-network and credentialed smokes both exited 0 and wrote valid
  exact-schema `results.json`.
- Packaging: 25/25 output/allowlist/path safety cases passed on the new tag.
- Architecture/resources: image is `linux/amd64`; 4 GB/2 CPU smokes and the
  48 MiB initialization case passed without OOM.
- Environment parsing: missing/empty allowlist, Kimi-only and multi-model
  allowlists, invalid credentials, missing base URL, and no-network cases all
  preserve valid public output rather than crash.
