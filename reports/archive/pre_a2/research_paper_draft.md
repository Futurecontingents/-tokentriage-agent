# TokenTriage Agent Research Draft

## 1. Abstract

TokenTriage Agent is a Track 1 routing system that combines deterministic local
solvers, optional local GGUF inference, optional Gemma judge/repair, and
Fireworks fallback. The goal is to cross the accuracy gate first, then minimize
remote tokens.

## 2. Problem

Remote inference is accurate but token-costly. Deterministic local solvers are
cheap but brittle on hidden tasks. The system needs a cascade that preserves
accuracy while avoiding remote calls on safely verifiable tasks.

## 3. Official Scoring Objective

Track 1 ranks token efficiency only after the submission passes the accuracy
gate. Therefore v2 prioritizes accuracy over zero-token behavior.

## 4. Old Failure Analysis: 21.1%

The previous TokenTriage submission failed the official gate with 21.1% accuracy.
Visible leaderboard scores suggest that passing entries are around 84.2% or
89.5%, so v2 must spend Fireworks tokens where local confidence is weak.

## 5. Deterministic Baseline Limitation

Deterministic solvers work well on structured local fixtures but cannot cover
general hidden tasks. They remain valuable for safe arithmetic, formatting,
sentiment, simple NER, simple code output, and small known patterns.

## 6. Hard Benchmark Calibration

The hard benchmark is intentionally stricter than the old-agent proxy. The
deterministic-only proxy scored 0/80 on the hard suite, so the suite is best used
as stress testing rather than hidden-score prediction.

## 7. Local Model Comparison

The current hard-16 quick suite selected Phi-3.5 Mini one-shot as the best
latency/accuracy tradeoff among local GGUF candidates. It reached 10/16 on
hard-16, matching Phi self-consistency while staying faster.

## 8. Docker Stress Results

The normal no-model Docker image failed local GGUF stress before inference
because it does not include `llama-cpp-python`. This is expected. A dedicated
`Dockerfile.localmodel` and build script now prepare a one-model image for a
future stress run.

## 9. Fireworks Tiny Benchmark Plan/Results

No real Fireworks calls were made in this pass. `scripts/benchmark_fireworks_models.py`
supports dry-run, category filtering, limits, max remote calls, max tokens, cost
guarding, confirmation, and budget-stop behavior. The tiny benchmark should be
run only with `RUN_REAL_FIREWORKS_BENCH=1`.

## 10. Gemma Judge Architecture

Gemma can verify local answers, repair format, arbitrate candidates, or answer
directly when an allowed Gemma model exists. It is a token-spending quality
control layer and must be benchmarked before enabling broadly.

## 11. Hybrid Policy Candidate V2

V2 should keep safe deterministic wins, use guarded Phi one-shot only on
medium-risk categories with strict verification, and prefer Fireworks for high
risk, unknown, multi-step math, hard logic, structured NER, and unsupported code
generation.

## 12. Threats To Validity

Local fixtures are synthetic. Local macOS GGUF timings may differ from linux/amd64
Docker timings. Visible leaderboard percentages suggest but do not prove hidden
batch size. Fireworks exact-match quality depends on output formatting.

## 13. Next Submission Plan

1. Run the tiny Fireworks benchmark under the $10 budget guard.
2. Build and stress `futurecontingents/tokentriage-agent:v2-localmodel`.
3. Submit the safer v2 image that corresponds to public source.
4. Record leaderboard accuracy and tokens before further token optimization.
