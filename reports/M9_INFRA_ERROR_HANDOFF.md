# M9 INFRA_ERROR Handoff

## Exact submission values

```text
Docker image:
futurecontingents/tokentriage-agent:m9-infrafix-43443be-single-amd64

Remote digest:
sha256:7abd3d5a29ca1b5de6563c4c1601789476e5df6dc19817e012f81d87a52945ca

GitHub:
https://github.com/Futurecontingents/-tokentriage-agent/tree/codex/emergency-accuracy-architecture
```

## Artifact identity

| Property | Value |
|---|---|
| Runtime source commit | `43443be489b7894668e6166dba3c163ba16d588f` |
| Image platform | `linux/amd64` |
| Local image ID | `sha256:7abd3d5a29ca1b5de6563c4c1601789476e5df6dc19817e012f81d87a52945ca` |
| Size | 46,615,948 bytes |
| Entrypoint | `python -m tokentriage.main` |
| Remote manifest | single `application/vnd.oci.image.manifest.v1+json` |
| Provenance/SBOM | disabled at build |

## Validation

- Old submitted-candidate tag: remote manifest and anonymous pull both returned
  `not found`; this is the confirmed infrastructure cause.
- New image: push succeeded; remote manifest inspection returned the exact
  digest above.
- Anonymous registry validation: isolated Docker-config pull succeeded, then a
  no-network 4 GB/2 CPU registry-copy smoke exited 0 with one valid public row.
- Local smokes: import, no-network, and credentialed minimal runs all exited 0
  with valid `results.json` containing only `task_id` and `answer`.
- Path/output: stale output was replaced atomically; missing input exited 2
  without a misleading result; the 25-case matrix passed 25/25, including
  forced-kill checkpoint preservation and missing/empty/partial allowlists.

No prompt, routing, model-role, or accuracy logic changed. The root cause was
publication, not runtime behavior. No credentials, `.env`, benchmark data,
tests, reports, Git metadata, or local outputs are in the runtime image.
