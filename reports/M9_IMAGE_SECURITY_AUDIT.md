# M9 Image Security Audit

Release gate: **not certifiable**.

The Dockerfile has a narrow runtime copy list and `.dockerignore` excludes
`.env`, Git metadata, benchmarks, tests, reports, scripts, model files, output,
and caches. The unit test confirms no evaluator module is copied.

However, Docker reported `No such image` when inspecting the expected historical
tag, despite a later image-list row with the expected name. The candidate was
therefore not reliably addressable for inspection. Its filesystem, history,
environment, manifest, size, and linux/amd64 entrypoint could not be certified.
No clean-archive replacement image was built because the fresh stress release
gate had already failed. Absence of secrets and research leakage is therefore
not release-certified.
