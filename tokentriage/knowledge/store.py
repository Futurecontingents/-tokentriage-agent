from __future__ import annotations

import re
import sqlite3
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path


def normalize_lookup_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value).casefold()
    normalized = re.sub(r"[^\w\s-]", " ", normalized, flags=re.UNICODE)
    return re.sub(r"[\s_-]+", " ", normalized).strip()


@dataclass(frozen=True, slots=True)
class Fact:
    fact_id: int
    canonical_subject: str
    predicate: str
    canonical_object: str
    domain: str
    source_name: str
    source_url: str
    license: str
    confidence: float
    version: str
    valid_from: str | None = None
    valid_to: str | None = None


@dataclass(frozen=True, slots=True)
class LookupResult:
    accepted: bool
    facts: tuple[Fact, ...]
    matched_subjects: tuple[str, ...]
    reason: str


class KnowledgeStore:
    """Read-only exact/alias factual lookup with contradiction-aware abstention."""

    def __init__(self, path: Path) -> None:
        if not path.is_file():
            raise FileNotFoundError(path)
        uri = f"file:{path.resolve()}?mode=ro"
        self._connection = sqlite3.connect(uri, uri=True, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA query_only = ON")

    def close(self) -> None:
        self._connection.close()

    def __enter__(self) -> KnowledgeStore:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def lookup(self, subject: str, predicate: str) -> LookupResult:
        subject_key = normalize_lookup_text(subject)
        predicate_key = normalize_lookup_text(predicate).replace(" ", "_")
        if not subject_key or not predicate_key:
            return LookupResult(False, (), (), "empty_query")

        subjects = tuple(
            row["canonical_subject"]
            for row in self._connection.execute(
                """
                SELECT canonical_subject FROM entity_names
                WHERE normalized_name = ?
                ORDER BY canonical_subject
                """,
                (subject_key,),
            )
        )
        subjects = tuple(dict.fromkeys(subjects))
        if not subjects:
            return LookupResult(False, (), (), "subject_not_found")
        if len(subjects) != 1:
            return LookupResult(False, (), subjects, "ambiguous_subject")

        rows = self._connection.execute(
            """
            SELECT fact_id, canonical_subject, predicate, canonical_object, domain,
                   source_name, source_url, license, confidence, version,
                   valid_from, valid_to
            FROM facts
            WHERE canonical_subject = ? AND predicate = ?
            ORDER BY canonical_object, source_name
            """,
            (subjects[0], predicate_key),
        ).fetchall()
        facts = tuple(Fact(**dict(row)) for row in rows)
        if not facts:
            return LookupResult(False, (), subjects, "predicate_not_found")

        objects = {fact.canonical_object for fact in facts}
        if len(objects) != 1:
            return LookupResult(False, facts, subjects, "conflicting_objects")
        if any(fact.confidence < 0.99 for fact in facts):
            return LookupResult(False, facts, subjects, "source_confidence_below_gate")
        return LookupResult(True, facts, subjects, "unique_exact_match")

    def iter_facts(self) -> Iterator[Fact]:
        rows = self._connection.execute(
            """
            SELECT fact_id, canonical_subject, predicate, canonical_object, domain,
                   source_name, source_url, license, confidence, version,
                   valid_from, valid_to
            FROM facts ORDER BY fact_id
            """
        )
        for row in rows:
            yield Fact(**dict(row))

    def counts(self) -> dict[str, int]:
        connection = self._connection
        return {
            "canonical_facts": int(connection.execute("SELECT COUNT(*) FROM facts").fetchone()[0]),
            "aliases": int(
                connection.execute("SELECT COUNT(*) FROM entity_names WHERE is_alias = 1").fetchone()[0]
            ),
            "entities": int(
                connection.execute("SELECT COUNT(DISTINCT canonical_subject) FROM facts").fetchone()[0]
            ),
            "predicates": int(
                connection.execute("SELECT COUNT(DISTINCT predicate) FROM facts").fetchone()[0]
            ),
            "source_datasets": int(
                connection.execute("SELECT COUNT(*) FROM source_manifest").fetchone()[0]
            ),
            "index_rows": int(connection.execute("SELECT COUNT(*) FROM facts_fts").fetchone()[0]),
        }
