# Submission Checklist

Use this checklist before every lablab submission update. Record exact tags and
scores instead of relying on mutable `latest` labels.

## Repository

- [ ] GitHub repository is public.
- [ ] MIT license is present at repository root.
- [ ] README is complete and describes project, Track 1 strategy, Docker usage,
  env vars, Fireworks fallback, optional local model path, and proxy benchmark limits.
- [ ] `docs/SUBMISSION.md` is current.
- [ ] `docs/SUBMISSION_SECURITY_WORKFLOW.md` is current.
- [ ] Final source commit is tagged, for example `submission-v2`.
- [ ] No `.env`, API keys, credentials, model weights, generated outputs, caches,
  or temporary Docker contexts are committed.

## Docker Image

- [ ] Docker image is public.
- [ ] Exact Docker tag is recorded: `futurecontingents/tokentriage-agent:v2`.
- [ ] Image is built for `linux/amd64`.
- [ ] Image compressed size is under 10GB.
- [ ] Docker smoke passes locally.
- [ ] Container reads `/input/tasks.json`.
- [ ] Container writes `/output/results.json`.
- [ ] `/output/results.json` schema is exactly `[{"task_id": "...", "answer": "..."}]`.
- [ ] Container exits 0 on success.
- [ ] No `.env` file is required in the image.
- [ ] Fireworks credentials and `ALLOWED_MODELS` are read only from runtime env.

## Submission Assets

- [ ] lablab title, summary, and description are complete.
- [ ] GitHub repository URL is set.
- [ ] Docker image URL and exact tag are set.
- [ ] Video is uploaded.
- [ ] Cover image is uploaded.
- [ ] Pitch deck is uploaded if requested.
- [ ] Score/leaderboard result is recorded after scoring.

## Post-Score

- [ ] Record accuracy, token count, pass/fail state, Docker tag, and git tag.
- [ ] If accuracy gate fails, do not optimize tokens first. Fix accuracy and
  output validity before token thrift.
