# M9 Release Model Availability

Live check: 2026-07-11 (refreshed during final recovery), using the configured competition endpoint and existing
credentials. Credentials, endpoint URL, and headers were not recorded.

| Model | `/models` visible | Minimal chat | Status | Latency | Usage |
|---|---:|---:|---:|---:|---:|
| `accounts/fireworks/models/kimi-k2p6` | yes | yes | 200 | 0.742 s | present |
| `accounts/fireworks/models/glm-5p1` | yes | yes | 200 | 1.637 s | present |
| `accounts/fireworks/models/deepseek-v4-pro` | yes | yes | 200 | 1.740 s | present |

The live endpoint check confirms capability only. Production permission is the
intersection of these endpoint-confirmed registry records and runtime
`ALLOWED_MODELS`.

The registry was corrected during this audit: GLM 5.2 and GPT-OSS 120B remain
endpoint-visible research models but are not production-eligible. Kimi-only,
partial, and empty intersections therefore cannot select an endpoint-only
extra model.
