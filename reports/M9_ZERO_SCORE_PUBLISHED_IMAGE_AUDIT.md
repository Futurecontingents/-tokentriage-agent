# Published Image Audit

Audited image:
`futurecontingents/tokentriage-agent:m9-infrafix-43443be-single-amd64`.

| Field | Observed value |
|---|---|
| Remote/local digest | `sha256:7abd3d5a29ca1b5de6563c4c1601789476e5df6dc19817e012f81d87a52945ca` |
| Platform | `linux/amd64` single OCI manifest |
| Entrypoint | `python -m tokentriage.main` |
| Size | 46,615,948 bytes |
| Created | 2026-07-11T12:31:42Z |
| Baked output | no `/output/results.json` present |

The pulled runtime inventory includes the M9 package, registry JSON, and
requirements only; it contains neither `/input/tasks.json` nor a stale output
file. The image configuration sets the expected input/output paths, strict
allowlist mode, M9 deadlines, and registry path. `ALLOWED_MODELS`, credentials,
and base URL are not baked, as required. The old image therefore passed image
pull/entrypoint checks but retained the source parser defect.
