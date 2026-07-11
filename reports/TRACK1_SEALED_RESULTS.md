# Fresh sealed results

| Finalist | Correct | Accuracy | Wrong→correct | Correct→wrong |
|---|---:|---:|---:|---:|
| A Kimi direct | 113/136 | 83.09% | 0 | 0 |
| B MiniMax general + Kimi code | 119/136 | 87.50% | 8 | 2 |
| D objective two-model | 113/136 | 83.09% | 0 | 0 |
| E deterministic + Kimi | 113/136 | 83.09% | 0 | 0 |
| F maximum objective | 113/136 | 83.09% | 0 | 0 |

Winner B per category: code debug 16/16, code generation 2/16, factual 16/16,
logic 16/16, math 14/16, mixed 8/8, NER 16/16, sentiment 16/16, and
summarization 15/16. The result clears the predeclared gate because it exceeds
the best single model and has more paired gains than regressions.

The 2/16 code-generation score is a material remaining risk. The frozen
prompt-only classifier labeled those prompts uncertain and routed them to
MiniMax; this behavior is retained rather than tuned after the seal.
