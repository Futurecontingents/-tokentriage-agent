#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
import sys
import zipfile
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.knowledge.store import normalize_lookup_text  # noqa: E402

MIN_CANONICAL_FACTS = 25_000
MIN_SOURCE_DATASETS = 5
USER_AGENT = "TokenTriageKnowledgeBuilder/1.0 (research; source in public repository)"

WIKIDATA_ELEMENT_QUERY = """
SELECT ?item ?itemLabel ?atomicNumber ?symbol ?mass ?meltingPoint ?boilingPoint ?density
WHERE {
  ?item wdt:P31 wd:Q11344;
        wdt:P1086 ?atomicNumber;
        wdt:P246 ?symbol.
  OPTIONAL { ?item wdt:P2067 ?mass. }
  OPTIONAL { ?item wdt:P2101 ?meltingPoint. }
  OPTIONAL { ?item wdt:P2102 ?boilingPoint. }
  OPTIONAL { ?item wdt:P2054 ?density. }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
ORDER BY ?atomicNumber
""".strip()

WIKIDATA_MATH_QUERY = """
SELECT ?item ?itemLabel ?description
WHERE {
  ?item wdt:P31/wdt:P279* wd:Q24034552.
  OPTIONAL { ?item schema:description ?description FILTER(LANG(?description) = "en") }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
LIMIT 2500
""".strip()

WIKIDATA_INSTITUTION_QUERY = """
SELECT ?item ?itemLabel ?countryLabel ?inception
WHERE {
  VALUES ?type { wd:Q3918 wd:Q484652 }
  ?item wdt:P31 ?type.
  OPTIONAL { ?item wdt:P17 ?country. }
  OPTIONAL { ?item wdt:P571 ?inception. }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
LIMIT 2500
""".strip()


@dataclass(frozen=True, slots=True)
class FactInput:
    canonical_subject: str
    predicate: str
    canonical_object: str
    aliases: tuple[str, ...]
    domain: str
    source_name: str
    source_url: str
    license: str
    retrieved_at: str
    confidence: float
    version: str
    valid_from: str | None = None
    valid_to: str | None = None


@dataclass(slots=True)
class BuildStats:
    emitted: int = 0
    duplicates: int = 0
    malformed: int = 0
    contradictions: int = 0
    aliases: int = 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the provenance-tracked SQLite KB")
    parser.add_argument("--manifest", type=Path, default=ROOT / "knowledge/manifests/sources.json")
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "knowledge/raw")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "knowledge/normalized/super_router.sqlite",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "knowledge/manifests/build_report.json",
    )
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--max-geonames-cities", type=int, default=4_000)
    parser.add_argument("--max-iana-services", type=int, default=2_500)
    parser.add_argument("--max-itis-taxa", type=int, default=3_000)
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def asset_filename(url: str) -> str:
    name = url.rstrip("/").rsplit("/", 1)[-1]
    return name or "download.bin"


def download(url: str, destination: Path) -> None:
    if destination.is_file() and destination.stat().st_size > 0:
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".partial")
    with requests.get(
        url,
        headers={"User-Agent": USER_AGENT},
        stream=True,
        timeout=(10, 180),
    ) as response:
        response.raise_for_status()
        with temporary.open("wb") as handle:
            for chunk in response.iter_content(1024 * 1024):
                if chunk:
                    handle.write(chunk)
    temporary.replace(destination)


def fetch_wikidata(destination: Path, query: str) -> None:
    if destination.is_file() and destination.stat().st_size > 0:
        return
    response = requests.get(
        "https://query.wikidata.org/sparql",
        params={"query": query, "format": "json"},
        headers={"User-Agent": USER_AGENT, "Accept": "application/sparql-results+json"},
        timeout=(10, 120),
    )
    response.raise_for_status()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(response.content)


