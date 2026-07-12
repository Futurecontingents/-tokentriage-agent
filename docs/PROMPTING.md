# Production Prompting Policy

The submitted image uses the frozen A2 prompt in `tokentriage/a2.py`. Do not edit it when
reproducing the competition submission.

## Contract

The semantic parser returns one compact JSON object with:

- `task_type`;
- `obligations`;
- `output_contract`;
- `calculation_steps`; and
- `final_answer`.

The prompt requires compact output, preserves explicit constraints and source evidence,
caps ordinary final answers unless the user requests more, and asks arithmetic steps to
use a locally executable numeric expression subset.

## Runtime settings

- temperature: `0`;
- reasoning effort: `none`;
- response mode: JSON object;
- maximum completion: 384 tokens; and
- model: dynamically selected from runtime `ALLOWED_MODELS`.

There is no chain-of-thought request, model-family-specific prompt, critic prompt, judge
prompt, or remote repair prompt in production.

## Local rendering

The provider response is not written directly. The deterministic renderer unwraps the
graph, preserves direct JSON, safely executes supported arithmetic, normalizes explicit
contracts, and guarantees a non-empty string. See [ARCHITECTURE.md](ARCHITECTURE.md).
