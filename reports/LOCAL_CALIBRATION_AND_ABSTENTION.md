# Local Calibration and Abstention

Granite emitted numeric confidence on only 14/30 development and 17/30
validation classification records, so missing confidence is an abstention.

| Threshold | Dev accepted / correct | Validation accepted / correct | Validation coverage | False accepts |
|---|---:|---:|---:|---:|
| `>= 0.9` | 2/2 | 3/3 | 10.0% | 0 |
| `>= 0.8` | 5/5 | 4/5 | 16.7% | 1 |

The zero-false-accept point has only three validation examples and performs
classification, not final answering. It saves zero Fireworks calls because the
selected exact tools can already inspect the original prompt directly. At the
next threshold, a high-confidence semantic error appears. Model-reported
confidence is therefore not calibrated enough for local acceptance.

For direct corrected-16 answers, Granite scored 6/16 and no independently
validated confidence selector exists. Direct local acceptance coverage is 0%.

The promoted quantity route is deterministic rather than model-calibrated:
4/77 corrected-control coverage, 4/4 strict correctness, zero false accepts,
and four Fireworks calls saved.
