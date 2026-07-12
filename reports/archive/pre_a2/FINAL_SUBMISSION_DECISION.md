# Final submission decision

## 1. Outcome

TOKENTRIAGE_NOT_READY

## 2. Stable control

Source `53c4f850b91378719264cc04c40ee6361cf8a3ea`; image
`futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64`; digest
`sha256:7a90a20b319404c415fe05d7b6ebe52d4131e63cc8bb7d08dbc07ca717dfdb16`.
Historical observation: approximately 17/19 and 6,033 provider tokens. Exact repeated
official accuracy/token variance is unavailable. Offline constrained repetition produced
one output hash across 12/12 runs with zero provider calls.

## 3. Architectures tested

A0 was repeated offline. A1-A4 were unavailable. A5 was incomplete without remote
fallback. A6 was externally tested and rejected for promotion. A7 was rejected from prior
quality/resource evidence. A8 passed mechanics only; remote roles were unavailable.

## 4. Winning candidate

None. Stable A0 remains the best-supported control; it is not newly certified superior.

## 5. External generalization

A6 accepted 0/3,500 source-native tasks and 0/3,177 answerable tasks. Precision is
undefined at n=0, coverage 0%, false accepts 0. No paired accuracy improvement exists.

## 6. Adversarial results

A6 accepted 100/100 safe arithmetic controls correctly, with 100% precision (95% Wilson
96.30%–100%), 0/1,500 unsafe accepts, and 50% answerable-control coverage. It rejected 100
safe knowledge controls. This is selective safety, not a winning end-to-end system.

## 7. Model tournament

No current authorized model IDs were available. No role winner is declared. Prior Kimi-
only F0/K2/KCR/DF0 candidates tied 77/110 on the consumed seal.

## 8. Token economics

Current experiments made 0 remote calls and used 0 provider tokens because remote access
was unavailable. That cannot satisfy the actual-token promotion gate. Estimated tokens
are not substituted.

## 9. Reproducibility

Stable offline behavior was identical across 12 runs. The official 17/19 observation
cannot be reproduced because the exact task bundle, runtime authorization/configuration,
and per-call evidence are missing. Pickle is unsupported as a cause.

## 10. Docker certification

The unchanged runtime passed 12 repeated linux/amd64, 2 CPU, 4 GiB, network-disabled
500-task runs at 3.955-second p95 and 48.57 MiB peak RSS with valid minimal outputs. A6 was
not packaged because it failed external coverage.

## 11. Remaining risks

1. No current direct-remote accuracy ceiling or model-role tournament.
2. No independently authorized parser/critic configuration.
3. Zero A6 source-native coverage; no end-to-end hybrid evidence.
4. Historical official score and token variance are irreproducible.
5. No promoted candidate has actual-token or remote constrained-Docker certification.

## 12. Submission recommendation

No. Do not submit, release, merge, push an image, or replace stable production. The next
valid study requires injected exact `ALLOWED_MODELS` plus credentials, a committed parser/
critic candidate freeze, and new untouched external evidence before any new seal.

## 13. Git state

Worktree `/Users/namem/Documents/tokentriage-agent-generalization-tournament`; branch
`codex/generalization-tournament`; starting commit `30b867e…`; protocol freeze `a8a3531…`;
research implementation `bb3a620…`. No push, merge, image push, or submission occurred.
`main` remains at `2bf24c983b827150cd73a4f5b33dcc4ff464a696` and clean. Existing dirty
research worktrees remain untouched.