def source_map(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    rows = manifest.get("sources", [])
    if not isinstance(rows, list):
        raise ValueError("source manifest must contain a sources list")
    mapping: dict[str, dict[str, Any]] = {}
    for row in rows:
        if not isinstance(row, dict) or not str(row.get("name", "")).strip():
            raise ValueError("invalid source manifest row")
        required = {"name", "domain", "version", "license", "license_url", "assets"}
        missing = sorted(required - set(row))
        if missing:
            raise ValueError(f"source row missing: {', '.join(missing)}")
        if not str(row["license"]).strip() or str(row["license"]).upper() == "UNKNOWN":
            raise ValueError(f"unreviewed license for {row['name']}")
        mapping[str(row["name"])] = row
    return mapping


def fact(
    source: dict[str, Any],
    retrieved_at: str,
    subject: str,
    predicate: str,
    obj: object,
    *,
    aliases: Iterable[str] = (),
    domain: str | None = None,
    source_url: str | None = None,
    confidence: float = 1.0,
) -> FactInput | None:
    clean_subject = " ".join(str(subject).split())
    clean_predicate = normalize_lookup_text(predicate).replace(" ", "_")
    clean_object = " ".join(str(obj).split())
    if not clean_subject or not clean_predicate or not clean_object:
        return None
    clean_aliases = tuple(
        dict.fromkeys(" ".join(str(value).split()) for value in aliases if str(value).strip())
    )
    return FactInput(
        canonical_subject=clean_subject,
        predicate=clean_predicate,
        canonical_object=clean_object,
        aliases=clean_aliases,
        domain=domain or str(source["domain"]),
        source_name=str(source["name"]),
        source_url=source_url or str(source["assets"][0]),
        license=str(source["license"]),
        retrieved_at=retrieved_at,
        confidence=confidence,
        version=str(source["version"]),
    )


def parse_geonames(
    raw_dir: Path,
    source: dict[str, Any],
    retrieved_at: str,
    max_cities: int,
) -> Iterator[FactInput]:
    country_path = raw_dir / "countryInfo.txt"
    countries: dict[str, str] = {}
    with country_path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip() or line.startswith("#"):
                continue
            values = line.rstrip("\n").split("\t")
            if len(values) < 17:
                continue
            iso, iso3, _numeric, _fips, name, capital, area, population = values[:8]
            continent, tld, currency_code, currency_name, phone, postal, languages = values[8:15]
            geonameid = values[16]
            subject = f"geonames-country:{geonameid}:{name}"
            aliases = (name, iso, iso3)
            countries[iso] = name
            fields = {
                "iso_alpha_2": iso,
                "iso_alpha_3": iso3,
                "capital": capital,
                "area_square_km": area,
                "population": population,
                "continent_code": continent,
                "top_level_domain": tld,
                "currency_code": currency_code,
                "currency_name": currency_name,
                "calling_code": phone,
                "postal_code_format": postal,
                "languages": languages,
            }
            for predicate, value in fields.items():
                row = fact(source, retrieved_at, subject, predicate, value, aliases=aliases)
                if row:
                    yield row

    archive = raw_dir / "cities15000.zip"
    with zipfile.ZipFile(archive) as bundle:
        member = next(name for name in bundle.namelist() if name.endswith(".txt"))
        with bundle.open(member) as binary:
            rows: list[list[str]] = []
            for raw in io.TextIOWrapper(binary, encoding="utf-8"):
                values = raw.rstrip("\n").split("\t")
                if len(values) >= 19:
                    rows.append(values)
    rows.sort(key=lambda values: (-int(values[14] or "0"), int(values[0])))
    for values in rows[:max_cities]:
        geonameid, name, ascii_name, alternate = values[:4]
        latitude, longitude, feature_class, feature_code, country_code = values[4:9]
        population, elevation, dem, timezone, modified = values[14:19]
        subject = f"geonames-city:{geonameid}:{name}"
        aliases = [name, ascii_name]
        aliases.extend(item for item in alternate.split(",")[:16] if item)
        fields = {
            "country_code": country_code,
            "country_name": countries.get(country_code, ""),
            "latitude": latitude,
            "longitude": longitude,
            "feature_class": feature_class,
            "feature_code": feature_code,
            "population": population if population != "0" else "",
            "elevation_m": elevation or dem,
            "timezone": timezone,
            "source_modified_date": modified,
        }
        for predicate, value in fields.items():
            row = fact(source, retrieved_at, subject, predicate, value, aliases=aliases)
            if row:
                yield row


def parse_iana(
    raw_dir: Path,
    source: dict[str, Any],
    retrieved_at: str,
    maximum: int,
) -> Iterator[FactInput]:
    path = raw_dir / "service-names-port-numbers.csv"
    accepted = 0
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            service = str(row.get("Service Name", "")).strip()
            port = str(row.get("Port Number", "")).strip()
            protocol = str(row.get("Transport Protocol", "")).strip().lower()
            if not service or not port or not protocol:
                continue
            subject = f"iana-service:{service}:{protocol}:{port}"
            fields = {
                "service_name": service,
                "port_number": port,
                "transport_protocol": protocol,
                "description": str(row.get("Description", "")).strip(),
                "registration_date": str(row.get("Registration Date", "")).strip(),
            }
            for predicate, value in fields.items():
                item = fact(source, retrieved_at, subject, predicate, value, aliases=(service,))
                if item:
                    yield item
            accepted += 1
            if accepted >= maximum:
                return


def _nested(payload: dict[str, Any], *keys: str) -> dict[str, Any]:
    current: Any = payload
    for key in keys:
        if not isinstance(current, dict):
            return {}
        current = current.get(key, {})
    return current if isinstance(current, dict) else {}


def parse_cldr(
    raw_dir: Path, source: dict[str, Any], retrieved_at: str
) -> Iterator[FactInput]:
    languages_payload = json.loads((raw_dir / "languages.json").read_text(encoding="utf-8"))
    languages = _nested(languages_payload, "main", "en", "localeDisplayNames", "languages")
    for code, name in sorted(languages.items()):
        if "-alt-" in code or not isinstance(name, str):
            continue
        subject = f"cldr-language:{code}:{name}"
        item = fact(source, retrieved_at, subject, "english_name", name, aliases=(code, name))
        if item:
            yield item

    territories_payload = json.loads((raw_dir / "territories.json").read_text(encoding="utf-8"))
    territories = _nested(
        territories_payload, "main", "en", "localeDisplayNames", "territories"
    )
    for code, name in sorted(territories.items()):
        if "-alt-" in code or not isinstance(name, str):
            continue
        subject = f"cldr-territory:{code}:{name}"
        item = fact(source, retrieved_at, subject, "english_name", name, aliases=(code, name))
        if item:
            yield item

    currencies_payload = json.loads((raw_dir / "currencies.json").read_text(encoding="utf-8"))
    currencies = _nested(currencies_payload, "main", "en", "numbers", "currencies")
    for code, values in sorted(currencies.items()):
        if not isinstance(values, dict):
            continue
        subject = f"cldr-currency:{code}:{values.get('displayName', code)}"
        for predicate, key in (("english_name", "displayName"), ("symbol", "symbol")):
            item = fact(
                source,
                retrieved_at,
                subject,
                predicate,
                values.get(key, ""),
                aliases=(code, str(values.get("displayName", ""))),
            )
            if item:
                yield item

    territory_info_payload = json.loads(
        (raw_dir / "territoryInfo.json").read_text(encoding="utf-8")
    )
    territory_info = _nested(territory_info_payload, "supplemental", "territoryInfo")
    for territory, values in sorted(territory_info.items()):
        if not isinstance(values, dict):
            continue
        populations = values.get("languagePopulation", {})
        if not isinstance(populations, dict):
            continue
        for language, properties in sorted(populations.items()):
            if not isinstance(properties, dict):
                continue
            subject = f"cldr-territory-language:{territory}:{language}"
            fields = {
                "territory_code": territory,
                "language_code": language,
                "population_percent": properties.get("_populationPercent", ""),
                "official_status": properties.get("_officialStatus", ""),
            }
            for predicate, value in fields.items():
                item = fact(
                    source,
                    retrieved_at,
                    subject,
                    predicate,
                    value,
                    aliases=(f"{territory} {language}",),
                )
                if item:
                    yield item

    currency_data_payload = json.loads(
        (raw_dir / "currencyData.json").read_text(encoding="utf-8")
    )
    currency_regions = _nested(currency_data_payload, "supplemental", "currencyData", "region")
    for territory, entries in sorted(currency_regions.items()):
        if not isinstance(entries, list):
            continue
        for index, properties in enumerate(entries):
            if not isinstance(properties, dict):
                continue
            currency = str(properties.get("_iso4217", "")).strip()
            if not currency:
                continue
            subject = f"cldr-territory-currency:{territory}:{currency}:{index}"
            fields = {
                "territory_code": territory,
                "currency_code": currency,
                "valid_from": properties.get("_from", ""),
                "valid_to": properties.get("_to", ""),
                "tender": properties.get("_tender", "true"),
            }
            for predicate, value in fields.items():
                item = fact(
                    source,
                    retrieved_at,
                    subject,
                    predicate,
                    value,
                    aliases=(f"{territory} {currency}",),
                )
                if item:
                    yield item


def parse_nist(
    raw_dir: Path, source: dict[str, Any], retrieved_at: str
) -> Iterator[FactInput]:
    path = raw_dir / "allascii.txt"
    for line in path.read_text(encoding="utf-8").splitlines():
        if len(line) < 80 or line.startswith("-") or "Quantity" in line:
            continue
        name = line[:60].strip()
        value = line[60:85].strip()
        uncertainty = line[85:110].strip()
        unit = line[110:].strip()
        if not name or not value:
            continue
        subject = f"nist-constant:{normalize_lookup_text(name).replace(' ', '-')}:{name}"
        for predicate, obj in (
            ("value", value),
            ("standard_uncertainty", uncertainty),
            ("unit", unit),
        ):
            item = fact(source, retrieved_at, subject, predicate, obj, aliases=(name,))
            if item:
                yield item


def discover_itis_database(archive: Path, extraction_dir: Path) -> Path:
    extraction_dir.mkdir(parents=True, exist_ok=True)
    existing = tuple(extraction_dir.rglob("*.sqlite")) + tuple(extraction_dir.rglob("*.db"))
    if existing:
        return existing[0]
    with zipfile.ZipFile(archive) as bundle:
        candidates = [
            name for name in bundle.namelist() if name.lower().endswith((".sqlite", ".db"))
        ]
        if not candidates:
            raise ValueError("ITIS archive contains no SQLite database")
        bundle.extract(candidates[0], extraction_dir)
        return extraction_dir / candidates[0]


def parse_itis(
    raw_dir: Path,
    source: dict[str, Any],
    retrieved_at: str,
    maximum: int,
) -> Iterator[FactInput]:
    database = discover_itis_database(raw_dir / "itisSqlite.zip", raw_dir / "itis-extracted")
    connection = sqlite3.connect(f"file:{database.resolve()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if "taxonomic_units" not in tables:
        raise ValueError("ITIS database missing taxonomic_units")
    columns = {
        row[1] for row in connection.execute("PRAGMA table_info(taxonomic_units)").fetchall()
    }
    required = {"tsn", "unit_name1", "rank_id", "parent_tsn", "name_usage", "kingdom_id"}
    if not required.issubset(columns):
        raise ValueError(f"ITIS taxonomic_units missing columns: {sorted(required - columns)}")
    rank_names: dict[tuple[object, object], str] = {}
    if "taxon_unit_types" in tables:
        rank_columns = {
            row[1] for row in connection.execute("PRAGMA table_info(taxon_unit_types)").fetchall()
        }
        if {"kingdom_id", "rank_id", "rank_name"}.issubset(rank_columns):
            rank_names = {
                (row[0], row[1]): row[2]
                for row in connection.execute(
                    "SELECT kingdom_id, rank_id, rank_name FROM taxon_unit_types"
                )
            }
    query = """
        SELECT tsn, unit_name1, unit_name2, unit_name3, rank_id, parent_tsn,
               name_usage, kingdom_id
        FROM taxonomic_units
        WHERE name_usage IN ('valid', 'accepted')
          AND unit_name1 IS NOT NULL
        ORDER BY tsn
        LIMIT ?
    """
    rows = connection.execute(query, (maximum,)).fetchall()
    names = {
        str(row["tsn"]): " ".join(
            str(row[key]).strip()
            for key in ("unit_name1", "unit_name2", "unit_name3")
            if row[key] is not None and str(row[key]).strip()
        )
        for row in rows
    }
    for row in rows:
        tsn = str(row["tsn"])
        name = names[tsn]
        subject = f"itis-taxon:{tsn}:{name}"
        fields = {
            "scientific_name": name,
            "taxonomic_rank": rank_names.get(
                (row["kingdom_id"], row["rank_id"]), str(row["rank_id"])
            ),
            "usage_status": row["name_usage"],
            "parent_tsn": row["parent_tsn"],
            "parent_scientific_name": names.get(str(row["parent_tsn"]), ""),
        }
        for predicate, value in fields.items():
            item = fact(source, retrieved_at, subject, predicate, value, aliases=(name, tsn))
            if item:
                yield item
    connection.close()


def parse_wikidata(
    raw_dir: Path, source: dict[str, Any], retrieved_at: str
) -> Iterator[FactInput]:
    payload = json.loads((raw_dir / "wikidata-elements.json").read_text(encoding="utf-8"))
    bindings = payload.get("results", {}).get("bindings", [])
    for row in bindings:
        if not isinstance(row, dict):
            continue
        item_url = str(row.get("item", {}).get("value", ""))
        qid = item_url.rsplit("/", 1)[-1]
        label = str(row.get("itemLabel", {}).get("value", qid))
        if not qid.startswith("Q") or not label:
            continue
        subject = f"wikidata-element:{qid}:{label}"
        fields = {
            "chemical_symbol": row.get("symbol", {}).get("value", ""),
            "atomic_number": row.get("atomicNumber", {}).get("value", ""),
            "atomic_mass": row.get("mass", {}).get("value", ""),
            "melting_point": row.get("meltingPoint", {}).get("value", ""),
            "boiling_point": row.get("boilingPoint", {}).get("value", ""),
            "density": row.get("density", {}).get("value", ""),
        }
        for predicate, value in fields.items():
            item = fact(
                source,
                retrieved_at,
                subject,
                predicate,
                value,
                aliases=(label, fields["chemical_symbol"]),
                source_url=item_url,
            )
            if item:
                yield item

    math_payload = json.loads((raw_dir / "wikidata-math.json").read_text(encoding="utf-8"))
    for row in math_payload.get("results", {}).get("bindings", []):
        item_url = str(row.get("item", {}).get("value", ""))
        qid = item_url.rsplit("/", 1)[-1]
        label = str(row.get("itemLabel", {}).get("value", qid))
        description = str(row.get("description", {}).get("value", ""))
        if not qid.startswith("Q") or not label:
            continue
        subject = f"wikidata-math:{qid}:{label}"
        for predicate, value in (("english_name", label), ("description", description)):
            item = fact(
                source,
                retrieved_at,
                subject,
                predicate,
                value,
                aliases=(label,),
                domain="mathematics_and_statistics",
                source_url=item_url,
            )
            if item:
                yield item

    institution_payload = json.loads(
        (raw_dir / "wikidata-institutions.json").read_text(encoding="utf-8")
    )
    for row in institution_payload.get("results", {}).get("bindings", []):
        item_url = str(row.get("item", {}).get("value", ""))
        qid = item_url.rsplit("/", 1)[-1]
        label = str(row.get("itemLabel", {}).get("value", qid))
        if not qid.startswith("Q") or not label:
            continue
        subject = f"wikidata-institution:{qid}:{label}"
        fields = {
            "english_name": label,
            "country": row.get("countryLabel", {}).get("value", ""),
            "inception": row.get("inception", {}).get("value", ""),
        }
        for predicate, value in fields.items():
            item = fact(
                source,
                retrieved_at,
                subject,
                predicate,
                value,
                aliases=(label,),
                domain="history_and_major_institutions",
                source_url=item_url,
            )
            if item:
                yield item


_QUDT_LITERAL_PROPERTIES = {
    "rdfs:label": "english_name",
    "qudt:symbol": "symbol",
    "qudt:ucumCode": "ucum_code",
    "qudt:conversionMultiplier": "conversion_multiplier",
    "qudt:conversionOffset": "conversion_offset",
}


def parse_qudt(
    raw_dir: Path, source: dict[str, Any], retrieved_at: str
) -> Iterator[FactInput]:
    text = (raw_dir / "qudt-unit.ttl").read_text(encoding="utf-8")
    blocks = re.split(r"(?m)^(?=unit:[^\s]+\s)", text)
    literal_pattern = re.compile(
        r'(?m)^\s*(rdfs:label|qudt:symbol|qudt:ucumCode|qudt:conversionMultiplier|qudt:conversionOffset)\s+(.+?)(?:\s*[;.]\s*)$'
    )
    for block in blocks:
        header = re.match(r"unit:([^\s]+)", block)
        if not header:
            continue
        unit_id = header.group(1)
        values: dict[str, str] = {}
        for property_name, raw_value in literal_pattern.findall(block):
            if property_name in values:
                continue
            value_match = re.search(r'"((?:[^"\\]|\\.)*)"(?:@[a-z-]+|\^\^\S+)?', raw_value)
            if value_match:
                values[property_name] = bytes(
                    value_match.group(1), "utf-8"
                ).decode("unicode_escape")
            else:
                numeric = raw_value.strip().split()[0].rstrip(";.")
                if re.fullmatch(r"[-+0-9.eE]+", numeric):
                    values[property_name] = numeric
        label = values.get("rdfs:label", unit_id.replace("-", " "))
        subject = f"qudt-unit:{unit_id}:{label}"
        for property_name, predicate in _QUDT_LITERAL_PROPERTIES.items():
            item = fact(
                source,
                retrieved_at,
                subject,
                predicate,
                values.get(property_name, ""),
                aliases=(label, unit_id, values.get("qudt:symbol", "")),
            )
            if item:
                yield item


def create_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        PRAGMA journal_mode = DELETE;
        PRAGMA synchronous = FULL;
        CREATE TABLE source_manifest (
            source_name TEXT PRIMARY KEY,
            version TEXT NOT NULL,
            license TEXT NOT NULL,
            license_url TEXT NOT NULL,
            retrieval_method TEXT NOT NULL,
            redistribution_status TEXT NOT NULL,
            asset_hashes_json TEXT NOT NULL
        );
        CREATE TABLE facts (
            fact_id INTEGER PRIMARY KEY,
            canonical_subject TEXT NOT NULL,
            predicate TEXT NOT NULL,
            canonical_object TEXT NOT NULL,
            domain TEXT NOT NULL,
            valid_from TEXT,
            valid_to TEXT,
            source_name TEXT NOT NULL REFERENCES source_manifest(source_name),
            source_url TEXT NOT NULL,
            license TEXT NOT NULL,
            retrieved_at TEXT NOT NULL,
            confidence REAL NOT NULL CHECK(confidence >= 0 AND confidence <= 1),
            version TEXT NOT NULL,
            UNIQUE(canonical_subject, predicate, canonical_object, valid_from, valid_to, source_name)
        );
        CREATE TABLE entity_names (
            canonical_subject TEXT NOT NULL,
            display_name TEXT NOT NULL,
            normalized_name TEXT NOT NULL,
            is_alias INTEGER NOT NULL CHECK(is_alias IN (0, 1)),
            source_name TEXT NOT NULL,
            UNIQUE(canonical_subject, normalized_name, source_name)
        );
        CREATE INDEX idx_facts_subject_predicate ON facts(canonical_subject, predicate);
        CREATE INDEX idx_facts_domain ON facts(domain);
        CREATE INDEX idx_entity_names_normalized ON entity_names(normalized_name);
        CREATE VIRTUAL TABLE facts_fts USING fts5(
            canonical_subject,
            predicate,
            canonical_object,
            content='facts',
            content_rowid='fact_id'
        );
        """
    )


def subject_display_name(subject: str) -> str:
    return subject.rsplit(":", 1)[-1]


def normalized_facts(records: Iterable[FactInput], stats: BuildStats) -> list[FactInput]:
    unique: dict[tuple[str, str, str, str | None, str | None, str], FactInput] = {}
    objects: dict[tuple[str, str], set[str]] = defaultdict(set)
    for record in records:
        if (
            not record.canonical_subject
            or not record.predicate
            or not record.canonical_object
            or not record.source_name
            or not record.source_url
            or not record.license
        ):
            stats.malformed += 1
            continue
        key = (
            record.canonical_subject,
            record.predicate,
            record.canonical_object,
            record.valid_from,
            record.valid_to,
            record.source_name,
        )
        if key in unique:
            stats.duplicates += 1
            continue
        unique[key] = record
        objects[(record.canonical_subject, record.predicate)].add(record.canonical_object)

    conflicting = {key for key, values in objects.items() if len(values) > 1}
    output = [
        record
        for record in unique.values()
        if (record.canonical_subject, record.predicate) not in conflicting
    ]
    stats.contradictions = sum(
        1
        for record in unique.values()
        if (record.canonical_subject, record.predicate) in conflicting
    )
    output.sort(
        key=lambda row: (
            row.domain,
            row.canonical_subject,
            row.predicate,
            row.canonical_object,
            row.source_name,
        )
    )
    return output


def build_database(
    output: Path,
    records: list[FactInput],
    sources: dict[str, dict[str, Any]],
    hashes: dict[str, dict[str, str]],
    stats: BuildStats,
) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    temporary.unlink(missing_ok=True)
    connection = sqlite3.connect(temporary)
    create_schema(connection)
    for name, source in sorted(sources.items()):
        connection.execute(
            "INSERT INTO source_manifest VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                name,
                source["version"],
                source["license"],
                source["license_url"],
                source.get("retrieval_method", ""),
                source.get("redistribution_status", ""),
                json.dumps(hashes.get(name, {}), sort_keys=True),
            ),
        )
    entity_rows: set[tuple[str, str, str, int, str]] = set()
    for record in records:
        cursor = connection.execute(
            """
            INSERT INTO facts (
                canonical_subject, predicate, canonical_object, domain, valid_from,
                valid_to, source_name, source_url, license, retrieved_at, confidence, version
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record.canonical_subject,
                record.predicate,
                record.canonical_object,
                record.domain,
                record.valid_from,
                record.valid_to,
                record.source_name,
                record.source_url,
                record.license,
                record.retrieved_at,
                record.confidence,
                record.version,
            ),
        )
        connection.execute(
            "INSERT INTO facts_fts(rowid, canonical_subject, predicate, canonical_object) VALUES (?, ?, ?, ?)",
            (
                cursor.lastrowid,
                record.canonical_subject,
                record.predicate,
                record.canonical_object,
            ),
        )
        canonical_name = subject_display_name(record.canonical_subject)
        names = ((canonical_name, 0), *((alias, 1) for alias in record.aliases))
        for display_name, is_alias in names:
            normalized_name = normalize_lookup_text(display_name)
            if normalized_name:
                entity_rows.add(
                    (
                        record.canonical_subject,
                        display_name,
                        normalized_name,
                        is_alias,
                        record.source_name,
                    )
                )
    connection.executemany("INSERT OR IGNORE INTO entity_names VALUES (?, ?, ?, ?, ?)", entity_rows)
    stats.aliases = sum(row[3] for row in entity_rows)
    stats.emitted = len(records)
    connection.commit()
    integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
    if integrity != "ok":
        raise ValueError(f"SQLite integrity check failed: {integrity}")
    connection.execute("VACUUM")
    connection.close()
    temporary.replace(output)


def verify_database(path: Path) -> dict[str, Any]:
    connection = sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True)
    integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
    counts = {
        "canonical_facts": connection.execute("SELECT COUNT(*) FROM facts").fetchone()[0],
        "aliases": connection.execute(
            "SELECT COUNT(*) FROM entity_names WHERE is_alias = 1"
        ).fetchone()[0],
        "entities": connection.execute(
            "SELECT COUNT(DISTINCT canonical_subject) FROM facts"
        ).fetchone()[0],
        "predicates": connection.execute("SELECT COUNT(DISTINCT predicate) FROM facts").fetchone()[0],
        "source_datasets": connection.execute("SELECT COUNT(*) FROM source_manifest").fetchone()[0],
        "index_rows": connection.execute("SELECT COUNT(*) FROM facts_fts").fetchone()[0],
    }
    domains = dict(
        connection.execute("SELECT domain, COUNT(*) FROM facts GROUP BY domain ORDER BY domain")
    )
    duplicate_count = connection.execute(
        """
        SELECT COUNT(*) FROM (
          SELECT canonical_subject, predicate, canonical_object, valid_from, valid_to, source_name,
                 COUNT(*) AS n
          FROM facts GROUP BY 1,2,3,4,5,6 HAVING n > 1
        )
        """
    ).fetchone()[0]
    malformed_count = connection.execute(
        """
        SELECT COUNT(*) FROM facts
        WHERE trim(canonical_subject) = '' OR trim(predicate) = ''
           OR trim(canonical_object) = '' OR trim(source_name) = ''
           OR trim(source_url) = '' OR trim(license) = ''
        """
    ).fetchone()[0]
    contradiction_count = connection.execute(
        """
        SELECT COUNT(*) FROM (
          SELECT canonical_subject, predicate, COUNT(DISTINCT canonical_object) AS n
          FROM facts GROUP BY 1,2 HAVING n > 1
        )
        """
    ).fetchone()[0]
    connection.close()
    return {
        **counts,
        "domain_counts": domains,
        "duplicate_records": duplicate_count,
        "malformed_records": malformed_count,
        "contradictory_subject_predicates": contradiction_count,
        "integrity_check": integrity,
        "minimum_fact_gate": counts["canonical_facts"] >= MIN_CANONICAL_FACTS,
        "minimum_source_gate": counts["source_datasets"] >= MIN_SOURCE_DATASETS,
    }


