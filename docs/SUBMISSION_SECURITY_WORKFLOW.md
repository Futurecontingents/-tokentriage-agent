# Submission Security Workflow

This workflow keeps competition iteration honest, reproducible, and safe.

1. Keep experiments local until they are stable.
2. Do not push every intermediate benchmark idea.
3. Do not commit model weights, generated outputs, caches, `.env`, or credentials.
4. Keep the public repository honest and sufficient for judging.
5. Before final submission, push the stable code that corresponds to the submitted Docker image.
6. Do not submit a Docker image whose behavior materially differs from public source if public source is required.
7. Use explicit git tags: `submission-v1`, `submission-v2`, and `submission-final`.
8. Use explicit Docker tags: `futurecontingents/tokentriage-agent:v1`,
   `futurecontingents/tokentriage-agent:v2`, and
   `futurecontingents/tokentriage-agent:final`.
9. Do not rely only on `latest` when comparing submissions.
10. During active competition, avoid pushing experimental half-finished
    architecture. Push stable, tested submission candidates.

This is release discipline, not secrecy. The repository should show the real
submission behavior, the limitations, and the evidence behind each candidate.
