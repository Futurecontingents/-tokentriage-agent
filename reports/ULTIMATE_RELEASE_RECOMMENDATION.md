# Ultimate Release Recommendation

Recommendation: `PREPARE_GATE_OPTIMIZED_RELEASE`.

Use `HYBRID_P0_GATE_V1`: existing proof-backed deterministic whitelist, no
generative local model, MiniMax M3 for general/uncertain work, Kimi K2P7 Code
for code, minimal P0 instruction, reasoning disabled, one 220-token primary
call, and objective retry only on existing runtime failure conditions. The
winner is locally sealed at 89.58% and ~3,804 tokens/19 aggregate, but some
mixtures exceed 4,000. Keep the currently published b43833c image immutable.
