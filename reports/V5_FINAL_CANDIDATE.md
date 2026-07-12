# V5 final candidate decision

## Proposed runtime, not a submission recommendation

`futurecontingents/tokentriage-agent:v5-hybrid-verifier` contains one Qwen2.5
1.5B GGUF and defaults to `HYBRID_MODE=verifier_gate`, one local sample, no
local repair, and `HYBRID_ACCEPT_CHECKED_LOCAL=false`. It is the only local
runtime configuration with meaningful measured RAM headroom. Local candidates
are diagnostic proposals; a non-proven answer falls back to the existing
allowlisted Kimi provider when remote access is enabled.

Other local tags are evidence artifacts: `v5-local-15b` is the direct 1.5B
baseline and `v5-local-3b-constrained` is rejected for headroom. The requested
`v5-max-accuracy` (adaptive, N=3, repair on) and `v5-token-efficient`
(local-first) tags were also built and smoke-tested, but neither is promoted:
there is no accuracy-preserving improvement over the verifier-gated fallback.
All five requested tags are local-only and unpushed.

## Constrained smoke criteria

The candidate must be run with `--platform linux/amd64 --memory=4g --cpus=2
--network=none`, a local input mount, and a writable output mount. It must emit
only public `task_id`/`answer` rows and keep diagnostics separate. The
`v5-hybrid-verifier` smoke completed: Linux/amd64 image size 1,084,923,766
bytes, no network, 4 GB / 2 vCPU cap, six public rows with exactly `task_id`
and `answer`, and a separate diagnostics JSONL. Unresolved no-remote tasks
returned controlled empty values instead of local guesses.
`v5-max-accuracy` and `v5-token-efficient` also completed the same constrained,
network-disabled six-row public-schema smoke; that verifies packaging only, not
their quality.

## Gate assessment and failure pool

The strongest fresh control is 9/16 strict hard-16; the best local-only branch
is 2/16 under an unsafe experimental acceptance rule. There is no sealed final
holdout and no leaderboard submission. The accuracy gate is **not likely to be
passed reliably** from current evidence.

Remaining failures: semantic NER coverage, constrained summaries, multi-step
math translation, logic, local code/format contract inference, Kimi truncation,
and lack of an independent selector. The next justified experiment is a
manually reviewed, template-disjoint validation plus sealed final holdout before
any new remote multi-call policy.

Decision: `BLOCKED_BY_4GB_OR_MODEL_QUALITY`
