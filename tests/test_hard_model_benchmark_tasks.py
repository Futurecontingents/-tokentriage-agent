from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

BASE = Path("benchmarks/hard_model_benchmark_tasks.json")
SUBSET_16 = Path("benchmarks/hard_model_benchmark_tasks_16.json")
SUBSET_32 = Path("benchmarks/hard_model_benchmark_tasks_32.json")
EXPECTED_CATEGORIES = (
    "multi_step_word_problem",
    "logic_puzzle",
    "code_generation",
    "code_debugging",
    "summarization_constraints",
    "structured_ner",
    "formatting_json",
    "unknown_mixed",
)


def test_hard_benchmark_fixture_has_eight_categories():
    payload = json.loads(BASE.read_text(encoding="utf-8"))

    assert len(payload) == 80
    assert {row["category"] for row in payload} == set(EXPECTED_CATEGORIES)
    counts = Counter(row["category"] for row in payload)
    assert all(counts[category] == 10 for category in EXPECTED_CATEGORIES)


def test_hard_benchmark_subsets_match_base_prefix():
    base = json.loads(BASE.read_text(encoding="utf-8"))
    subset_16 = json.loads(SUBSET_16.read_text(encoding="utf-8"))
    subset_32 = json.loads(SUBSET_32.read_text(encoding="utf-8"))

    assert subset_16 == base[:16]
    assert subset_32 == base[:32]
    assert Counter(row["category"] for row in subset_16) == Counter(
        {category: 2 for category in EXPECTED_CATEGORIES}
    )
    assert Counter(row["category"] for row in subset_32) == Counter(
        {category: 4 for category in EXPECTED_CATEGORIES}
    )
