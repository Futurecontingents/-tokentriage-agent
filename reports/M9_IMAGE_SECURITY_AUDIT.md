# M9 Image Security Audit

Release gate: **passed**.

| Property | Measured result |
|---|---|
| Source commit | `43443be489b7894668e6166dba3c163ba16d588f` |
| Image | `futurecontingents/tokentriage-agent:m9-multi-model-accuracy-43443be-single-amd64` |
| Image ID / local digest | `sha256:7abd3d5a29ca1b5de6563c4c1601789476e5df6dc19817e012f81d87a52945ca` |
| Platform | `linux/amd64` |
| Size | 46,615,948 bytes |
| Entrypoint | `python -m tokentriage.main` |
| Build form | clean Git archive; provenance and SBOM disabled |

Runtime-file SHA-256 checks matched the release commit for `requirements.txt`,
the production registry, `runtime.py`, `router.py`, `main.py`, and
`io_contract.py`. `Dockerfile` is intentionally not copied into `/app`.

Direct filesystem inspection found only the explicit runtime copy list. It
found no `.env`, Git metadata, `benchmarks/`, `tests/`, `reports/`, `scripts/`,
`output/`, model weights, or evaluator-only `benchmark_validators.py`. The
Dockerfile and `.dockerignore` enforce the same boundary; the image history
contained only base-image and Dockerfile build instructions and exposed no
credential-bearing command. The exact image started successfully under the
4 GB / 2 CPU profile used by the certification cases; no matrix case was OOM
killed.

This is a local-image identity, not a registry-published digest. No Docker push
occurred.
