# Super Router Docker Certification

Status: `PASS_LOCAL_CONTAINER_CERTIFICATION`; registry push and remote inference not
certified.

| Item | Result |
|---|---|
| source | clean Git archive at `c5135b0` |
| tag | `futurecontingents/tokentriage-agent:local-super-router-c5135b0-single-amd64` |
| local OCI digest/image ID | `sha256:a4ea1427f9d30c8ce36b52737d2694d1b7fd917324c54e176df29964bd6c24bd` |
| platform | `linux/amd64` |
| local OCI content size (`docker image inspect`) | 57,275,209 bytes |
| local unpacked/virtual size (`docker images`) | 263 MB |
| entrypoint | `python -m tokentriage.main` |
| network during primary smoke | disabled |
| resource limits | 4 GB RAM, 2 CPU |

The 19-task representative validation batch completed in 0.584 seconds under the limits,
wrote 19 ordered public rows, produced 19 nonempty answers, and graded 19/19 against the
external validation key. Every public row contained exactly `task_id` and string
`answer`.

An upper-bound memory probe loaded all 98,309 facts into Python rows and reported 46.45
MiB usage (1.13% of the 4 GiB limit). Normal SQLite use is lazy and lower. The packaged
database passed `PRAGMA integrity_check`, contained 98,309 facts and seven sources, and
was opened without network.

## Failure matrix

| Profile | Result |
|---|---|
| normal 19-task offline exact run | pass; 19 rows, 19/19 correct |
| missing Fireworks configuration | pass; exact tasks local, unsupported task schema-safe empty fallback |
| duplicate task IDs | pass; two ordered duplicate-ID rows preserved with answers `5`, `12` |
| malformed top-level input | pass; controlled exit code 2 |
| forced kill during delayed provider request | pass; initialized 19-row checkpoint remained valid JSON |
| 4 GB / 2 CPU envelope | pass |
| linux/amd64 platform | pass |
| knowledge DB integrity/count/license manifest | pass |
| current source tests/static checks | 351 tests and Ruff pass |

The production scheduler is tuned for competition-sized batches. A 3,792-task container
input initialized all public rows and then declined inference to preserve its global
deadline; large benchmark evaluation therefore uses the host evaluator, not the
competition runtime. This is expected but must not be mistaken for 3,792-task Docker
throughput certification.

## Image-content and security audit

The `/app` filesystem contains only runtime Python, the normalized SQLite database,
source/build manifests, license notices, attribution, and `requirements.txt`. It contains
no benchmarks, expected answers, reports, tests, raw data, Git metadata, `.env`, model
weights, or prior outputs. Image environment/history scans found no Fireworks key value,
authorization header, or private key. Runtime `FIREWORKS_API_KEY` and `ALLOWED_MODELS`
were absent from the built image.

The image was not pushed, so there is no independently verified registry digest.
