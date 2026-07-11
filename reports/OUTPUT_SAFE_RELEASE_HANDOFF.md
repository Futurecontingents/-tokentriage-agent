# Output-safe release handoff

This handoff is local-only. Do not run push or submission commands until the
owner reviews the final matrix and explicitly authorizes publication.

## Candidate identity

- Repository: `/Users/namem/Documents/tokentriage-agent-output-repair`
- Branch: `codex/output-missing-repair`
- Runtime checkpoint commit: `6ad3f3ba53cbc67f13b937ad7a75ce697dc07e5a`
- Local tag: `v6-output-safe-6ad3f3b`
- Docker tag: `futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64`
- Local image ID/digest: `sha256:f667a93bfd80a08e1b2d88bdd09606db4604231d1cac05a693f58d2e404146f1`
- Image size: 46,605,198 bytes
- GitHub URL: `https://github.com/Futurecontingents/-tokentriage-agent`
- Submission image string: `futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64`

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
git push origin v6-output-safe-6ad3f3b
```

## Rebuild final single-platform image

Build only from the recorded annotated tag through a clean Git archive/context:

```bash
cd /Users/namem/Documents/tokentriage-agent-output-repair
rm -rf /tmp/tokentriage-v6-output-safe-context
mkdir -p /tmp/tokentriage-v6-output-safe-context
git archive v6-output-safe-6ad3f3b | \
  tar -x -C /tmp/tokentriage-v6-output-safe-context
docker buildx build \
  --platform linux/amd64 \
  --provenance=false \
  --sbom=false \
  --load \
  -t futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64 \
  /tmp/tokentriage-v6-output-safe-context
```

## Owner-only Docker publication and inspection

```bash
docker push futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64
docker buildx imagetools inspect \
  futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64
```

The remote inspection must show one
`application/vnd.oci.image.manifest.v1+json` manifest for `linux/amd64` and no
unknown/unknown attestation manifest.

## Submission form values

- Docker image: `futurecontingents/tokentriage-agent:v6-output-safe-6ad3f3b-single-amd64`
- GitHub repository: `https://github.com/Futurecontingents/-tokentriage-agent`

Do not use `latest`. Do not submit until the pushed source commit/tag and remote
image digest match this report.
