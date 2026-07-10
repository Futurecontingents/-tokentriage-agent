# Post-N0 Semantic Component Selection

`SELECTED_COMPONENT=semantic_ner_source_spans`
`SELECTION_CONFIDENCE=high`
`WHY_THIS_COMPONENT=NER is the largest measured and objectively verifiable
failure area; source spans, offsets, source order, and explicit entity families
can be checked locally without accepting an answer only because it has valid
JSON.`

## Evidence audit

N0 remains disabled after its frozen 44-task Kimi A/B produced 36/44 strict
correct in both arms (net zero). Its only changed answers were generic-fallback
summary tasks, so N0 is neither selected nor tuned here.

The V3 A3 hard-12 experiment left structured NER at 0/1 strict and constrained
summary at 0/1. The later credentialed hard-16 control was 0/2 for NER and 0/2
for constrained summaries. On hard-80, structured NER was 0/10; constrained
summarization was 4/10; multi-step word problems 6/10; logic 8/10; code
debugging 8/10; and code generation 9/10. These are stress measurements, not
hidden-score estimates.

The V5 evidence is read-only from the original dirty worktree because its
reports are not present in this isolated checkout. It confirms that weak local
committees are not a safe path under the 4 GB cap and that no existing sealed,
manually reviewed holdout exists.

## Candidate decision matrix

| Rank | Component | Measured failures addressable | Independently verifiable? | False-accept risk | Cost / dependencies | Evaluation quality | Decision |
|---:|---|---|---|---|---|---|---|
| 1 | NER source spans and completeness | 10/10 hard-80; 2/2 hard-16 | Yes for explicit source spans/types | Low when restricted to exact families | Low / stdlib | Direct failure evidence; new manual fixtures needed | Select |
| 2 | Exact arithmetic and quantity solver | 4/10 hard-80; no hard-16 miss | Yes for a narrow parse | Medium: word-problem translation | Medium / stdlib | Existing math stress evidence, but Kimi passed hard-16 math | Do not select first |
| 3 | Constrained-summary verifier | 6/10 hard-80; 2/2 hard-16 | Partly; constraints yes, factual preservation incomplete | Medium-high | Medium / stdlib | Strong failure signal, weak reference-independent semantic grade | Defer |
| 4 | Bounded logic CSP | 2/10 hard-80; 1/2 hard-16 | Yes after faithful parsing | Medium-high parsing risk | Medium / stdlib | Small, template-heavy evidence | Defer |
| 5 | Code execution / counterexamples | 2/10 hard-80 debugging; 0/2 hard-16 code miss | Only with an executable contract | Low where tests exist | Higher sandbox cost | Production prompts often lack supplied tests | Defer |

NER is useful with `ENABLE_CATEGORY_PROMPTS=false`, works with no hosted API,
has a high-precision recognition gate, and can provide concrete failure reasons
to a future router-owned repair. Its first version will accept only explicit,
complete source-extraction requests; all other NER remains a safe remote
fallback rather than a guessed local result.

## Integrity decision

The repository lacks a sealed final set the coding agent can honestly evaluate.
This task will create manual development and validation fixtures only, with
template-family and source/entity disjointness. It will document an owner-run
sealed procedure and will not claim sealed or new paired Fireworks performance.
