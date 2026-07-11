# Deterministic tools

The promoted addition is a full-input explicit scalar literal grammar. It
accepts direct integer, decimal, scientific-number, and boolean directives only
when the entire prompt is consumed. Every candidate carries `safe_proof` and
`entire_input_consumed` metadata and passes the normal contract verifier.

| Suite | Accepted | Correct | False accepts |
|---|---:|---:|---:|
| validation | 0 | 0 | 0 |
| OOD | 0 | 0 | 0 |
| contracts | 24 | 24 | 0 |
| long context | 0 | 0 | 0 |
| fresh sealed | 0 | 0 | 0 |

The fresh seal had no supported literal grammar; this still satisfies the zero
false-accept gate and prevents overclaiming coverage. Mixed prompts, incomplete
directives, unsupported units, and explanatory suffixes abstain.
