# Semantic NER Source-Span Implementation

## Component boundary

`semantic_ner_source_spans` is the sole post-N0 component. It is controlled by
`ENABLE_SEMANTIC_NER=false` by default and is independent of
`ENABLE_CATEGORY_PROMPTS`, which remains false. It uses only the Python standard
library and never calls Fireworks.

The component recognizes only explicit extraction requests with a distinct
`Text:`, `Source:`, `Passage:`, or `Input:` delimiter. It supports exact,
ordered JSON-array extraction for emails, URLs, phone numbers, dates, times,
money, and percentages. It also supports structured `text`/`start`/`end`/`type`
arrays for those same families. Each detected entity retains source offsets and
the verifier requires exact text, source order, complete detected coverage, and
valid offsets/types before it can verify a candidate.

People, organizations, locations, generic named entities, missing source
delimiters, and unsupported output schemas produce an explicit unsupported
result and cannot become a local answer. Remote answers can be checked against
the same semantic evidence only when the task is supported; a concrete failure
can trigger the existing single router-owned repair. A failed semantic check is
never accepted merely because its outer JSON shape is valid.

## Integration and integrity

- `tokentriage/semantic.py` supplies the typed, no-side-effect semantic result.
- `tokentriage/semantic_ner.py` owns recognition, source-span evidence, exact
  candidates, and semantic verification.
- The router accepts an exact candidate only after normal answer-contract
  validation; otherwise it falls through to generic Kimi. Cache identity now
  contains enabled state plus semantic tool and verifier versions.
- Diagnostics record only entity type and offsets, never duplicate source entity
  text. Public results remain only `task_id` and `answer`.
- Production code does not import `benchmarks/semantic_ner`, expected answers,
  or validators. The evaluator receives those values only after the component
  has produced its result.

## Benchmark splits

| Split | Tasks | Creation / use | SHA-256 |
|---|---:|---|---|
| Development | 24 | Manually authored/reviewed, development only | `1a2dfe5901a13ef95e27461c86f7a0c0f768ad1de2a56ca2a055e6a85472bae0` |
| Validation | 16 | Manually authored/reviewed, source/entity and template-family disjoint from development | `fd61d0d6de5e1e17da7aec3bcb64f5e956b54e678dfdecfd5c08d44cb7b12490` |
| Sealed final | 0 visible | Owner-only specification; not created or inspected by the coding agent | template SHA `96998c8a6ce64fea5c556b1bc5c2486abd1d0b30969e39c1946fe98dbed404a6` |

Development has 17 supported exact cases and 7 unsupported/negative cases.
Validation has 11 supported exact cases and 5 unsupported/negative cases. The
fixtures include multiple entity families, mixed entity requests, empty exact
sets, structured offsets, irrelevant quantities, unsupported semantic types,
missing delimiters, prose contracts, and non-NER extraction negatives.

## Offline results

| Split | Recognition precision / recall | Supported strict | Semantic false accepts | Semantic false rejects | Unsupported rate | p50 / p95 tool latency |
|---|---:|---:|---:|---:|---:|---:|
| Development | 1.00 / 1.00 | 17/17 | 0 | 0 | 29.17% | 0.014 / 0.145 ms |
| Validation | 1.00 / 1.00 | 11/11 | 0 | 0 | 31.25% | 0.025 / 0.149 ms |

These values demonstrate behavior on the reviewed component fixtures only. They
do not claim broad NER completeness, hidden-evaluation accuracy, or sealed-final
performance.

## Verification

- Full test suite: 173 passed.
- Changed-path Ruff: passed.
- `git diff --check`: passed.
- No-network semantic-enabled public smoke: six ordered rows with only
  `task_id` and `answer`; debug output was written separately.
- Smoke resource observation: 0.09 s wall-clock and 36,601,856-byte maximum RSS
  on the local macOS host. The component is standard-library-only and has no
  Linux/amd64 or 2-vCPU dependency concern, but this is not a Docker claim.
- Candidate repeatability was identical across repeated process invocations.

## Unsupported cases and limits

The tool intentionally does not claim full person, organization, or location
NER coverage from capitalization or suffix regexes. It also does not accept an
answer just because all returned strings occur in the source: it requires the
entire deterministic set in source order. A manually isolated sealed final has
not been supplied; its owner procedure is
`benchmarks/semantic_ner/SEALED_FINAL_OWNER_TEMPLATE.md`.
