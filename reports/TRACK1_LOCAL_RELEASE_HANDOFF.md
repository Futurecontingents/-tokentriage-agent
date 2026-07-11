# Local release handoff

Branch: `codex/track1-actual-models-rebuild`.

Architecture, source validation, and Docker pre-certification are complete.
The pre-cert image is linux/amd64, 46,655,291 bytes uncompressed and 46,311,389
bytes compressed, with entrypoint `python -m tokentriage.main`. The live 4 GB / 2
CPU canary exited 0 in 1.31 seconds, sampled 37.73 MiB peak, and was not OOM
killed. All 18 failure/output-safety and 16 allowlist/model profiles passed.

The final Git-archive commit, local tag, and image ID will be appended after the
release commit. No remote Git ref, Docker registry tag, website setting, or
competition submission may be changed.
