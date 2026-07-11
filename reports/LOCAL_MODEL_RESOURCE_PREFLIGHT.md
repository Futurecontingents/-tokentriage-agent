# Local Model Resource Preflight

All fresh runs used two threads, 1,024 context, temperature zero, embedded GGUF
chat templates, one persistent load, and streaming SHA-256. RSS values are
macOS full-process `ru_maxrss`; linux/amd64 promotion still requires Docker.

## Harness correction

The earlier `benchmark_local_roles.py` used
`hashlib.sha256(model_path.read_bytes())`. That allocated the entire GGUF after
load and permanently inflated process peak RSS by roughly the weight size. The
new harness hashes in 1 MiB blocks. Earlier role-run RSS figures are withdrawn;
their quality records remain usable. Independent direct after-load measurements
were not affected by this specific bug.

| Model | Quant | Load | RSS after load | Peak RSS | Avg generated tok/s | Direct corrected-16 | Decision |
|---|---|---:|---:|---:|---:|---:|---|
| Granite 4.0 1B | Q4_K_M | 0.43s | 2.25 GB | 2.29 GB | 41.5 | 6/16 | Fits; role benchmark |
| Qwen3 0.6B | Q8_0 | 0.34s | 1.53 GB | 1.67 GB | 43.4 | 2/16 | Reject quality |
| Qwen2.5 1.5B | Q4_K_M | 0.81s | 2.14 GB | 2.29 GB | 27.4 | 6/16 prior corrected run | Fits; inferior typed roles |
| Qwen2.5 3B | Q3_K_M | 0.62s prior | 2.57 GB prior | role peak withdrawn | prior direct 7–8/16 | Fits preflight; role quality failed |
| Qwen3 1.7B | Q4_K_M | 0.63s prior | 2.53 GB prior | role peak withdrawn | 7/16 prior | Fits preflight; role quality failed |
| Granite 4.1 3B | Q3_K_M | 1.15s prior | 2.76 GB prior | role peak withdrawn | 9/16 prior | Direct signal only; typed roles failed |
| SmolLM2 1.7B | Q4_K_M | 0.36s prior | 2.32 GB prior | role peak withdrawn | 5/16 prior | Reject quality |
| Qwen2.5 3B | Q4_K_M | 0.50s prior | 4.02 GB prior | above limit | 2/3 probe | Reject RSS |
| Phi-3.5 Mini | Q4_K_M | 5.56s prior | 4.92 GB prior | above limit | 1/3 probe | Reject RSS |
| Qwen2.5 Coder 7B | Q4_K_M | 1.73s prior | 7.99 GB prior | above limit | 2/3 probe | Reject RSS |

No model above the 3.6 GB experimental ceiling advanced.
