# Output-safe release handoff

This handoff is local-only. Do not run push or submission commands until the
owner reviews the final matrix and explicitly authorizes publication.

## Candidate identity

- Repository: `/Users/namem/Documents/tokentriage-agent-output-repair`
- Branch: `codex/output-missing-repair`
- Commit: pending final local checkpoint
- Local tag: pending `v6-output-safe-<short-commit>`
- Docker tag: pending
- GitHub URL: `https://github.com/Futurecontingents/-tokentriage-agent`
- Submission image string: pending

## Re-run full verification

```bash
cd /Users/namem/Documents/tokentriage-agent-output-repair
PYTHONDONTWRITEBYTECODE=1 \
/Users/namem/Documents/tokentriage-agent/.venv/bin/python \
-m pytest -q -p no:cacheprovider
/Users/namem/Documents/tokentriage-agent/.venv/bin/python \
-m ruff check <changed-python-paths>
git diff --check
```

## Owner-only Git publication

```bash
cd /Users/namem/Documents/tokentriage-agent-output-repair
git push origin codex/output-missing-repair
git push origin v6-output-safe-<short-commit>
```

## Rebuild final single-platform image

Build only from the recorded clean Git archive/context:

```bash
docker buildx build \
  --platform linux/amd64 \
  --provenance=false \
  --sbom=false \
  --load \
  -t futurecontingents/tokentriage-agent:v6-output-safe-<short-commit>-single-amd64 \
  <clean-archive-context>
```

## Owner-only Docker publication and inspection

```bash
docker push futurecontingents/tokentriage-agent:v6-output-safe-<short-commit>-single-amd64
docker buildx imagetools inspect \
  futurecontingents/tokentriage-agent:v6-output-safe-<short-commit>-single-amd64
```

The remote inspection must show one
`application/vnd.oci.image.manifest.v1+json` manifest for `linux/amd64` and no
unknown/unknown attestation manifest.

## Submission form values

- Docker image: pending exact final tag
- GitHub repository: `https://github.com/Futurecontingents/-tokentriage-agent`

Do not use `latest`. Do not submit until the pushed source commit/tag and remote
image digest match this report.
