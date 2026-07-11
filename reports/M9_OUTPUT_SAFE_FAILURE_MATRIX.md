# M9 Output-Safe Failure Matrix

Release gate: **failed/incomplete**.

Retained evidence in `output/docker_failure_matrix_multi_model_final.json`
contains 19 cases. Thirteen valid-input cases retained valid exact-schema
`results.json`; malformed-input and read-only-output cases have expected
nonzero exits. The retained matrix does not cover the required 25-case M9
matrix, including all runtime-allowlist combinations and model-outside-allowlist
rejection in the clean candidate image.

The historical image tag was not reliably inspectable from the local Docker
daemon during this audit. Therefore the matrix could not be rerun against a
clean Git-archive M9 build, and forced-kill durability cannot be certified for
this release candidate.

## 2026-07-11 clean-image recheck

The clean Git-archive image
`futurecontingents/tokentriage-agent:m9-multi-model-accuracy-188e2f0-single-amd64`
was built successfully and wrote a valid ordered public `results.json` for both
full-M9 and Kimi-only constrained 77-task runs. This does not complete the
required 25-case matrix: the forced-kill, credentials, endpoint, parser, and
output-filesystem cases have not been rerun and recorded for this image.

The Kimi-only run is itself a release blocker. It recorded 63 routed tasks;
the remaining 14 rows were output-safe deadline fallbacks. The file stayed
valid, but those unresolved rows did not call Kimi, so the required Kimi-only
degradation contract is not satisfied under the frozen global deadline.
