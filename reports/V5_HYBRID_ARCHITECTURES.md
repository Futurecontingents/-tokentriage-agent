# V5 hybrid architecture comparison

| Architecture | Evidence | Realized strict accuracy | Fireworks calls / tokens | Selection result |
|---|---|---:|---:|---|
| H0 Kimi control | Real hard-16 | 9/16 | 16 / 7,599 | Best measured accuracy, still weak |
| H1 local-first | Local-only hard-16, checked experiment | 1/16 | 0 / 0 | Saves a call only by accepting non-proof JSON |
| H2 multi-role local | Local-only hard-16, checked experiment | 1/16 | 0 / 0 | No improvement; higher latency |
| H3 N=3 local consistency | Local-only hard-16, checked experiment | 2/16 | 0 / 0 | Best local-only, but structural selection only |
| H3 N=5 | Local-only hard-16, checked experiment | 1/16 | 0 / 0 | Stopped: worse accuracy and latency |
| H5 proof/symbolic gate | Hard-16 | 0 proven bypasses | 0 / 0 | Correctly conservative |
| H6 local committee gate | Design reduction | Same feasible candidate as H1 | n/a | No separate committee fits safely |
| H7 Kimi + local review | Non-mutating implementation | No replacement measured | n/a | No independent proof for repair |
| H8 adaptive | Not selected | n/a | n/a | Earlier branches supplied no measured basis |

The oracle-versus-selection gap is not solved by a larger local committee under
the resource cap. The Qwen 3B/Coder/Phi oracle evidence is not deployable: the
stronger models exceed or approach 4 GB, and prior legitimate selectors only
reached 9–10/16. The production router consequently keeps selection proof-first
and falls through to the centralized Fireworks provider.
