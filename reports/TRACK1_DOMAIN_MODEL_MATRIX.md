# Track 1 domain model matrix

| Runtime domain | Production model | Evidence |
|---|---|---|
| code_debug | Kimi K2P7 Code P3 | frozen classifier route; sealed 16/16 |
| code_generation | Kimi when classifier recognizes code; otherwise MiniMax | sealed classifier labeled these unknown, so MiniMax handled the frozen cases |
| factual | MiniMax M3 P0 | sealed 16/16 versus Kimi 15/16 |
| math | MiniMax M3 P0 | sealed 14/16 versus Kimi 12/16 |
| sentiment | MiniMax M3 P0 | sealed 16/16; tied |
| summarization | MiniMax M3 P0 | sealed 15/16 versus Kimi 14/16 |
| NER/extraction | MiniMax M3 P0 | sealed 16/16; tied |
| logic | MiniMax M3 P0 | sealed 16/16; tied |
| mixed/unknown | MiniMax M3 P0 | sealed 8/8 |

The prompt-only classifier itself matched the synthetic semantic labels only
48.21% on corrected validation and 41.67% on long context. The production
safety rule is therefore to send uncertain classifications to MiniMax, never a
narrow specialist.
