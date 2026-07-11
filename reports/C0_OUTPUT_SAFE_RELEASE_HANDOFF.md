# C0 output-safe release handoff

This file is local-only. Do not push, publish, or submit until the owner reviews
the completed gate. Exact commit, tag, image identity, and commands will be
filled only after the clean-archive Docker matrix passes.

## Candidate identity

- Repository: `/Users/namem/Documents/tokentriage-agent-c0-output-safe`
- Branch: `codex/c0-output-safe`
- GitHub: `https://github.com/Futurecontingents/-tokentriage-agent`
- Rollback image: `futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64`
- C0 commit/tag/image: pending final gate

## Outcome interpretation

- `OUTPUT_MISSING`: treat as a runtime/platform regression and roll back to V6.
- Valid output but accuracy below gate: C0 direct quality is insufficient; do
  not infer a runtime failure.
- Accuracy passes with high tokens: C0 establishes the accuracy baseline; resume
  token-efficiency routing only against the same frozen grader.
- Timeout with partial typed rows: deadline fallback worked, but sequential C0
  is too slow for that evaluator task count.
