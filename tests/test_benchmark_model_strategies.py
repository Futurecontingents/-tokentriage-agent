from __future__ import annotations

from scripts.benchmark_model_strategies import aggregate_records, recommendation, select_answer


def test_select_answer_uses_majority_before_shortest():
    selected = select_answer(
        ["Paris", "paris", "Lyon"],
        {"type": "exact_string_normalized", "expected": "Paris"},
    )

    assert selected == "Paris"


def test_select_answer_uses_first_validator_passing_without_majority():
    selected = select_answer(
        ["wrong", "42", "forty two"],
        {"type": "numeric_exact", "expected": 42},
    )

    assert selected == "42"


def test_aggregate_records_computes_rates_and_recommendation():
    records = [
        {
            "category": "math",
            "validator_passed": True,
            "selected_answer": "4",
            "latency_seconds": 1.0,
            "timeout": False,
        },
        {
            "category": "math",
            "validator_passed": False,
            "selected_answer": "",
            "latency_seconds": 3.0,
            "timeout": True,
        },
        {
            "category": "logic",
            "validator_passed": True,
            "selected_answer": "yes",
            "latency_seconds": 2.0,
            "timeout": False,
        },
    ]

    aggregate = aggregate_records(records)

    assert aggregate["total_tasks"] == 3
    assert aggregate["total_accuracy"] == 2 / 3
    assert aggregate["valid_output_rate"] == 2 / 3
    assert aggregate["accuracy_by_category"]["math"]["accuracy"] == 0.5
    assert aggregate["failures_by_category"] == {"math": 1}
    assert aggregate["recommendation"] == "too_slow"


def test_recommendation_labels_too_inaccurate():
    assert recommendation(0.2, 0.0, 1.0) == "too_inaccurate"