def main() -> int:
    args = parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    sources = source_map(manifest)
    args.raw_dir.mkdir(parents=True, exist_ok=True)
    retrieved_at = datetime.now(UTC).replace(microsecond=0).isoformat()
    if args.download:
        for source in sources.values():
            if source["name"] == "Wikidata":
                fetch_wikidata(args.raw_dir / "wikidata-elements.json", WIKIDATA_ELEMENT_QUERY)
                fetch_wikidata(args.raw_dir / "wikidata-math.json", WIKIDATA_MATH_QUERY)
                fetch_wikidata(
                    args.raw_dir / "wikidata-institutions.json", WIKIDATA_INSTITUTION_QUERY
                )
                continue
            for url in source["assets"]:
                filename = (
                    "qudt-unit.ttl"
                    if source["name"] == "QUDT Units Vocabulary"
                    else asset_filename(str(url))
                )
                download(str(url), args.raw_dir / filename)

    required_files = {
        "cities15000.zip",
        "countryInfo.txt",
        "service-names-port-numbers.csv",
        "languages.json",
        "territories.json",
        "currencies.json",
        "territoryInfo.json",
        "currencyData.json",
        "itisSqlite.zip",
        "allascii.txt",
        "wikidata-elements.json",
        "wikidata-math.json",
        "wikidata-institutions.json",
        "qudt-unit.ttl",
    }
    missing = sorted(name for name in required_files if not (args.raw_dir / name).is_file())
    if missing:
        raise FileNotFoundError("missing raw assets; run with --download: " + ", ".join(missing))

    hashes: dict[str, dict[str, str]] = defaultdict(dict)
    for source in sources.values():
        if source["name"] == "Wikidata":
            for filename in (
                "wikidata-elements.json",
                "wikidata-math.json",
                "wikidata-institutions.json",
            ):
                hashes[source["name"]][filename] = sha256(args.raw_dir / filename)
            continue
        for url in source["assets"]:
            filename = "qudt-unit.ttl" if source["name"] == "QUDT Units Vocabulary" else asset_filename(str(url))
            hashes[source["name"]][filename] = sha256(args.raw_dir / filename)

    records: list[FactInput] = []
    records.extend(
        parse_geonames(
            args.raw_dir, sources["GeoNames"], retrieved_at, args.max_geonames_cities
        )
    )
    records.extend(
        parse_iana(
            args.raw_dir,
            sources["IANA Service Name and Transport Protocol Port Number Registry"],
            retrieved_at,
            args.max_iana_services,
        )
    )
    records.extend(parse_cldr(args.raw_dir, sources["Unicode CLDR"], retrieved_at))
    records.extend(
        parse_itis(
            args.raw_dir,
            sources["Integrated Taxonomic Information System"],
            retrieved_at,
            args.max_itis_taxa,
        )
    )
    records.extend(
        parse_nist(
            args.raw_dir, sources["NIST CODATA Fundamental Physical Constants"], retrieved_at
        )
    )
    records.extend(parse_wikidata(args.raw_dir, sources["Wikidata"], retrieved_at))
    records.extend(
        parse_qudt(args.raw_dir, sources["QUDT Units Vocabulary"], retrieved_at)
    )

    stats = BuildStats()
    accepted = normalized_facts(records, stats)
    build_database(args.output, accepted, sources, dict(hashes), stats)
    verification = verify_database(args.output)
    report = {
        "schema_version": 1,
        "built_at": retrieved_at,
        "database_path": str(args.output.relative_to(ROOT)),
        "database_sha256": sha256(args.output),
        "database_bytes": args.output.stat().st_size,
        "source_asset_hashes": hashes,
        "build_stats": asdict(stats),
        "verification": verification,
        "wikidata_query_sha256": {
            "elements": hashlib.sha256(WIKIDATA_ELEMENT_QUERY.encode("utf-8")).hexdigest(),
            "math": hashlib.sha256(WIKIDATA_MATH_QUERY.encode("utf-8")).hexdigest(),
            "institutions": hashlib.sha256(
                WIKIDATA_INSTITUTION_QUERY.encode("utf-8")
            ).hexdigest(),
        },
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    if args.verify and (
        verification["integrity_check"] != "ok"
        or not verification["minimum_fact_gate"]
        or not verification["minimum_source_gate"]
        or verification["duplicate_records"]
        or verification["malformed_records"]
        or verification["contradictory_subject_predicates"]
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
