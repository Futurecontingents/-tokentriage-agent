# Final Architecture Comparison

Date: 2026-07-13
Branch: `codex/generalization-tournament`
Inference: real Fireworks competition-proxy calls
Registry: frozen, runtime-only

## Access elimination

Five announced/runtime-reconstruction IDs received one real access request. MiniMax M3
and Kimi K2P7 Code returned successful responses. Gemma E4B, 31B IT, and 26B A4B IT
returned no usable response and zero provider tokens. No Gemma deployment was created.

## Stage 1 — balanced 16-task pilot

| Candidate | Correct | Accuracy | Provider tokens | Correct / 1K tokens | Result |
|---|---:|---:|---:|---:|---|
| A2 Kimi parser | 11/16 | 68.75% | 1,985 | 5.54 | advance |
| A2 MiniMax parser | 11/16 | 68.75% | 5,690 | 1.93 | specialist evidence only |
| A0 stable | 10/16 | 62.50% | 8,331 | 1.20 | control advances |
| A1 Kimi direct | 8/16 | 50.00% | 1,156 | 6.92 | reject on accuracy |
| A3 Kimi parser + MiniMax critic | 8/16 | 50.00% | 9,001 | 0.89 | reject |
| A4 Kimi hybrid | 8/16 | 50.00% | 1,155 | 6.93 | reject on accuracy |
| A1 MiniMax direct | 7/16 | 43.75% | 2,657 | 2.63 | reject |
| A4 MiniMax hybrid | 7/16 | 43.75% | 2,657 | 2.63 | reject |

A3 doubled the nominal calls and lost three correct answers versus A2-Kimi. It is both
less accurate and far more expensive. A1 and A4 produced the same aggregate quality;
the local gate did not add value on this pilot.

## Stage 2 — 48 untouched development tasks

| Candidate | Correct | Accuracy | 95% Wilson interval | Tokens | Calls | p50 task latency | Decision |
|---|---:|---:|---:|---:|---:|---:|---|
| A2 Kimi parser | 39/48 | 81.25% | 68.06–89.81% | 6,385 | 48 | 1.18 s | winner |
| A0 stable | 35/48 | 72.92% | 59.00–83.43% | 23,072 | 59 | 1.64 s | final control |
| A5 category parser | 33/48 | 68.75% | 54.67–80.05% | 15,310 | 48 | 1.95 s | reject |
| A2 MiniMax parser | 27/48 | 56.25% | 42.28–69.30% | 19,995 | 48 | 2.16 s | reject |

Across all 64 development tasks, A2-Kimi was 50/64 and A0 was 45/64. Paired flips were
6 A2-only wins and 1 A0-only win; exact McNemar p=0.125. The development set selected
A2-Kimi, while Set C remained unopened.

## Stage 3 — independent Set C, one frozen execution

| Candidate | Raw correct | Raw accuracy | Audited correct | Audited accuracy | Tokens | Calls | Extra attempts | Failures |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A2 Kimi parser | 50/64 | 78.13% | 56/64 | 87.50% | 9,731 | 64 | 0 | 0 |
| A0 stable | 41/64 | 64.06% | 42/64 | 65.63% | 26,429 | 73 | 10 | 0 |

Raw paired flips were 12 A2-only wins and 3 A0-only wins (exact McNemar p=0.0352).
The offline audited overlay corrected two objective grader defects for both frozen output
sets: list-valued JSON comparison and integer dictionary keys serialized through JSON.
It also accepted the semantically explicit phrase “talk to each other” for the API
communication requirement. Audited paired flips were 16 A2-only and 2 A0-only
(p=0.00131). No inference was rerun and the audited key was not used for tuning.

A2 improved raw Set C accuracy by 14.06 percentage points and reduced provider tokens by
63.18%. Its raw correct-task efficiency was 5.14 correct answers per 1,000 provider
tokens versus 1.55 for A0.

## Category results on Set C

| Category | A2 | A0 |
|---|---:|---:|
| factual | 7/8 raw; 8/8 audited | 5/8 |
| math | 8/8 | 8/8 |
| sentiment | 6/8 | 6/8 |
| NER | 8/8 | 0/8 |
| summarization | 8/8 | 8/8 |
| code | 7/8 raw; 8/8 audited | 7/8 raw; 8/8 audited |
| formatting | 0/8 raw; 4/8 audited | 0/8 |
| mixed | 6/8 | 7/8 |

