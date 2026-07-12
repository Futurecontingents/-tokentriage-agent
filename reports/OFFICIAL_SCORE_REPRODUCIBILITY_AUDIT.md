# Official score reproducibility audit

## Question

The repository records an approximate historical competition observation of 17/19
(~89.5%) and 6,033 provider tokens, while other 19-task observations were nearer 15/19 or
lower. The exact leaderboard export and evaluator task bundle are not archived.

## What was reproduced

The exact stable image
`futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64` at digest
`sha256:7a90a20b319404c415fe05d7b6ebe52d4131e63cc8bb7d08dbc07ca717dfdb16`
was run 12 times on the same 500-task runtime-only batch, with `linux/amd64`, 2 CPUs,
4 GiB, no network, remote disabled, sequential order, and identical input. Every run
exited zero, wrote valid ordered output, and produced the same output hash:
`77fcebfac550d96a784d2d5b6b455d403dd5ddc9008f476ab10b32e65f48300b`.

The research-control image also produced this exact hash in 12/12 runs. This supports
determinism of the local/offline execution path only. It says nothing about remote answer
quality or the historical official tasks.

## Environment audit

- container Python: 3.11.15 for both images;
- installed packages match exactly, including `requests==2.34.2` and `urllib3==2.7.0`;
- no `.pkl`, `.pickle`, or `.joblib` files exist in the worktree;
- runtime iterates tasks sequentially and checkpoints ordered rows;
- `PYTHONHASHSEED=0` is set only inside the bounded code subprocess, but 12-run output
  agreement provides direct local evidence against observable hash-order drift here;
- both runs used `ALLOW_REMOTE=false`, no cache, no network, and the same task ordering.

## What could not be reproduced

The exact historical 19 prompts, environment variables, allowlist, requested/returned
model IDs, prompts, remote concurrency, retry/timeout events, provider model revisions,
usage metadata, and per-task answers are unavailable. Current credentials and allowlist
are also absent. Consequently the official accuracy, token count, variance, substitutions,
and remote instability cannot be rerun or attributed.

## Supported conclusion

Pickle/serialization and local iteration nondeterminism are unsupported explanations.
The observed discrepancy remains consistent with—but does not prove—different task
bundles, remote model/provider drift or stochasticity, allowlist/model changes, truncation,
timeouts, retries, or evaluator variation. The evidence is insufficient to rank those
hypotheses. Treat 17/19 as a historical observation, not a reproducible control estimate.
