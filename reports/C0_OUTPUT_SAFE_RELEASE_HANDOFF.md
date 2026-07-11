# C0 output-safe release handoff

This file is local-only. Do not push, publish, or submit until the owner reviews
the completed gate. Exact commit, tag, image identity, and commands will be
filled only after the clean-archive Docker matrix passes.

## Candidate identity

- Repository: `/Users/namem/Documents/tokentriage-agent-c0-output-safe`
- Branch: `codex/c0-output-safe`
- GitHub: `https://github.com/Futurecontingents/-tokentriage-agent`
- Rollback image: `futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64`
- Runtime commit: `d2fa608c47fa42307036a38b6846992bdd06a243`
- Annotated local tag: `c0-output-safe-d2fa608`
- Docker image: `futurecontingents/tokentriage-agent:c0-output-safe-d2fa608-single-amd64`
- Local image ID/digest: `sha256:cf4f60b4ec05593e0614a7356506da936c0d437e7313fe40dc34a0721fe20d54`
- Platform/size: `linux/amd64`, 46,605,972 bytes

Gate: `C0_OUTPUT_SAFE_PASSED`; `RELEASE_READY`. No publication action has run.

## Re-run verification

```bash
cd /Users/namem/Documents/tokentriage-agent-c0-output-safe
PYTHONDONTWRITEBYTECODE=1 \
/Users/namem/Documents/tokentriage-agent/.venv/bin/python \
-m pytest -q -p no:cacheprovider
git diff --check
```

## Owner-only publication commands

```bash
cd /Users/namem/Documents/tokentriage-agent-c0-output-safe
git push origin codex/c0-output-safe
git push origin c0-output-safe-d2fa608

docker login
docker push futurecontingents/tokentriage-agent:c0-output-safe-d2fa608-single-amd64
docker buildx imagetools inspect \
  futurecontingents/tokentriage-agent:c0-output-safe-d2fa608-single-amd64
```

Remote inspection must show one `linux/amd64` image manifest and no attestation
manifest. The exact submission values are:

- Image: `futurecontingents/tokentriage-agent:c0-output-safe-d2fa608-single-amd64`
- GitHub: `https://github.com/Futurecontingents/-tokentriage-agent`
- Rollback: `futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64`

## Outcome interpretation

- `OUTPUT_MISSING`: treat as a runtime/platform regression and roll back to V6.
- Valid output but accuracy below gate: C0 direct quality is insufficient; do
  not infer a runtime failure.
- Accuracy passes with high tokens: C0 establishes the accuracy baseline; resume
  token-efficiency routing only against the same frozen grader.
- Timeout with partial typed rows: deadline fallback worked, but sequential C0
  is too slow for that evaluator task count.
