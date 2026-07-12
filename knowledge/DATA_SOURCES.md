# Knowledge Data Sources

The runtime database contains short structured facts, not copied articles. The exact
source/version/license/retrieval metadata is machine-readable in
`knowledge/manifests/sources.json`; the normalized database stores the originating
source and URL on every fact.

| Source | Included fields | Transformation |
|---|---|---|
| GeoNames | city/country identifiers, coordinates, feature/country codes, population, timezone, capitals, currencies, languages | Unicode-normalize; select populated cities deterministically; emit one predicate/object fact per nonempty field; aliases remain separate |
| IANA service registry | service name, port/range, transport protocol, description | trim registry fields; reject unassigned/empty identifiers; emit exact registry facts |
| Unicode CLDR 48.2 | English display names for language, territory, and currency codes | parse versioned JSON; exclude alternate display-name variants from canonical-fact counts; store them only as aliases when used |
| ITIS | accepted scientific names, ranks, parent taxon identifiers | read official SQLite download; select valid/accepted names deterministically; emit rank and hierarchy facts; synonyms do not count as canonical facts |
| NIST CODATA | constant name, value, uncertainty, unit | parse official fixed-width ASCII table; preserve published strings; do not recompute constants |
| Wikidata | chemical element identifiers, English labels, symbols, atomic numbers, and selected statements | run a checked-in bounded SPARQL query; deduplicate statement triples; no Wikipedia prose |
| QUDT 3.4 | unit identifiers, English labels, symbols, UCUM codes, conversion multipliers and offsets | parse the official Turtle vocabulary with a narrow literal-property parser; omit multi-valued semantic edges from exact facts |

Raw downloads are ignored by Git. The build records SHA-256 digests so the exact input
snapshot can be audited even when an upstream rolling URL later changes.
