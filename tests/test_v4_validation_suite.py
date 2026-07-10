from __future__ import annotations

from collections import Counter

from scripts.generate_v4_validation_suite import build_suite


def test_v4_generated_splits_are_balanced_and_template_disjoint():
    development = build_suite(tuple(range(8)), split="development")
    holdout = build_suite(tuple(range(8, 12)), split="holdout")

    assert len(development) == 88
    assert len(holdout) == 44
    assert Counter(item["category"] for item in development) == {
        category: 8 for category in {item["category"] for item in development}
    }
    assert Counter(item["category"] for item in holdout) == {
        category: 4 for category in {item["category"] for item in holdout}
    }
    assert {item["task_id"] for item in development}.isdisjoint(
        {item["task_id"] for item in holdout}
    )
    assert {item["benchmark_meta"]["template_family"] for item in development}.isdisjoint(
        {item["benchmark_meta"]["template_family"] for item in holdout}
    )
