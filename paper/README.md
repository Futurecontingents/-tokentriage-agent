# TokenTriage scientific paper

This directory contains the independent project report “TokenTriage:
Accuracy–Token Trade-offs and Reliability in Resource-Constrained Multi-Task
LLM Inference.” It centers the stable `53c4f85` production release. A6 and
A6.1 are post-release research; A6.1 failed the competition gate and is not
production.

Build from the repository root:

```bash
python paper/scripts/validate_claims.py
python paper/scripts/build_figures.py
python paper/scripts/build_tables.py
make -C paper clean
make -C paper all
```

The ten figures and generated tables use only aggregate CSV data. The strict
registries live in both `research/data/` and `paper/data/`; claim validation
requires them to match. No sealed prompt, expected answer, credential, raw
provider response, model weight, or local absolute path is required.

Evidence labels are epistemic boundaries, not presentation categories. The
stable ~89.5% / 6,033-token row is a `HISTORICAL_COMPETITION_OBSERVATION`
because no exact leaderboard export is archived. A6.1's 119/128 result is an
`OPENED_SEAL_REGRESSION`, and its competition score is unavailable.

The generated [main.pdf](main.pdf) is a research artifact, not a peer-reviewed
or venue-published paper.
