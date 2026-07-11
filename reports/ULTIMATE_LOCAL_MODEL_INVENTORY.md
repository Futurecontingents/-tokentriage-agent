# Ultimate Local Model Inventory

Fresh screens used two CPU threads, 2,048 context, P2, and 16 easy tasks. RSS
is full-process macOS preflight; no model reached the >=99% precision gate.

| Model | Weight | Peak RSS | Cold load | Tokens/s | Easy score | Decision |
|---|---:|---:|---:|---:|---:|---|
| granite40-1b-q4 | 1.02 GB | 2.35 GB | 1.10s | 17.8 | 9/16 | reject quality |
| granite41-3b-q3 | 1.73 GB | 3.05 GB | 1.00s | 17.0 | 10/16 | reject quality |
| qwen25-15b-q4 | 0.99 GB | 2.22 GB | 0.47s | 56.9 | 11/16 | reject quality |
| qwen25-3b-q3 | 1.59 GB | 2.79 GB | 0.98s | 20.7 | 5/16 | reject quality |
| qwen3-06b-q8 | 0.64 GB | 1.70 GB | 0.57s | 129.1 | 7/16 | reject quality |
| qwen3-17b-q4 | 1.28 GB | 2.55 GB | 0.96s | 52.1 | 9/16 | reject quality |
| smollm2-17b-q4 | 1.06 GB | 2.66 GB | 0.80s | 48.5 | 7/16 | reject quality |
| Qwen2.5 3B Q4_K_M | historical | 4.02 GB | 0.50s | n/a | 2/3 probe | reject RSS |
| Phi-3.5 Mini Q4_K_M | historical | 4.92 GB | 5.56s | n/a | 1/3 probe | reject RSS |
| Qwen2.5 Coder 7B Q4_K_M | historical | 7.99 GB | 1.73s | n/a | 2/3 probe | reject RSS |

No local model advanced to medium validation or the production image.
