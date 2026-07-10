# V3 Local Backend Reality Check

Date: 2026-07-10

The primary accuracy image sets `LOCAL_MODEL_ROLE=disabled`; local GGUF inference
is not part of V3 routing.

The prior near-zero Docker timings were not real inference: the normal image did
not include `llama-cpp-python`, so model loading failed before generation. The
new backend-only script `scripts/benchmark_local_backend.py` bypasses router,
cache, Fireworks, and fallback synthesis. It records model path/size/SHA-256,
runtime version, RSS before/after load, load/generation latency, token counts,
raw completion, finish reason, and exception class.

## Direct backend result

`scripts/benchmark_local_backend.py` was run locally against Phi with 8 generated
tokens. It loaded successfully and produced a nonempty raw completion:

- model size: 2,393,232,672 bytes;
- SHA-256: `e4165e3a71af97f1b4820da61079826d8752a2088e313af0c7d346796c38eff5`;
- `llama-cpp-python`: `0.3.33`;
- load latency: 1.2042s; generation latency: 0.7136s;
- RSS before/after load: 30,818,304 / 5,031,378,944 bytes;
- raw completion: `### Answer:`; finish reason: `length`; exception: none.

This proves the local backend can genuinely load and generate on this host. It
does not establish useful answer quality, and it does not change the V3 primary
policy: local inference remains disabled.
