# Local Role Benchmarks

Development and validation prompts are family-disjoint. Labels are benchmark
only; the model sees a schema and prompt, never the expected role output.

## Structured roles

| Model / decoding | Split | Exact | JSON objects | Tool calls | Math form | NER form | Summary plan | Peak RSS |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Granite 4.0 1B / prompt | development | 4/16 | 16/16 | 2/8 | 0/3 | 2/2 | 0/3 | 2.29 GB |
| Granite 4.0 1B / prompt | validation | 7/16 | 16/16 | 5/8 | 0/3 | 2/2 | 0/3 | 2.29 GB |
| Granite 4.0 1B / JSON constrained | development | 4/16 | 16/16 | 2/8 | 0/3 | 2/2 | 0/3 | 2.37 GB |
| Qwen3 0.6B / JSON constrained | development | 1/16 | 15/16 | 1/8 | 0/3 | 0/2 | 0/3 | 1.67 GB |
| Qwen2.5 1.5B / JSON constrained | development | 0/16 | 14/16 | 0/8 | 0/3 | 0/2 | 0/3 | 2.29 GB |

JSON constraint raised Granite memory/runtime and did not improve semantic
accuracy; valid JSON alone is not a promotion signal.

## Classification roles — Granite 4.0 1B

| Role | Development | Validation | Decision |
|---|---:|---:|---|
| category classifier | 5/9 | 5/9 | reject |
| answer-contract classifier | 3/5 | 3/5 | reject |
| tool selector | 3/8 | 3/8 | reject |
| sentiment classifier | 7/8 | 6/8 | reject unsafe errors |

The classification run used 30 tasks per split, 10.1/13.1 seconds, and about
2.30 GB peak RSS. Granite is the best measured local model for routing,
contract inference, tool selection, NER extraction, and sentiment, but none of
those roles meets a production acceptance gate. Math/logic formalization,
summary planning, code planning, and retrieval have no promoted local model.

## Architectural interpretation

Tool selection cannot save calls by itself: deterministic tools are cheap and
already attempted directly. NER formalization is exact on four small positives,
but source grounding cannot prove correct type or completeness without an
independent semantic oracle. It therefore remains diagnostic and may not bypass
Kimi.
