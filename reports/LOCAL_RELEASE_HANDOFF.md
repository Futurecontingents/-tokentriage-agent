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

## Exact next action

Build the clean-archive linux/amd64 image after the final checkpoint commit, then
run the inherited output-safe matrix and one constrained corrected-77 paired
check. If that differs materially from the host H1 result, keep C0.
