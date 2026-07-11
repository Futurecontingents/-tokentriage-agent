# Local Architecture Lab Status

Last updated: 2026-07-11

## Goal

Find a deployable local or hybrid architecture that preserves near-C0 strict
accuracy while materially reducing Fireworks usage under the competition
resource limits.

## Repository

- worktree: `/Users/namem/Documents/tokentriage-agent-local-architecture-lab`
- branch: `codex/local-architecture-lab`
- base: C0 handoff `ec3aa3676168ed84995fa11dc40c359b4a5464c7`
- existing worktrees: read-only

## Current phase

Complete. H1 quantity proof to one-shot C0 scored 69/77 on host and in the
constrained linux/amd64 image. Docker used 73 calls and 7,846 provider tokens.

## Frozen control

- corrected suite: 77 tasks
- SHA-256: `48a945f6b1c0e23698ae2d7da9ce10ad92bea381f535b760a46c358a919514d4`
- C0 production reproduction: 68/77, 77 calls, 8,245 provider tokens,
  82.99 seconds
- historical direct artifact: 70/77, 77 calls, 8,246 provider tokens

## Guardrails

- No benchmark labels or validators enter runtime selection.
- Preferred peak RSS is at most 3.3 GB; experimental ceiling is 3.6 GB.
- No push, image publication, submission, credentials, or committed weights.

## Current decision

- Promote: `deterministic_quantity_v1` (4/4 accepted corrected tasks).
- Reject: all generative local-model acceptance routes.
- Candidate: H1/H7/H8; full and Docker gates passed.
