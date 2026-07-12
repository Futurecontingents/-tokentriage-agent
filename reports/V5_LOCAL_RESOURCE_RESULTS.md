# V5 local resource results

All direct runs used `linux/amd64`, `--memory=4g`, `--cpus=2`, and
`--network=none`. RSS is the harness's post-load measurement, not a guaranteed
process-lifetime peak; models close to the cap are rejected.

| Model / image | Hard-16 strict | RSS after load | Load | Image size | Decision |
|---|---:|---:|---:|---:|---|
| Qwen2.5 1.5B Q4 / `v5-local-15b` | 5/16 | 1,755,066,368 B (1.76 GB) | 0.6364 s | 1,084,918,080 B | Fits with material headroom; only feasible local candidate |
| Qwen2.5 3B Q4 / `v5-local-3b-constrained` (`n_ctx=512`) | 9/16 | 3,387,924,480 B (3.39 GB) | 1.1366 s | 2,008,626,712 B | Reject: only about 0.61 GB remains under a 4 GB cap |
| Phi-3.5 Mini Q4 | 7/16 prior direct result | about 5.64 GB | 1.04 s | not rebuilt | Reject: exceeds cap |
| Qwen2.5 Coder 7B Q4 | 8/16 prior direct result | about 7.42 GB | 4.87 s | not rebuilt | Reject: exceeds cap |
| SmolLM2 1.7B Q4 | 5/16 prior direct result | about 2.62 GB | 0.41 s | not rebuilt | Fits by prior host signal but quality is too weak |

The constrained Qwen 3B run completed without timeout or truncation, but the
headroom requirement is intentional: Docker/process overhead and a larger real
prompt could exceed the limit. The final production-style image therefore keeps
one Qwen 1.5B model only.

All requested Linux/amd64 image tags were built without a push:
`v5-local-15b` (1,084,918,080 B), `v5-local-3b-constrained`
(2,008,626,712 B), `v5-hybrid-verifier` (1,084,923,766 B),
`v5-max-accuracy` (1,084,924,158 B), and `v5-token-efficient`
(1,084,924,740 B). The three 1.5B tags passed constrained no-network public
schema smoke; only `v5-hybrid-verifier` is proposed as a runtime candidate.
