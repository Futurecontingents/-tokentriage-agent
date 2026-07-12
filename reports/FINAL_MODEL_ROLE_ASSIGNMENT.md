# Final Model Role Assignment

## Selected measured runtime

| Role | Assignment | Evidence |
|---|---|---|
| semantic parser | runtime Kimi K2P7 Code | 50/64 development; 50/64 raw and 56/64 audited Set C |
| deterministic executor | local JSON graph renderer | zero provider tokens |
| direct answer | unused | direct Kimi 8/16; direct MiniMax 7/16 |
| critic | unused | Kimi-parser/MiniMax-critic A3 was 8/16 and 9,001 tokens |
| verifier | deterministic external contract/domain validation only | no remote verifier call in winner |
| repair | unused | additional remote layers were not justified after A3 regression |
| fallback | next parser-capable runtime model after retryable failure only | reliability recovery; never a static ID |

The exact model label above describes the observed runtime experiment. Production must
select the empirically winning parser through the frozen runtime registry and must not
encode that ID as an authorization constant.

Normal tasks use the primary parser once. If that provider call fails with a retryable
error, the second and final A2 attempt excludes the failed exact ID and selects the next
parser-capable ID from runtime `ALLOWED_MODELS`. With only one allowed model, it retries
that same model. This is failure recovery, not the rejected A4 direct/hybrid route.

## Rejected model roles

- MiniMax direct: 7/16, rejected.
- MiniMax parser: 38/64 development versus Kimi parser 50/64; rejected.
- MiniMax critic: A3 fell to 8/16 while more than quadrupling A2-Kimi pilot tokens.
- MiniMax fallback: A4 was 7/16; rejected.
- Kimi direct/fallback: 8/16; rejected in favor of structured parsing.
- Gemma E4B, 31B IT, and 26B A4B IT: real preflight produced no usable response and
  zero usage; operationally unavailable without deployment. No deployment was made.

Remote verifier and repair permutations were not run after A3 and A4 became dominated.
This follows the staged stop rule, but it means no evidence supports adding those roles.

## Runtime behavior

If the evaluator injects different exact models, the registry remains authoritative.
The selected policy is “best measured semantic parser from the injected models,” not a
fixed model name. Unknown future models remain eligible for the same pilot procedure.
