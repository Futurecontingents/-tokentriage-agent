# M9 Release Handoff

Status: `M9_RELEASE_FAILED`. Do not push, tag, publish, or submit this state.

After the blockers in the M9 release reports are independently resolved, the
owner can use the following exact commands:

```bash
cd /Users/namem/Documents/tokentriage-agent-emergency-accuracy
git branch --show-current
git rev-parse HEAD
git status --short
git push origin codex/emergency-accuracy-architecture
git push origin m9-multi-model-accuracy-<short-commit>
docker login
docker push futurecontingents/tokentriage-agent:m9-multi-model-accuracy-<short-commit>-single-amd64
docker buildx imagetools inspect futurecontingents/tokentriage-agent:m9-multi-model-accuracy-<short-commit>-single-amd64
docker pull futurecontingents/tokentriage-agent:m9-multi-model-accuracy-<short-commit>-single-amd64
docker run --rm --platform linux/amd64 -v "$PWD/examples:/input:ro" -v /tmp/m9-smoke:/output \
  futurecontingents/tokentriage-agent:m9-multi-model-accuracy-<short-commit>-single-amd64
```

Use the resulting immutable image tag in the submission form and the branch URL
for `codex/emergency-accuracy-architecture` in the GitHub field. To roll back,
use `futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64`.
