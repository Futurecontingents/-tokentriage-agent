# V5 local-agent ablations

These are label-free-router, local-only hard-16 experiments. `checked` local
acceptance was enabled only to measure the upside; it is disabled in the
production configuration because JSON shape is not semantic proof.

| Family | Local calls | Strict | Locally returned | p95 latency | Outcome |
|---|---:|---:|---:|---:|---|
| H1 local-first, N=1 | bounded one-shot | 1/16 | 1 | 10.70 s | One correct JSON task; not enough evidence to accept structurally |
| H2 solver → critic → conditional reviser | bounded | 1/16 | 1 | 23.40 s | No realized improvement; critic/revision added latency |
| H3 self-consistency, N=3 | at most 3 per eligible task | 2/16 | 2 | 17.45 s | Best local-only result; two formatting tasks agree and are correct |
| H3 self-consistency, N=5 | at most 5 per eligible task | 1/16 | 1 | 26.30 s | Regressed; stopping rule reached |

Candidate diversity was small and selection did not miss a known-correct local
candidate in these runs: N=3's two accepted formatting candidates were correct;
the remaining generated candidates were wrong or structurally insufficient.
H2's critic can request only `REVISE: <concrete defect>` and revision is retained
only if its proof/validation rank rises, preventing a free-form critic from
overwriting a better answer.

## H5 symbolic/proof gate

The V5 production gate uses the existing safe deterministic subset: complete
pure arithmetic, literal case transform, supplied JSON, one grounded regex
match, and a pure print expression. Those paths carry `safe_proof` and complete
input-consumption metadata. Hard-16 contains no applicable proven task, so H5
had zero local bypasses; broad word-problem, semantic NER, summary, logic, and
code claims remain remote-bound. This is intentional rather than a false
symbolic-verifier accuracy claim.

## H4/H6/H8 scope decision

H4 heterogeneous local committees were rejected before expansion: the only
stronger local model lacks 4 GB headroom and the other feasible compact models
are weaker. H6 reduces to H1 with a single feasible local model. H8 was not
selected because its extra roles cannot create an independent semantic proof and
H2/H3 did not establish an accuracy-preserving improvement.
