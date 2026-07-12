# TokenTriage

An accuracy- and token-aware inference system for heterogeneous structured tasks, developed for AMD Developer Hackathon ACT II Track 1.

## Current production status

The final verified production candidate is:

```text
futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64
```

It is a single `linux/amd64` OCI image associated with commit
`53c4f850b91378719264cc04c40ee6361cf8a3ea` and registry digest
`sha256:7a90a20b319404c415fe05d7b6ebe52d4131e63cc8bb7d08dbc07ca717dfdb16`.
The recorded competition observation is approximately 17/19 (89.5%) with
6,033 provider tokens. Because the exact leaderboard export is not archived in
this repository, this is classified as `HISTORICAL_COMPETITION_OBSERVATION`,
not a fully reproduced official result.

Post-release A6 and A6.1 candidates improved local evaluations, but A6.1 did
not pass the competition evaluation gate. They are research-only and did not
supersede the stable image.

## Local super-router research branch

`codex/local-super-router` is an isolated, non-production research architecture.
It adds a prompt-only multi-label classifier, proof-carrying candidate interface,
domain verifiers, exact local engines, and a 98,309-fact provenance-tracked SQLite
knowledge database built from seven licensed sources. The database, aliases, entities,
predicates, sources, and index rows are counted separately.

On the 3,792-task family-disjoint synthetic validation split, the exact local tier
accepted 3,654 tasks (96.36% coverage) at 100% accepted precision and zero provider
tokens. This is generated-suite evidence, not competition accuracy. Remote S3-S10
tournament candidates cannot be measured without an injected credential and runtime
`ALLOWED_MODELS`; the branch must not replace the stable image unless the full sealed,
remote, Docker, licensing, and security gates pass.

The frozen one-pass local seal later reached 3,764/3,792 (99.26%) for S2 with 100%
accepted precision and zero provider tokens. A clean-archive linux/amd64 image passed
local 4 GB/2 CPU output/security certification. The final decision remains
`SUPER_ROUTER_RESEARCH_PROMISING`, not release-ready, because no same-seal stable or
authorized remote tournament was possible.

## Whole-request generalization tournament

`codex/generalization-tournament` is a second isolated research program rooted at the
frozen Super Router reference. It adds a typed evidence-linked RequestGraph, 12 mandatory
whole-request checks, an obligation-led exact arithmetic tier, external grading tooling,
and repeated Docker/reproducibility measurement. It does not change production routing.

The frozen local tier accepted 100/100 safe arithmetic controls with zero unsafe accepts
across 1,500 adversarial traps, but accepted 0/3,500 tasks on a separate source-native
external suite. Current Fireworks credentials and `ALLOWED_MODELS` were unavailable, so
remote A1-A5/A8 comparisons were not fabricated. The decision is
`TOKENTRIAGE_NOT_READY`; no image was pushed or submitted. See
`reports/FINAL_SUBMISSION_DECISION.md`.

## Stable architecture

The stable system reconstructs the image at `53c4f85`:

1. validate ordered `task_id` / `prompt` input;
2. initialize an output-safe fallback row for every task;
3. infer the task category from the prompt only;
4. accept a deterministic answer only from a proof-backed exact solver;
5. otherwise make one Fireworks call: MiniMax M3 for general, uncertain, and
   non-code work, or Kimi K2P7 Code for code debugging and generation;
6. use the minimal P0 instruction, no reasoning, plain-text response mode, and
   a universal 220-token completion cap;
7. perform no repair, resampling, adjudication, or second remote attempt;
8. normalize every public answer to a string and atomically checkpoint output.

Remote calls remain centralized in `tokentriage/providers/fireworks.py`. The
runtime uses only models authorized by the evaluator-provided allowlist.

## Reliability and contract

Input defaults to `/input/tasks.json`:

```json
[{"task_id": "example-1", "prompt": "Return only the requested answer."}]
```

Output defaults to `/output/results.json` and contains exactly:

```json
[{"task_id": "example-1", "answer": "..."}]
```

