# Super Router Benchmark Integrity

Status: `PASS` for structural integrity; external-validity risk remains.

The generated suite contains 19,000 tasks: 11,416 development, 3,792 validation, and
3,792 sealed. Each of nine major domains has 40 family IDs, with families 0–23, 24–31,
and 32–39 assigned exclusively to development, validation, and sealed.

Automated checks found:

- zero duplicate normalized prompts;
- zero family overlap across splits;
- zero cross-split near-duplicate skeletons under the recorded audit heuristic;
- zero runtime rows containing fields other than `task_id` and `prompt`;
- zero task-ID answer-leakage findings;
- zero invalid expected answers;
- zero ambiguous or unreachable generated tasks;
- zero validator imports from production `tokentriage` code.

Runtime/key hashes are frozen in
`benchmarks/super_router/manifests/benchmark_manifest.json`. The sealed key is consumed
only by the external grading phase of the one-pass runner and is excluded from Docker.

The suite is project-generated and structurally regular. Perfect or near-perfect local
results can still reflect generator/solver alignment. Consequently this audit is
necessary but not sufficient for release promotion.
