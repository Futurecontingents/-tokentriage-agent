# Super Router Calibration Report

`configs/super_router/acceptance.json` was fitted from family-disjoint development and
validation observations, not from model self-confidence. Development accepted 11,199 of
11,416 tasks at 100% precision; validation accepted 3,654 of 3,792 at 100% precision.
Both splits had zero false accepts.

The production research policy requires candidate confidence 1.0, verifier score 1.0,
full input consumption, and proof level `EXACT`, `CHECKED`, or `STRUCTURAL`. All current
promoted generated-suite routes are `EXACT`. Heuristic and model-only candidates cannot
return directly.

At threshold 1.0, validation precision at accepted coverage is 100% at 96.36% coverage,
with zero false accepts per 1,000. Calibration is not claimed to transfer beyond the
generated families.
