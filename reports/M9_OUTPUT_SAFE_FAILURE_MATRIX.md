# M9 Output-Safe Failure Matrix

Release gate: **passed**. The frozen machine-readable definition is
`reports/M9_CERTIFICATION_MATRIX.json`; raw non-versioned case artifacts are in
`/tmp/m9-43443be-certification-20260711214105/m9_certification_matrix_25.json`.
They contain no real credentials.

Candidate: `43443be489b7894668e6166dba3c163ba16d588f` / local image
`futurecontingents/tokentriage-agent:m9-multi-model-accuracy-43443be-single-amd64`
(`sha256:7abd3d5a29ca1b5de6563c4c1601789476e5df6dc19817e012f81d87a52945ca`,
linux/amd64). Every case ran with the final public contract: a JSON list whose
emitted rows contain exactly `task_id` and `answer`.

| ID | Case | Exit | Public result | Checkpoint/order | Pass |
|---|---|---:|---|---|---|
| 01 | no network | 0 | 2 valid rows | valid and ordered | yes |
| 02 | missing credentials | 0 | 2 valid rows | valid and ordered | yes |
| 03 | invalid credentials | 0 | 2 valid rows | valid and ordered | yes |
| 04 | missing base URL | 0 | 2 valid rows | valid and ordered | yes |
| 05 | unreachable endpoint | 0 | 2 valid rows | valid and ordered | yes |
| 06 | forced task exception | 0 | 2 valid rows | valid and ordered | yes |
| 07 | forced parser failure | 0 | 2 valid rows | valid and ordered | yes |
| 08 | forced provider timeout | 0 | 2 valid rows | valid and ordered | yes |
| 09 | empty input | 0 | valid empty list | valid | yes |
| 10 | malformed JSON | 2 | no result expected | input rejected | yes |
| 11 | top-level object | 2 | no result expected | input rejected | yes |
| 12 | missing task ID | 2 | no result expected | input rejected | yes |
| 13 | duplicate task ID | 2 | no result expected | input rejected | yes |
| 14 | invalid task structure | 2 | no result expected | input rejected | yes |
| 15 | missing output parent | 0 | 2 valid rows | valid and ordered | yes |
| 16 | read-only output | 3 | no result expected | explicit output error | yes |
| 17 | 48 MiB memory limit | 0 | 2 valid rows | valid and ordered | yes |
| 18 | forced kill | 137 | 2 valid rows | latest atomic checkpoint valid and ordered | yes |
| 19 | Kimi + GLM allowlist | 0 | 1 valid row | Kimi request only | yes |
| 20 | Kimi + DeepSeek allowlist | 0 | 1 valid row | Kimi request only | yes |
| 21 | GLM-only allowlist | 0 | 1 valid row | GLM request only | yes |
| 22 | DeepSeek-only allowlist | 0 | 1 valid row | DeepSeek request only | yes |
| 23 | empty allowlist | 0 | 1 valid fallback row | no remote request | yes |
| 24 | missing allowlist | 0 | 1 valid fallback row | no remote request | yes |
| 25 | explicit model outside allowlist | 0 | 1 valid fallback row | no remote request | yes |

Result: **25 passed, 0 failed**. Cases 01–18 used the existing
`run_output_safe_docker_matrix.py` failure injections. Cases 19–25 used a local
mock endpoint with a synthetic key; it recorded selected model IDs but never
contacted Fireworks. Short matrix cases were not memory-sampled individually;
their 4 GB / 2 CPU limits and OOM state were recorded. The preserved full
77-task runs supply the measured 39.98 MiB and 55.33 MiB sampled peaks.

The forced-kill exit code is not itself a successful program exit. The passing
property is that the already-written public checkpoint remained parseable,
ordered, and exact-schema after exit 137. No diagnostics were included in
public `results.json`; the atomic writer uses temporary replacement and retains
the latest completed checkpoint.
