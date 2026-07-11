# M9 Zero-Score Root Cause

Classification: `ALLOWLIST_PARSE_FAILURE` and consequential
`EMPTY_MODEL_INTERSECTION`.

The exact submitted commit `43443be489b7894668e6166dba3c163ba16d588f` parsed
`ALLOWED_MODELS` only with `raw.split(",")` in `tokentriage/config.py:62`.
Consequently, a whitespace-separated value produced one combined string, and a
JSON array produced quoted/bracketed fragments. Neither equals a registry ID;
`production_intersection` returned `()`, then
`FireworksProvider._ensure_base_configured` refused every provider call.

Reproduction used the exact historical function with
`accounts/fireworks/models/kimi-k2p6 accounts/fireworks/models/glm-5p1` and a
JSON array of the same values. Both produced no canonical production ID. The
synthetic zero-score harness proves that an unchanged typed fallback file is a
valid public schema with 0/4 strict matches. The external evaluator does not
return its injected environment, so its precise representation is not observed;
this is a directly reproduced runtime defect consistent with the global 0.0%
symptom, not a claim about hidden prompts or model quality.

The repair replaces the comma-only parser with exact scalar/list normalization,
then applies the unchanged registry intersection. Regression coverage includes
all requested representations and a mocked Kimi canary proving the request,
response, replacement, ID, and output-schema path.
