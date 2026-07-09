# Gemma Judge Ablation Plan

Date: 2026-07-10

Gemma-via-Fireworks is a quality-control layer, not a free local model. It should
be evaluated only when a Gemma model ID appears in `ALLOWED_MODELS`.

## Roles

| Role | Expected cost | Expected benefit | Best categories | Failure modes | Evaluation |
|---|---:|---|---|---|---|
| Gemma direct answer | Medium | Tests whether a cheaper allowed Gemma can solve tasks directly. | summarization, NER, factual QA | Same format drift as any remote model; may be weaker than strongest allowed model. | Compare exact/validator accuracy and tokens against strongest allowed model. |
| Gemma verify local answer | Low to medium | Accepts safe local answers or escalates uncertain ones. | summaries, formatting, code_debug with candidate output | False accept can hurt accuracy; false escalate spends tokens. | Measure accepted local answers, rejected wrong answers, and downstream token use. |
| Gemma repair format | Low | Fixes JSON/schema/label formatting without full strong fallback. | formatting_json, structured_ner, summaries | Can change semantics while repairing shape. | Validate repaired output against schema and exact fixtures. |
| Gemma arbitrate candidates | Medium | Chooses between deterministic, Phi, and Qwen candidates. | logic, code_debug, summarization | Candidate set may not contain the right answer. | Compare against best single local strategy and strong fallback. |
| Gemma then strong fallback | Medium to high | Uses Gemma as a cheap gate before expensive fallback. | medium-risk tasks with local candidate | Extra hop can waste tokens if Gemma often escalates. | Track tokens per correct answer versus direct strong fallback. |

## Safe Commands

Dry-run Fireworks model planning:

```bash
.venv/bin/python scripts/benchmark_fireworks_models.py \
  --dry-run \
  --tasks benchmarks/hard_model_benchmark_tasks_16.json \
  --limit 8 \
  --max-remote-calls 24 \
  --max-total-tokens 5000 \
  --max-estimated-cost-usd 1
```

Real ablation should be added only after the tiny benchmark confirms allowed
Gemma availability and cost behavior under `RUN_REAL_FIREWORKS_BENCH=1`.
