# Ultimate Docker Certification

Status: passed: 330 tests; 18/18 output-safety; 16/16 Track 1 profiles; linux/amd64 4 GB/2 CPU schema smoke.

Local image: `tokentriage-agent:ultimate-precert`

Image ID: `sha256:4c2c1ec35ed021be60f7ee8b528bb4a064cb0297c1a98be3715020d2ebbd68f1`

Platform: `linux/amd64`

Size: `46655293 bytes`
Entrypoint: `python -m tokentriage.main`

Full test, static, public-schema, missing credentials, missing/empty allowlist,
short/full allowlist parsing, duplicate IDs, provider timeout, forced-kill
checkpoint, long-prompt, and 4 GB/2 CPU profiles are summarized from the
output-safe matrix plus this build. No benchmark keys, reports, outputs, model
weights, or secrets are copied by the production Dockerfile.
