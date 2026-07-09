# Prompting Policy

## Remote prompt shape

Remote prompts must be concise and schema-oriented:

```text
System: You are a concise benchmark solver. Return only JSON matching {"answer": ...}.
User: Task type, one short task-type instruction, and the task prompt.
```

Task-type instructions are bounded. Examples:

- math: final value only unless a unit is requested;
- code generation: code only, no markdown;
- NER: preserve requested schema or use a compact list/object;
- summarization: obey requested length and format exactly.

## Gemma judge prompt shape

The optional Gemma judge/repair/arbitration layer uses the same compact style
and only runs through the centralized Fireworks provider. It returns strict JSON
such as:

```json
{"decision":"accept","answer":"...","confidence":0.8,"reason":"short"}
```

Malformed judge output is treated as an escalation signal, not as an accepted
answer.

## Why short prompts

Track 1 scoring penalizes remote token usage. Long roleplay prompts, verbose reasoning requests, and repeated instructions increase cost.

## Output parsing

Preferred remote response:

```json
{"answer": "..."}
```

Fallback behavior:

1. Try JSON parse.
2. Try extracting the first JSON object from text.
3. If parse fails, use stripped content as answer and mark route metadata in debug mode.

## No chain-of-thought in final output

The final `answer` should be compact. Do not ask remote models to return long reasoning unless a specific benchmark task requires an explanation.
