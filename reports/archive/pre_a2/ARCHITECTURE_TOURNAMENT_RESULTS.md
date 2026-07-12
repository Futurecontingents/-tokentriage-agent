# Architecture tournament results

## Result

No architecture beat the stable control with credible end-to-end evidence. A6/A8 local
mechanics solved the frozen whole-request example and produced an exceptionally selective
safe arithmetic tier, but they accepted zero tasks on the 3,500-task source-native
external suite. A1-A5 and remote A8 experiments were unavailable under the empty runtime
allowlist. There is no winning candidate.

| ID | Configuration | Status | Result |
|---|---|---|---|
| A0 | exact stable production control | retained control | historical ~17/19, 6,033 tokens; current remote repetition unavailable |
| A1 | direct strong remote | unavailable | no authorized model |
| A2 | remote parser + local executor | unavailable | no authorized structured parser |
| A3 | parser + independent critic + local executor | unavailable | no independent authorized critic |
| A4 | decomposition + remote final | unavailable | no authorized calls |
| A5 | hybrid | incomplete | local gate measured; remote end-to-end fallback unavailable |
| A6 | lightweight semantic components | reject promotion | 100 safe arithmetic accepts, 0 unsafe accepts, but 0/3,500 source-native coverage |
| A7 | compact local parser | reject | prior quality/resource evidence supplies no viable candidate |
| A8 | obligation-led goal selection + verified repair | mechanics only | example solved with graph; remote selector/repair unavailable |

## A6/A8 mechanics

The implementation at `bb3a620f19412a8391e57de1dca987a119cda463` represents clauses,
evidence spans, entities, coreference, numbers, units, operations, constraints, goals,
dependencies, outputs, ambiguities, and residual meaning. Acceptance requires all 12
frozen checks at score 1.0. The bounded executor supports only exact arithmetic after the
complete graph passes. It does not call Fireworks and is not enabled in production.

The user-supplied distractor/prohibition/state-change example produced `8`, with the
capital question represented as a forbidden distractor and all four ordinal/cardinal
mentions conserved. Focused tests include evidence tampering, unexplained numbers,
multiple requests, entity switching, numeric passage traps, and output-type violations.

## Stop decision

A6/A8 reached 0 accepted coverage on the independent source-native external suite.
Increasing patterns after seeing that result would repeat the V2 research failure. This
line is stopped. No new sealed run is justified.
