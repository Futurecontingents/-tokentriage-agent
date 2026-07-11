# Local Architecture Comparison

`tested` means a runnable integrated or component pipeline produced measured
outputs. `screened` means the required local role was measured and failed before
an integrated run; it is not presented as an implemented architecture.

| ID | Architecture | Evidence | Accuracy / usage | Decision |
|---|---|---|---|---|
| H0 | C0 all-remote | frozen production run | 68/77; 77 calls; 8,245 tokens; 82.99s | control |
| H1 | exact local bypass → C0 | fresh integrated corrected-77 | 69/77; 73 calls; 7,859 tokens; 61.13s | promote |
| H2 | Granite tool router → exact tools → C0 | screened on disjoint roles | tool selector 3/8 validation; redundant with direct tool attempts | reject |
| H3 | Granite math/logic/NER formalizer → verifier → C0 | screened | math 0/6; NER 4/4 small positives but unverifiable completeness | reject |
| H4 | specialist portfolio → C0 | prior failure-family and fresh roles | specialist Kimi 60/64, 6,425 tokens; local sentiment 6/8 | reject |
| H5 | one persistent Granite agent for roles → C0 | fresh persistent-load role runs | structured exact 11/32 combined; classifiers 35/60 | reject |
| H6 | heavy local-first | fresh direct corrected-16 | Granite 6/16; Qwen 0.6B 2/16 | reject |
| H7 | accuracy-first local/remote | same measured route as H1 | 69/77, zero local false accepts | promote as H1 |
| H8 | maximum safe token reduction | same measured route as H1 | four calls and 386 tokens saved vs fresh C0 | best safe token route |
| H9 | emergency zero-Fireworks | fresh corrected-77 local-only | 4/77 with quantity proof; all other tasks abstain | diagnostic only |
| H10 | best submission candidate | H1 plus constrained image | 69/77, 7,846 Docker tokens | passes local release gates |

No oracle committee or unimplemented design is counted as tested. Fine-tuning
was not started: a classifier fine-tune cannot improve on directly trying cheap
exact tools, and NER/direct-answer fine-tuning would still lack an independent
semantic acceptance proof.
