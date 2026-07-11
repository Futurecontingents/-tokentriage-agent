# Local Release Handoff

## Candidate

- branch: `codex/local-architecture-lab`
- architecture: quantity proof whitelist → one-shot C0 fallback
- public output: exactly `task_id` and `answer`
- remote boundary: unchanged centralized Fireworks provider
- local model in image: none
- baked runtime profile: `RUN_MODE=router`, `ACCURACY_MODE=true`, one remote
  attempt, C0 strict-final/no-reasoning/contract-native fallback

## Owner constraints

Do not push, publish, or submit until the final local commit, tag, image digest,
full tests, Ruff, diff check, linux/amd64 4 GB/2 CPU corrected-77 run, output
failure matrix, and leakage inspection are recorded below.

## Final local image

- tag: `futurecontingents/tokentriage-agent:local-safe-token-32c78db-single-amd64`
- digest: `sha256:9853772f99ab8ab493f87cb943fc576d523251f1b7beb0f2b0a3dbe7d5341672`
- architecture: `amd64`
- local size: 46,607,604 bytes
- build: clean Git archive, provenance false, SBOM false, local only
- model weights: none

The constrained no-network smoke passed under 4 GB/2 CPU. The inherited
18-case output-safe matrix reported zero failed expectations. The credentialed
corrected-77 container reproduced 69/77 with 73 calls and 7,846 provider
tokens; recorded per-task latencies summed to 85.45 seconds. Sampled live
memory was 37.89 MiB of the 4 GiB limit. Public rows contained exactly
`task_id` and `answer`.

## Exact next action

Review this report and the final diff. Do not rebuild, push, publish, or submit
from this handoff without owner approval.
