# Ultimate Public Control Results

The unchanged `CONTROL_MM_KIMI_V1` passed 5/10
(50.00%) using 2514 provider
tokens. It was measured before prompt changes.

| Task | Category | Rubric | Prompt tokens | Completion tokens | Failure |
|---|---|---|---:|---:|---|
| T01 | factual | pass | 160 | 92 | none |
| T01b | factual | pass | 155 | 165 | none |
| T01c | factual | fail | 156 | 180 | missing_subpart:firmware |
| T02 | math | fail | 189 | 4 | missing_numeric_output:1672; explanation_omitted |
| T02b | math | pass | 185 | 19 | none |
| T03 | sentiment | fail | 188 | 15 | missing_subpart:damaged |
| T03b | sentiment | fail | 192 | 22 | missing_subpart:missing |
| T04 | summarization | pass | 242 | 49 | none |
| T04b | summarization | pass | 229 | 43 | none |
| T05 | ner | fail | 199 | 30 | entity_order:Sundar Pichai; entity_order:Google; entity_order:Zurich; entity_order:ETH Zurich |

The control omitted or truncated required explanation content on RAM/ROM,
miscalculated the warehouse task, under-described mixed evidence, and grouped
NER entities outside requested source order. It did satisfy the exact summary
constraints and most factual subparts.