The stable release record reports 330/330 unit tests, 18/18 output-safety
profiles, and 16/16 Docker routing profiles. These are test and container-smoke
evidence, not semantic competition accuracy. Early initialization, per-task
exception isolation, atomic replacement, and a finalization reserve protect the
public file when a task fails or the evaluator terminates the process.

## Evidence overview

### Competition evidence

| Candidate | Result | Provider tokens | Evidence | Production |
|---|---:|---:|---|---|
| `gate-optimized-53c4f85` | ~17/19 (~89.5%) | 6,033 | `HISTORICAL_COMPETITION_OBSERVATION` | yes |
| A6.1 | gate failed; score unavailable | — | `UNVERIFIED_HISTORICAL_RECORD` | no |

### Local research evidence

| Candidate | Suite | Correct | Tokens | Evidence | Status |
|---|---|---:|---:|---|---|
| Gate-optimized P0 | fresh96 | 86/96 | 19,220 | `SEALED_LOCAL_EVALUATION` | promoted stable |
| A0 | post895 seal128 | 115/128 | 25,798 | `SEALED_LOCAL_EVALUATION` | research control |
| A6 | post895 seal128 | 119/128 | 23,634 | `SEALED_LOCAL_EVALUATION` | research-only |
| A6.1 | opened seal128 | 119/128 | 24,140 | `OPENED_SEAL_REGRESSION` | gate failed; not production |
| M9 | consumed corrected77 | 77/77 | 6,143 | `DIAGNOSTIC_LOCAL_EVALUATION` | rejected |

Rows from different suites are not directly comparable. Full provenance and
limitations are in [the evidence registry](research/data/evidence_registry.csv)
and [experiment registry](research/data/experiment_registry.csv).

## Scientific paper

- [Compiled paper](paper/main.pdf)
- [LaTeX source](paper/main.tex)
- [Paper build and evidence guide](paper/README.md)
- [Experiment registry](research/data/experiment_registry.csv)

The paper is an independent project report, not a peer-reviewed publication.
Its central negative result is that local benchmark improvement did not
guarantee improvement at the competition gate.

## Quick start

Create `/input/tasks.json`, an empty writable `/output` directory, and an env
file containing runtime-provided credentials and the competition allowlist.

```bash
docker pull --platform linux/amd64 \
  futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64

docker run --rm --platform linux/amd64 \
  --env-file .env \
  -v "$PWD/input:/input:ro" \
  -v "$PWD/output:/output" \
  futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64
```

Never commit `.env`. For source validation:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q -p no:cacheprovider
ruff check tokentriage tests scripts paper/scripts
python paper/scripts/validate_claims.py
make -C paper all
```

See [the runbook](docs/RUNBOOK.md), [architecture](docs/ARCHITECTURE.md),
[evaluation report](docs/EVAL_REPORT.md), and
[stable reconstruction](reports/FINAL_STABLE_RELEASE_RECONSTRUCTION.md).

For the super-router research profile:

```bash
python3 scripts/build_knowledge_base.py --download --verify
python3 scripts/generate_super_router_benchmarks.py --verify
python3 scripts/audit_benchmark_integrity.py
python3 scripts/calibrate_local_acceptance.py
python3 scripts/evaluate_super_router.py
```

## Research status and limitations

- A6 and A6.1 are post-release research candidates, not releases.
- A6.1 failed the competition gate; no unavailable score is imputed as zero.
- Hidden evaluator distribution mismatch can invalidate local improvements.
- Local sealed and opened-seal results can overfit project-generated fixtures.
- Provider behavior, tokenizers, endpoints, and evaluator allowlists can drift.
- Gemma was access-constrained under the recorded configuration, was not
  competition-evaluated, and is not part of production.
- Some historical aggregates lack immutable per-task or leaderboard archives.
- The stable image requires evaluator-authorized Fireworks access; offline
  behavior preserves the output schema but cannot reproduce remote accuracy.

## Security

The public runtime image and repository must not contain credentials, model
weights, private task answers, restricted evaluator keys, or raw authorization
headers. See [the public security audit](reports/FINAL_PUBLIC_SECURITY_AUDIT.md).

## License

MIT. See [LICENSE](LICENSE).