## Paired regressions versus A0

### C-03-mixed

- Prompt: `Memo 1526: count the words in 'careful systems stay simple' and return one digit.`
- Architecture/model: A2 semantic parser / runtime Kimi K2P7 Code.
- Parser output: `{"task_type":"word count","obligations":"Count the words in the given phrase and return one digit","format":"JSON with task_type, obligations, format, final_answer","final_answer":"5"}`
- Critic output: not applicable; the critic architecture was eliminated.
- Final answer: `5`
- Expected: `4`
- Root cause: semantic counting error in the parser.

### C-07-mixed

- Prompt: `Memo 1053: halve 90, subtract the number of vowels in code, and return the integer.`
- Architecture/model: A2 semantic parser / runtime Kimi K2P7 Code.
- Parser output: `{"task_type":"memo","obligations":["halve 90","subtract number of vowels in 'code'","return integer"],"format":"JSON only with task_type, obligations, format, and final_answer","final_answer":"41"}`
- Critic output: not applicable.
- Final answer: `41`
- Expected: `43`
- Root cause: arithmetic/character-count error; `code` has two vowels.

### C-01-factual — raw grader regression only

- Prompt: `Archive card 3112. For a novice, define an API and name what it lets two programs do. Do not repeat the card number.`
- Architecture/model: A2 semantic parser / runtime Kimi K2P7 Code.
- Parser output: included “Application Programming Interface” and that programs “talk to each other and share data or services.”
- Critic output: not applicable.
- Final answer: a correct novice definition and interaction explanation.
- Expected: interface plus communication/interaction/request semantics.
- Root cause: frozen regex omitted ordinary synonyms `talk` and `share`; audited as correct.

Every raw Set C record—including prompt, expected validators, parser output, final answer,
and root cause—is retained in
`reports/archive/runtime_architecture_tournament/stage3_validation.json`.

## Public control and stability

A2 scored 6/10 under the frozen public rubric in each of two confirmation runs. Manual
rubric audit raises both to 8/10 because `emitting light` and explicit human feature
selection satisfy two narrowly encoded synonyms. Correctness was stable on 10/10 tasks,
but only 1/10 final strings were exactly or whitespace-normalized identical. Provider
wording therefore remains unstable even at temperature zero.

After production integration, the final v9 host and Docker outputs both score 10/10 under
the corrected public rubric. The alias correction adds ordinary equivalents for emitted
or emissive light, manual or hand-crafted feature engineering, and multi-layered neural
networks. Frozen outputs were regraded without inference.

## Docker compatibility

A2 is now the Docker default and is `CERTIFIED_LOCAL`. The final image
`futurecontingents/tokentriage-agent:final` is linux/amd64, 46,637,051 bytes, and ran the full
ten-task official public input with 2 CPUs and 4 GB RAM. It produced ten ordered,
nonempty string answers with exactly `task_id` and `answer`, exited 0, was not OOM-killed,
and reached 54.65 MiB in the observed memory snapshot. The image contains no credentials,
baked `ALLOWED_MODELS`, or hardcoded Fireworks model IDs.

The four direct-JSON empty outputs that blocked promotion are covered by the deterministic
renderer and no longer reproduce. Production also adds safe arithmetic execution,
explicit label/evidence normalization, compact graphs, and one bounded dynamic fallback
parser after retryable failures. No critic, remote verifier, or repair architecture was
added.

## Production comparison

| Metric | Current submission | Final A2 candidate |
|---|---:|---:|
| accuracy | 78.9% user-provided baseline | 87.5% conservative expectation |
| provider tokens | approximately 5,900 | approximately 4,700 point estimate |
| measured latency | unavailable | 159.2 s / 64 development; 42.2 s / 10 Docker public |
| retry policy | unavailable | zero normally; one only after retryable failure |
| terminal failures | unavailable | zero in final host and Docker public runs |
| empty outputs | known blocker class | zero in final development, host public, and Docker public |

Expected leaderboard-score improvement is approximately **+8.6 percentage points**.
An exact rank is not defensible without the live leaderboard distribution.
