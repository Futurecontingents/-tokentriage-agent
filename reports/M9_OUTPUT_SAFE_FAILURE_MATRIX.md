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
