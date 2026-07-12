# V5 token-reduction result

Token minimization is not enabled because the accuracy premise is unmet.

## Local gate

Experimental checked-local acceptance can avoid one (H1/H2) or two (H3 N=3)
of sixteen remote calls on this small stress prefix. Those candidates are JSON
structure checks, not independently validated semantics, so production keeps
`HYBRID_ACCEPT_CHECKED_LOCAL=false`. Proven deterministic answers remain zero
token, but hard-16 contained no applicable proof-backed case.

## Safe compression

V5 compression is intentionally whitespace-only with deterministic protection
for numbers, negation, brackets, and capitalized entities. On hard-16, it saved
0 characters (and therefore no demonstrated prompt tokens); after requiring an
actual size reduction it applied to 0/16 tasks. `ENABLE_TASK_COMPRESSION=false`
is retained. No accuracy comparison can justify enabling a zero-saving path.

## Decision

The best token-efficient *safe* configuration is the same verifier-gated
fallback as the accuracy configuration: do not replace a remote solve with an
unchecked local answer. There is no measured accuracy-preserving Fireworks token
reduction to ship.
