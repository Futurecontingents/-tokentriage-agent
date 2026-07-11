# Local Model Discovery

Date: 2026-07-11

## Search decision

Official/current model cards were searched before downloading. The only new
models admitted to preflight were official publisher GGUFs with a plausible
role under the 4 GB limit:

| Publisher repository | Revision | File | License | Bytes | Rationale |
|---|---|---|---|---:|---|
| `ibm-granite/granite-4.0-1b-GGUF` | `b27c2fe3f211b7f44e80fa620177aea371099aaa` | `granite-4.0-1b-Q4_K_M.gguf` | Apache-2.0 | 1,023,645,440 | Official card explicitly covers function calling, extraction, classification, and compact deployment. |
| `Qwen/Qwen3-0.6B-GGUF` | `23749fefcc72300e3a2ad315e1317431b06b590a` | `Qwen3-0.6B-Q8_0.gguf` | Apache-2.0 | 639,446,688 | Official tiny control for routing/classification feasibility. |

Google's official Gemma 3 1B QAT Q4 GGUF was reviewed but not downloaded
because access is gated on accepting the Gemma license; no existing
authorization/token was assumed. Larger Phi/Gemma/Qwen models were rejected on
known RSS evidence or expected lack of headroom.

## Reused evidence

Seven previously downloaded models already covered Qwen2.5 1.5B/3B, Qwen3
1.7B, Granite 4.1 3B, SmolLM2 1.7B, Phi-3.5 Mini, and Qwen2.5 Coder 7B. Their
hash-verified prior direct results were reconstructed rather than downloading
duplicates. Model weights remain ignored and excluded from release contexts.

## Integrity

- Granite SHA-256: `22ec0f9cc99a90185312de3c882c84e7bd6789bdd050389844380a01a831d7f1`
- Qwen3 0.6B SHA-256: `9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031`
- New downloads: 1,663,092,128 bytes of the 30 GiB allowance.
