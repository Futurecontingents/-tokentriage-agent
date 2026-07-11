# M9 Release Handoff

Status: `M9_RELEASE_FAILED`. Do not push, tag, publish, or submit this state.

The clean source commit `188e2f005f36d329a0a6f1be32acae5f6a4f894f` and its
Git-archive linux/amd64 image are reproducible, but this is not a release tag.
The required Kimi-only constrained run reached the frozen global deadline after
63/77 routed tasks and left 14 valid output-safe fallback rows without a Kimi
call. Completing those calls requires changing the frozen deadline policy or a
materially faster evaluator environment, neither of which is authorized by the
release-recovery brief. The 25-case clean-image failure matrix also remains
incomplete.

Fresh clean-image evidence before the blocker:

| Mode | External strict grade | Remote calls | Provider tokens | Local routes |
|---|---:|---:|---:|---:|
| Full M9 | 77/77 | Kimi 48, DeepSeek 3, GLM 0 | 6,003 | quantity 6, Python output 10, explicit JSON 10 |
| Kimi-only | 60/77 | Kimi 41, GLM 0, DeepSeek 0 | 4,669 | quantity 6, Python output 8, explicit JSON 8 |

Both runs used only `task_id` and `prompt` at runtime and external validator
grading. In Kimi-only mode, no forbidden model was called; the failure is the
deadline fallback for the final 14 unresolved rows, not a model-allowlist leak.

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
