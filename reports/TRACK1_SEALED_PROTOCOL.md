# Fresh sealed protocol

Finalists were frozen in `TRACK1_FINALIST_MANIFEST.json` before generation;
manifest SHA-256 is
`fdc83a684441b28813e41fe21e6b410ace937160df180f9dbd4a08776f3f95c9`.

The credential-free generator process received only
`benchmarks/track1_rebuild/sealed_spec.json`. It did not receive candidate
outputs, failures, routing rules, rankings, or old sealed failure details. The
136-task seal contains 16 tasks in each of eight core categories, eight mixed
tasks, 16 long-context tasks, and 24 contract-adversarial tasks. Stable factual
records include source labels; math, logic, code, JSON, and spans were audited
programmatically.

Runtime and key hashes are
`0e979f33845a2b624a50f36a4f37d5ca39f0611aa935994e35b5a56fa516788d`
and `4dc2f6018e4544c6a5e59bd1d5eb2bd61c290deabb013cdb4cbe81e635b0d64d`.
The runtime contained only `task_id` and `prompt`. All five outputs completed
in one bundle—272 calls, 482,897 tokens, zero provider errors—before the key was
opened. No finalist was changed or rerun afterward.
