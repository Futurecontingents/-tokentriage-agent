# Ablation results

## Decision

No architecture became a leading promotion candidate, so a performance-driven component
retention ablation was not opened on external or final-adversarial answers. A6 had zero
source-native external coverage and was stopped. Running post-hoc component variants on
that external evidence would invite exactly the tuning leakage this program forbids.

| Component | Frozen mechanical evidence | Promotion disposition |
|---|---|---|
| semantic parser | required to construct any graph | research only |
| remote critic | unavailable | excluded |
| span accounting | tampered/unmapped evidence fails regression test | retained in research verifier |
| number conservation | unexplained-number regression fails closed | retained in research verifier |
| negation conservation | user example prohibition is required | retained in research verifier |
| coreference check | `that` resolves to forbidden distractor | retained in research verifier |
| output-contract verifier | non-integer output regression fails | retained in research verifier |
| KB | not used | excluded |
| local executor | needed only for exact accepted arithmetic | research only |
| local NLP helper | standard-library matcher only | no heavy dependency added |
| embeddings | not used | excluded |

The negative external result means none of this complexity is promoted into production.
The strongest causal ablation evidence remains V2 itself: removing whole-request semantic
closure while retaining fragment consumption produced 1,050/1,500 unsafe accepts.
