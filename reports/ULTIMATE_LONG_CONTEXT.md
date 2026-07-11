# Ultimate Long-Context Results

Two tasks were selected from each 250-500, 1k-2k, 3k-5k, 8k-12k, and 15k-25k
bucket. The frozen hybrid passed 10/10
with 418259 provider tokens and no reported semantic
failure.

The preflight estimate was 222,200 tokens, but provider accounting was 418,259,
exceeding the 300,000 long-context sub-ceiling by 118,259. This is recorded as
an estimation/control failure; all further long-context calls stopped. The
overall 2,000,000-token and $8 ceilings remain intact.
