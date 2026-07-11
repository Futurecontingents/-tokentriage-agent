# Local release handoff

Branch: `codex/track1-actual-models-rebuild`.

Architecture, source validation, and Docker pre-certification are complete.
The pre-cert image is linux/amd64, 46,655,291 bytes uncompressed and 46,311,389
bytes compressed, with entrypoint `python -m tokentriage.main`. The live 4 GB / 2
CPU canary exited 0 in 1.31 seconds, sampled 37.73 MiB peak, and was not OOM
killed. All 18 failure/output-safety and 17 allowlist/model profiles passed.

## Immutable local release

- release source commit: `b43833c99adb40be0d1ec5067a134d4eda0a8f04`;
- local image: `futurecontingents/tokentriage-agent:track1-actual-models-b43833c-single-amd64`;
- image ID: `sha256:271820d05e29ab9eec4966715048d09078cfa304e12c9b83e06ee6ab351da508`;
- platform: linux/amd64;
- size: 46,617,781 bytes uncompressed, 46,273,677 bytes compressed;
- entrypoint: `python -m tokentriage.main`;
- workdir: `/app`.

The exact Git-archive image repeated all 18 failure/output-safety and 17
allowlist/model profiles with zero failures. Its live 4 GB / 2 CPU canary exited
0 in 3.36 seconds, sampled 38.05 MiB peak, was not OOM killed, and returned the
expected exact public row.

No remote Git ref, Docker registry tag, website setting, or competition
submission was changed.
