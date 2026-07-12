# Super Router Knowledge Base

## Outcome

The reproducible SQLite build contains **98,309 valid canonical facts** from seven
licensed sources. This exceeds the hard 25,000-record gate and falls within the requested
50,000–100,000 target. The 659-entry public competitor implementation is exceeded by
approximately 149 times on canonical-fact count; aliases and indexes are excluded from
that comparison.

| Metric | Count |
|---|---:|
| canonical facts | 98,309 |
| aliases | 60,210 |
| entities | 20,873 |
| predicates | 51 |
| source datasets | 7 |
| FTS index rows | 98,309 |
| malformed stored records | 0 |
| duplicate stored records | 0 |
| conflicting stored subject/predicate groups | 0 |

Build-time normalization excluded 692 duplicate source rows and 314 records belonging to
multi-object subject/predicate groups. Neither category contributes to the canonical
count. The database is 60,715,008 bytes and has SHA-256
`5d811156d563c6903178541f74cf40b23d570a677d69fe3a7428981e0a899363`.

## Sources and licenses

| Source | License |
|---|---|
| GeoNames | CC BY 4.0 |
| IANA/IETF protocol registry | public-domain dedication / broad permissive license |
| Unicode CLDR 48.2 | Unicode-3.0 |
| ITIS | CC0 1.0 |
| NIST CODATA table | NIST public-data notice with attribution |
| Wikidata | CC0 1.0 |
| QUDT 3.4 | CC BY 4.0 |

Every fact stores source name, source URL, license, retrieval timestamp, confidence, and
version. Raw upstream dumps are untracked; exact asset SHA-256 values are recorded in
`knowledge/manifests/build_report.json`.

## Breadth

| Domain | Canonical facts | Suggested target | Status |
|---|---:|---:|---|
| geography and geopolitics | 42,861 | 4,000 | exceeds |
| biology and taxonomy | 14,793 | 2,000 | exceeds; anatomy-specific depth is not isolated |
| computer science and technology | 10,144 | 4,000 | exceeds |
| units and conversions | 11,050 | 1,000 | exceeds |
| languages, currencies, aliases | 6,691 | 2,000 | exceeds |
| history and major institutions | 6,851 | 3,000 | exceeds |
| mathematics and statistics | 4,404 | 2,000 | exceeds |
| science and physical constants | 972 | 3,000 | short by 2,028 |
| chemistry/elements and other verified facts | 543 | chemistry 2,000 + other 2,000 | short |

The science/chemistry/other shortfall is reported rather than padded. It is numerically
compensated by licensed biology, units, technology, geography, language, history, and
math facts, but it remains a breadth limitation for release review.

## Runtime measurements

On the host Python 3.13 run, read-only SQLite startup was 0.26 ms. End-to-end exact-engine
latency on 3,792 validation tasks was 0.045 ms p50 and 0.065 ms p95, including factual
lookups where applicable. The family-disjoint 600-task factual validation subset accepted
462 answers (77.0% coverage), all 462 correct: 100% accepted precision and zero false
accepts. These figures are synthetic benchmark evidence, not hidden-evaluation accuracy.

## Acceptance boundary

Lookup normalizes Unicode, case, punctuation, and whitespace, then requires one exact
canonical/alias subject, one supported predicate, one nonconflicting object, and source
confidence at least 0.99. Ambiguous entity names, unsupported predicates, and conflicting
objects abstain. Unrestricted fuzzy retrieval is not enabled.
