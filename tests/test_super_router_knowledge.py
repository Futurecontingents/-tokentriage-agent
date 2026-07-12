from __future__ import annotations

import sqlite3
from pathlib import Path

from tokentriage.knowledge import KnowledgeStore

ROOT = Path(__file__).resolve().parents[1]


def test_committed_database_passes_hard_scale_and_integrity_gates() -> None:
    path = ROOT / "knowledge/normalized/super_router.sqlite"
    with KnowledgeStore(path) as store:
        counts = store.counts()
    assert counts["canonical_facts"] >= 25_000
    assert 50_000 <= counts["canonical_facts"] <= 100_000
    assert counts["source_datasets"] >= 5
    connection = sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True)
    assert connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    assert connection.execute(
        "SELECT COUNT(*) FROM facts WHERE trim(source_url) = '' OR trim(license) = ''"
    ).fetchone()[0] == 0
    connection.close()


def test_knowledge_lookup_accepts_only_unique_nonconflicting_entity() -> None:
    path = ROOT / "knowledge/normalized/super_router.sqlite"
    connection = sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True)
    row = connection.execute(
        """
        SELECT n.display_name, f.predicate, f.canonical_object
        FROM facts f JOIN entity_names n USING(canonical_subject)
        WHERE n.is_alias = 0
        GROUP BY n.normalized_name, f.predicate
        HAVING COUNT(DISTINCT f.canonical_subject) = 1
           AND COUNT(DISTINCT f.canonical_object) = 1
        LIMIT 1
        """
    ).fetchone()
    connection.close()
    assert row is not None
    with KnowledgeStore(path) as store:
        result = store.lookup(row[0], row[1])
    assert result.accepted
    assert result.facts[0].canonical_object == row[2]
