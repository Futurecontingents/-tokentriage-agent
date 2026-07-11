# Track 1 Docker certification

Pre-cert image: `tokentriage-agent:track1-rebuild-precert`.

- platform: linux/amd64;
- entrypoint: `python -m tokentriage.main`;
- uncompressed size: 46,655,291 bytes;
- compressed Docker archive: 46,311,389 bytes;
- constrained live canary: 4 GB, 2 CPU, 1.31 seconds, 37.73 MiB sampled peak,
  exit 0, OOM false;
- public canary: `[{'task_id': 'Canary / 001', 'answer': 'February'}]`.

All 18 failure/output-safety profiles passed: missing/invalid credentials,
missing base URL, unreachable provider, forced task/parser/timeout failures,
invalid/empty/duplicate inputs, output failures, 48 MB memory, and forced-kill
checkpoint durability.

All 16 current-model profiles passed: short/full MiniMax, short/full Kimi, JSON
array, comma list, space list, MiniMax-only, Kimi-only, MiniMax+Kimi,
Gemma-only blocked, one unavailable model, missing/empty allowlist, long context,
and duplicate/case-sensitive task-ID alignment. Observed mock request models
matched the expected exact or proven-compatible IDs.

The runtime copy contains no benchmarks, reports, scripts, tests, `.env`, or
Git metadata. The clean Git-archive image must reproduce these properties.
