from __future__ import annotations

import json

import scripts.benchmark_model_strategies as benchmark
from scripts.benchmark_model_strategies import (
    aggregate_records,
    recommendation,
    select_answer,
    task_category,
    task_validator,
)
from tokentriage.schemas import CandidateAnswer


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


def test_eval_style_task_fields_are_supported():
    raw = {
        "task_id": "hidden-math-001",
        "task_type": "math",
        "prompt": "What is 2+2?",
        "expected_answer": "4",
    }

    assert task_category(raw) == "math"
    assert task_validator(raw) == {"type": "exact_string_normalized", "expected": "4"}


def test_aggregate_records_computes_rates_and_recommendation():
    records = [
        {
            "category": "math",
            "validator_passed": True,
            "selected_answer": "4",
            "latency_seconds": 1.0,
            "timeout": False,
            "disagreement": False,
            "raw_continuation_artifact": False,
            "selected_continuation_artifact": False,
            "validator_type": "numeric_exact",
        },
        {
            "category": "math",
            "validator_passed": False,
            "selected_answer": "",
            "latency_seconds": 3.0,
            "timeout": True,
            "disagreement": False,
            "raw_continuation_artifact": False,
            "selected_continuation_artifact": False,
            "validator_type": "numeric_exact",
        },
        {
            "category": "logic",
            "validator_passed": True,
            "selected_answer": "yes",
            "latency_seconds": 2.0,
            "timeout": False,
            "disagreement": True,
            "raw_continuation_artifact": False,
            "selected_continuation_artifact": False,
            "validator_type": "label_exact",
        },
    ]

    aggregate = aggregate_records(records)

    assert aggregate["total_tasks"] == 3
    assert aggregate["total_accuracy"] == 2 / 3
    assert aggregate["valid_output_rate"] == 2 / 3
    assert aggregate["accuracy_by_category"]["math"]["accuracy"] == 0.5
    assert aggregate["failures_by_category"] == {"math": 1}
    assert aggregate["recommendation"] == "too_slow"
    assert aggregate["hard_category_score"] == 2 / 3
    assert aggregate["format_failure_rate"] == 0.0
    assert aggregate["disagreement_rate"] == 1 / 3


def test_recommendation_labels_too_inaccurate():
    assert recommendation(0.2, 0.0, 1.0) == "too_inaccurate"


def test_recommendation_labels_format_unstable():
    assert (
        recommendation(0.9, 0.0, 1.0, format_failure_rate=0.2, disagreement_rate=0.1)
        == "format_unstable"
    )


def test_main_limit_writes_only_first_n_tasks(tmp_path, monkeypatch):
    tasks_path = tmp_path / "tasks.json"
    output_path = tmp_path / "output.json"
    tasks_path.write_text(
        json.dumps(
            [
                {
                    "task_id": "t1",
                    "prompt": "one",
                    "category": "math",
                    "validator": {"type": "exact_string_normalized", "expected": "x"},
                },
                {
                    "task_id": "t2",
                    "prompt": "two",
                    "category": "math",
                    "validator": {"type": "exact_string_normalized", "expected": "x"},
                },
                {
                    "task_id": "t3",
                    "prompt": "three",
                    "category": "logic",
                    "validator": {"type": "exact_string_normalized", "expected": "x"},
                },
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        benchmark,
        "solve_deterministic",
        lambda task: CandidateAnswer(answer="x", confidence=1.0, source="fake", rationale=""),
    )

    exit_code = benchmark.main(
        [
            "--tasks",
            str(tasks_path),
            "--strategy",
            "deterministic_only",
            "--limit",
            "2",
            "--output",
            str(output_path),
        ]
    )

    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert [row["task_id"] for row in payload["tasks"]] == ["t1", "t2"]
    assert payload["aggregate"]["total_tasks"] == 2
    assert payload["aggregate"]["total_accuracy"] == 1.0


def test_progress_output_uses_mocked_solver(tmp_path, monkeypatch, capsys):
    tasks_path = tmp_path / "tasks.json"
    output_path = tmp_path / "output.json"
    tasks_path.write_text(
        json.dumps(
            [
                {
                    "task_id": "arith_001",
                    "prompt": "Add 1 and 1.",
                    "category": "arithmetic",
                    "validator": {"type": "exact_string_normalized", "expected": "2"},
                },
                {
                    "task_id": "arith_002",
                    "prompt": "Add 2 and 2.",
                    "category": "arithmetic",
                    "validator": {"type": "exact_string_normalized", "expected": "4"},
                },
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    class FakeSolver:
        instances: list[FakeSolver] = []

        def __init__(self, config):
            self.config = config
            self.last_error = ""
            self.load_calls = 0
            self.solve_calls = 0
            self._loaded = object()
            FakeSolver.instances.append(self)

        def load_model(self):
            self.load_calls += 1
            return self._loaded

        def solve(self, task):
            self.solve_calls += 1
            if task.id == "arith_001":
                return CandidateAnswer(answer="2", confidence=1.0, source="fake", rationale="")
            self.last_error = "local_gguf_timeout"
            return None

    monkeypatch.setattr(benchmark, "LocalGGUFSolver", FakeSolver)

    exit_code = benchmark.main(
        [
            "--tasks",
            str(tasks_path),
            "--strategy",
            "generic_one_shot",
            "--output",
            str(output_path),
            "--verbose",
            "--progress-every",
            "1",
        ]
    )

    captured = capsys.readouterr()
    payload = json.loads(output_path.read_text(encoding="utf-8"))

    assert exit_code == 0
    assert payload["aggregate"]["total_tasks"] == 2
    assert payload["tasks"][1]["timeout"] is True
    assert "[0/2] loading model path=" in captured.err
    assert "[0/2] model loaded path=" in captured.err
    assert "before first generation" in captured.err
    assert "[1/2] category=arithmetic task_id=arith_001 strategy=generic_one_shot" in captured.err
    assert "PASS latency=" in captured.err
    assert "FAIL latency=" in captured.err
    assert "timeout=True" in captured.err
