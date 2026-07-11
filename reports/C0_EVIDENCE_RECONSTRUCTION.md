# C0 evidence reconstruction

## Frozen provenance

- Source worktree: `/Users/namem/Documents/tokentriage-agent-overnight-search`
- Corrected suite: `benchmarks/heavy_corrected/hard80_v2.json`
- Suite SHA-256: `48a945f6b1c0e23698ae2d7da9ce10ad92bea381f535b760a46c358a919514d4`
- Oracle-free runtime SHA-256: `6ef6bdb8ac14bdf5cc9b1cfc2865aa1f883636908f20c9cf612c458c9dd44cd0`
- Runtime fields: `task_id`, `prompt`, and public `category` only
- Result artifact: `output/heavy_search/controls/C0_R1_corrected77.json`
- Result SHA-256: `3b564bf8a4dda3fed5354dd4cd5ccc5caa7fb11b64ea230e3ec0513d1bb4d681`
- Calls SHA-256: `c65fa188a9d4ddd3059331c4b9f4caea88216ec1ba88a0b960816366449cfa53`
- Metrics SHA-256: `9905bfb7e8a1817d11453cf3804a8c5544c758d67d2d5c22a698132f7c0c49b4`

The source suite corrected one wrong expected answer and removed three invalid
or ambiguous hard-80 rows. Historical hard-80 scores are therefore not directly
comparable. Expected answers and validators were used only by the external
grader and were never present in the runtime materialization.

## Exact historical C0 control

| Field | Value |
|---|---|
| Variant | `C0_R1_CORRECTED77` |
| Model | `accounts/fireworks/models/kimi-k2p6` |
| Prompt | `strict_final` |
| Response mode | `contract_native` |
| Reasoning | `none` |
| Temperature | `0.0` |
| Category prompts | false |
| Token caps | simple 256; default/reasoning 1024; code 1536; structured/summary 512 |
| Parser | `tokentriage.response_parser.parse_response` |
| Contract validator | `validate_contract_answer`, evaluator telemetry only |
| Strict grader | `validate_benchmark_answer`, out of process |
| Calls | 77, one per task |

Historical result: 70/77 strict (90.91%), 60/77 contract-valid, zero
truncations, 6,841 prompt tokens, 1,405 completion tokens, 8,246 total tokens,
0.7115 s p50, 1.2188 s p95, and 2.6388 s slowest call. Summed provider latency
was 61.9012 s; the historical artifact did not record end-to-end wall time.

No benchmark answer, validator, or research artifact was copied into the C0
production package.
