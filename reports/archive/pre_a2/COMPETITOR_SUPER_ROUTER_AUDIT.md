# Competitor Super Router Audit

Date: 2026-07-12

## Method and evidence boundary

This audit separates public claims from inspectable implementation. Repositories were
inspected at the snapshots recorded in
`research/data/competitor_architectures.csv`; README text alone is never treated as
implementation proof. No competitor code or data is copied into TokenTriage.

The public competition page is mutable and is therefore only a dated observation. It
showed qualifying entries around 84.2% to 89.5% and separate failed-gate entries. Those
rows do not reveal task-level outputs, prompts, provider usage, or reproducible candidate
manifests, so they cannot serve as a development oracle.

## LusterSourav/AMDhacks

Repository: `https://github.com/LusterSourav/AMDhacks`

Audited commit: `d5a9c73b11854bc35057019843b21fcc6151455f`

License: none detected in repository or GitHub metadata

The README claims an 8-worker deterministic-first router, a 659-entry knowledge base,
SymPy math, 235-plus NER patterns, 50 code templates, and three-attempt category-specific
cloud fallback. Direct AST inspection confirms exactly 659 literal `FACTS` entries and
42 code-template dictionary entries in the audited commit. The implementation also
contains word-list sentiment, regex NER, literal factual lookup, small logic rules,
summary extraction, and AST-based debug patterns.

The local acceptance policy is simply a nonempty solver result. There is no unified
candidate proof object, calibration record, full-input-consumption requirement, or
independent domain verifier. Code-template selection accepts substring/all-keyword
matches. Math uses Python `eval` after character stripping and passes extracted strings
to unrestricted `sympy.sympify`; these are patterns TokenTriage must not reproduce.

The cloud path iterates the runtime allowlist but then attempts a hard-coded Claude model
outside that list. With an empty allowlist another helper returns a hard-coded model.
Eight tasks run concurrently, each provider helper can retry three times, and the model
chain can multiply calls. The runtime writes output only once, exposes exception text as
answers, and lacks atomic checkpoints. These are material authorization, rate-limit,
output-safety, and information-disclosure risks.

Because no license is present, none of its source code, fact strings, regexes, or
templates may be reused. General ideas that remain safe to independently reimplement
are broad abstaining deterministic coverage, a compact indexed factual tier, and
category-specific model preferences constrained by the true runtime allowlist.

The mandatory TokenTriage knowledge deliverable materially exceeds this architecture:
the release gate is at least 25,000 provenance-complete canonical facts. Aliases,
indexes, paraphrases, duplicates, and fixtures are reported separately and cannot be
used to inflate that count.

## Metis

Public page: `https://lablab.ai/submissions/bgjkym8kcxyqfxcx498eu9jz`

The dated public description claims a bundled Qwen2.5-3B, parallel local samples,
agreement/token-confidence features, an isotonic confidence gate, hard-category
force-escalation, program-aided math verification, and a runtime governor. It also
claims a 48-task rehearsal at 95.8% judged accuracy, 29% escalation, and approximately
1,400 paid tokens. The public live page separately showed a 63.2% accuracy-gate failure
snapshot during this audit.

The page's GitHub link resolved to the unrelated `earendil-works/pi` repository. No
Metis source, model manifest, calibration data, task outputs, licensing record, or
reproducible evaluation harness was available through that link. Therefore every Metis
architecture/result statement remains a public claim, not code evidence.

Useful hypotheses to test independently are role-specific local-model use, empirical
isotonic calibration, hard-category overrides learned on family-disjoint data, and
degrading optional sampling as deadlines approach. Token-level or self-reported model
confidence must never be treated as proof, and no rehearsal number should influence a
promotion decision without immutable tasks, validators, outputs, and manifests.

## Established open routing projects

### Aurelio Labs Semantic Router — MIT

The project implements embedding similarity and hybrid dense/sparse routing in
`semantic_router/routers/{base,semantic,hybrid}.py`, with per-route thresholds and an
explicit no-route outcome. Its reusable lesson is calibration plus abstention: a route
score should decide which subsystem is eligible, not certify the subsystem's answer.
Embedding proximity is not semantic correctness proof, and the dependency footprint
must be justified under TokenTriage's container limits.

### RouteLLM — Apache-2.0

At commit `0b64fdafe049e596a3f5657c219329f24af24198`, RouteLLM implements a common
conditional strong-model win-rate interface, validates per-request thresholds, fits
thresholds from empirical quantiles, and evaluates full cost/quality curves. The
project's claimed cost reductions are tied to its documented model pairs and benchmarks.
The transferable method is empirical threshold calibration on representative,
family-disjoint data. Its pretrained weights, fixed thresholds, preference labels, and
cached benchmark judgments are not evidence for TokenTriage answer correctness.

### vLLM Semantic Router — Apache-2.0

The current repository contains concrete packages for classification, decision DSLs,
embeddings/HNSW, model inventory and selection, prompt compression, rate limiting,
policy replay, and runtime services. Typed policy composition, exact model-inventory
intersection, and replayable route decisions are useful design ideas. The complete
platform is far too broad for a 4 GB/2 CPU single-purpose agent, and semantic caching or
prompt compression must not be enabled without answer-preservation evidence.

### TwinRouterBench — Apache-2.0

At commit `430acecac71141de77afd8e5e13690d236d58e93`, the repository implements a
fail-fast router protocol, a locked model pool, normalized usage/cost traces, dynamic
end-to-end execution, and official task-resolution grading. The reusable evaluation
ideas are frozen pools, execution-verified outcomes, append-only traces, and a clear
separation between actual spend and estimates/penalties. SWE-bench trajectories and
its scoring formula are not TokenTriage promotion evidence.

## Evidence-quality conclusions

No audited public project supplies a directly reusable, independently proven
TokenTriage candidate. The strongest reusable ideas are methodological:

1. make abstention a first-class route outcome;
2. fit thresholds from observed correctness rather than intuition;
3. freeze candidate and model manifests before sealed evaluation;
4. intersect desired roles with the exact runtime model allowlist;
5. keep per-task traces and cost accounting outside public output;
6. verify executable/structured answers objectively;
7. evaluate cost and accuracy together on family-disjoint and end-to-end suites.

The study will independently author all implementation. External data or algorithms
will be admitted only after source, version, license, transformation, and redistribution
status are recorded. Missing licenses fail closed.

## Public sources

- `https://github.com/LusterSourav/AMDhacks`
- `https://lablab.ai/submissions/bgjkym8kcxyqfxcx498eu9jz`
- `https://lablab.ai/ai-hackathons/amd-developer-hackathon-act-ii/live`
- `https://github.com/aurelio-labs/semantic-router`
- `https://github.com/lm-sys/RouteLLM`
- `https://github.com/vllm-project/semantic-router`
- `https://github.com/CommonstackAI/TwinRouterBench`
