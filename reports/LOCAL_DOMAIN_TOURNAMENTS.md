# Local Domain Tournaments

| Domain | Strategies considered/measured | Best local strategy | Validation result | Promotion |
|---|---|---|---|---|
| Math | C0; legacy regex; Granite formalizer; exact quantity proof; local direct | exact quantity proof then C0 | corrected 4/4 accepted; objective prior 16/16; zero false accepts | yes |
| Logic | C0; local tool selection; local direct; bounded enumeration design | C0 fallback | Granite formalization unsupported; direct local 0/2 on corrected prefix | no |
| NER | C0; exact regex spans; Granite typed spans; semantic NER; Kimi repair | exact deterministic spans only where already proven | Granite 4/4 small typed positives, but completeness/type not runtime-provable | no model promotion |
| Sentiment | lexical; Granite classifier; C0 | C0 or existing lexical only when independently verified | Granite 6/8 validation | no |
| Summary | C0; extractive planner; Granite planner; bounded prior repair | C0 plus separately proven constraint repair only | Granite planner 0/6; prior bounded repair evidence retained but not widened on corrected labels | no new component |
| Code debugging | C0; AST/static checks; local direct; sandbox design | C0 plus objective execution where tests exist | Granite corrected direct 1/2 | no model promotion |
| Code generation | C0; local direct; local planning; executable tests | C0 plus deterministic tests | Granite corrected direct 1/2 | no model promotion |
| Factual QA | C0; retrieval selector; evidence extraction | C0 | Granite tool selection unreliable; no frozen production corpus | no |

Historical validated failure-family evidence remains relevant: direct Kimi
reached 60/64 with 5,818 tokens; category-specialist Kimi also reached 60/64
but used 6,425 tokens; deterministic-only reached 10/64. Specialist prompting
is dominated.
