# Final Submitted Architecture

Submitted artifact:

```text
futurecontingents/tokentriage-agent:final@sha256:7aa408f8e39d4559ca69ca71b83e75d04f3b4f01ab24ce38e2191004bd8909fc
```

## Selected architecture

**A2 — one runtime-selected semantic parser call followed by deterministic graph
execution/rendering.**

Observed tournament role: runtime Kimi K2P7 Code as semantic parser. Production selects
by runtime parser capability and contains no exact model ID. Direct answering, critic,
remote verifier, and repair are disabled. One alternate runtime parser is used only after
a retryable primary-provider failure.

## Quantitative case

- Development: A2 50/64 versus A0 45/64.
- Independent Set C raw: A2 50/64 versus A0 41/64.
- Independent Set C audited: A2 56/64 versus A0 42/64.
- Raw paired Set C significance: exact McNemar p=0.0352.
- Provider tokens: 9,731 versus 26,429, a 63.18% reduction.
- Calls/failures: 64 calls, zero retries, zero provider failures.
- Production development: 58/64 raw (90.63%), 15,767 provider tokens, zero empty rows.
- Final public host: 10/10 semantic, 3,904 provider tokens, zero terminal failures.
- Final Docker: 10/10 semantic, exact public schema, zero empty rows, exit 0, no OOM.
- Conservative expected accuracy: 87.5%; expected 19-task usage: approximately 4,700
  provider tokens, with a measured prompt-mix range of roughly 2,900–7,400.
- Expected improvement over the user-provided 78.9% baseline: approximately +8.6 points.
- Expected leaderboard position: above the current submission if the internal lift
  transfers; exact rank is not estimable without the live score distribution.

## Remaining risks

1. Local-to-hidden transfer previously failed; 87.5% is an estimate, not an official score.
2. Provider wording varies at temperature zero, although final public semantic correctness
   and schema remained stable.
3. Character-count semantics can still fail when the parser emits a wrong expression.
4. A retryable failure can consume one additional call and push token usage above the
   point estimate; a double provider failure still returns a valid but low-quality fallback.
5. Gemma was not callable in the local development configuration. Compatibility is
   preserved through runtime family detection, but no Gemma quality claim is made.
6. Exact leaderboard rank cannot be estimated without the live score distribution.

## Final status

**SUBMITTED**

The A2 winner is fully integrated, publicly available, and submitted. Its conservative expected
accuracy is above the 78.9% current-submission baseline, the four empty formatting outputs
are fixed, every tested production task emits a nonempty public answer, and the final
linux/amd64 image passes the required 2 CPU/4 GB runtime envelope. The public source and
release documentation describe that exact submitted runtime.
