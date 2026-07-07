# Architecture

## System diagram

```text
┌────────────────────┐
│ /input/tasks.json  │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ IO Contract Layer  │  normalize ids, prompts, task types
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Feature Extractor  │  length, numbers, code, schema, keywords
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Task Classifier    │  math/code/factual/sentiment/NER/etc.
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Exact Cache        │  normalized prompt + task type -> accepted answer
└─────────┬──────────┘
          │ miss
          ▼
┌────────────────────┐
│ Deterministic Tier │  zero-token solvers
└─────────┬──────────┘
          │ candidate
          ▼
┌────────────────────┐
│ Verifier Gate      │  score, reasons, threshold
└──────┬────────┬─────┘
       │ accept │ reject
       ▼        ▼
   output   ┌────────────────────┐
            │ Local LLM Tier     │  Gemma/ROCm/quantized backend hook
            └─────────┬──────────┘
                      │ candidate
                      ▼
            ┌────────────────────┐
            │ Verifier Gate      │
            └──────┬────────┬────┘
                   │ accept │ reject
                   ▼        ▼
                output   ┌────────────────────┐
                         │ Fireworks Fallback │  OpenAI-compatible API
                         └─────────┬──────────┘
                                   ▼
                         ┌────────────────────┐
                         │ Final verification │
                         └─────────┬──────────┘
                                   ▼
                         ┌────────────────────┐
                         │ /output/results.json│
                         └────────────────────┘
```

## Main modules

| Module | Responsibility |
|---|---|
| `tokentriage/io_contract.py` | Read official `task_id`/`prompt` tasks from JSON, normalize supported local aliases, write `task_id`/`answer` result JSON. |
| `tokentriage/features.py` | Extract prompt features and infer task type. |
| `tokentriage/router.py` | Own all routing and escalation decisions. |
| `tokentriage/local_solvers/*` | Return local candidate answers without remote calls. |
| `tokentriage/models/local_llm.py` | Extension point for actual local model inference. Scaffold starts with a heuristic fallback. |
| `tokentriage/verifier.py` | Score candidate answers and produce gate reasons. |
| `tokentriage/providers/fireworks.py` | Remote OpenAI-compatible Fireworks client. |
| `tokentriage/cache.py` | Exact in-memory cache for repeated normalized prompts. |
| `tokentriage/eval/run_eval.py` | Local evaluation and routing/token proxy metrics. |

## Routing policy

The router evaluates candidates in this order:

1. Exact cache.
2. Deterministic solver matching the task type.
3. Generic deterministic solvers if task type is uncertain.
4. Local LLM/heuristic tier.
5. Fireworks fallback.

The router accepts a candidate only when:

```text
candidate is valid AND verifier.score >= threshold[task_type]
```

Thresholds are conservative by default. Lower them only after evaluation.

## Task type thresholds

| Task type | Default threshold | Reason |
|---|---:|---|
| math | 0.92 | Numeric answers are easy to verify, so false confidence should be rare. |
| code_debug/code_generation | 0.92 | Incorrect code can fail hidden tests. |
| factual_qa | 0.88 | Local hallucination risk is high. |
| logic | 0.88 | Short logic tasks can be deceptively hard. |
| summarization | 0.80 | Extractive summaries can be acceptable for simple cases. |
| NER | 0.76 | Spans can be checked against source text. |
| sentiment | 0.70 | Keyword and lightweight heuristics often work. |
| formatting | 0.78 | Schema validation is usually strong. |
| unknown | 0.90 | Unknown tasks should route conservatively. |

## Why deterministic solvers first

Deterministic solvers have three advantages:

1. zero remote token cost;
2. predictable behavior;
3. strong verifiability.

They should stay small and task-specific. Do not turn a deterministic solver into a hidden model client.

## Local model extension point

`tokentriage/models/local_llm.py` currently contains a heuristic placeholder. Replace it with a real local model backend when the target hardware/runtime is confirmed. Keep the public interface unchanged:

```python
class LocalLLMSolver:
    def solve(self, task: Task) -> CandidateAnswer | None:
        ...
```

Possible backends:

- ROCm/PyTorch local Gemma model;
- llama.cpp or GGUF local model;
- vLLM-compatible local endpoint;
- CPU-only tiny model fallback.

Any backend change must update `docs/DECISIONS.md`, `Dockerfile`, `README.md`, and eval notes.

## Remote provider

Remote calls are centralized in `tokentriage/providers/fireworks.py`.

Rules:

- read API key and model ids from env;
- never call remote from solvers;
- keep prompts short;
- request JSON-only output;
- track approximate token usage;
- fail gracefully when credentials are missing.

## Cache

The cache is intentionally exact and conservative:

```text
hash(normalized_prompt + inferred_task_type) -> answer
```

Do not add semantic cache unless eval proves it is safe.

## Failure behavior

If local answer fails and remote is unavailable:

1. return the best local candidate if any;
2. include debug route metadata only when debug output is enabled;
3. never crash the whole batch because one task is hard.

For final hackathon scoring, ensure `ALLOW_REMOTE=true` and Fireworks credentials/model ids are configured.
