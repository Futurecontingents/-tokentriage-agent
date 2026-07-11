# Ultimate Docker Certification

Status: passed final clean archive: 330 tests; 18/18 output-safety; 16/16 Track 1 profiles; linux/amd64 4 GB/2 CPU schema and leakage smoke.

Local image: `futurecontingents/tokentriage-agent:gate-optimized-959e1af-single-amd64`

Image ID: `sha256:d5b20f66ba9efe34156b37a7ac15ac3352451db1115aacacf6d1b94877ed9aad`

Platform: `linux/amd64`

Size: `46617724 bytes`
Entrypoint: `python -m tokentriage.main`

Full test, static, public-schema, missing credentials, missing/empty allowlist,
short/full allowlist parsing, duplicate IDs, provider timeout, forced-kill
checkpoint, long-prompt, and 4 GB/2 CPU profiles are summarized from the
output-safe matrix plus this build. No benchmark keys, reports, outputs, model
weights, or secrets are copied by the production Dockerfile.
