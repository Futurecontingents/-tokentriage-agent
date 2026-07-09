from __future__ import annotations

import json
from pathlib import Path

from tokentriage.eval.run_eval import main as eval_main
from tokentriage.io_contract import load_tasks, write_results
from tokentriage.schemas import Result


def test_public_output_still_uses_only_task_id_and_answer(tmp_path):
    path = tmp_path / "results.json"

    write_results(
        path,
        [Result(id="t1", answer="ok", route="deterministic_test", confidence=1.0, metadata={"debug": True})],
        include_debug=False,
    )

    assert json.loads(path.read_text(encoding="utf-8")) == [{"task_id": "t1", "answer": "ok"}]


def test_eval_outputs_are_written_only_when_requested(tmp_path, monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.delenv("ALLOWED_MODELS", raising=False)
    monkeypatch.delenv("FIREWORKS_MODEL", raising=False)
    input_path = tmp_path / "tasks.json"
    input_path.write_text('[{"task_id": "m1", "prompt": "What is 2 + 2?", "expected": "4"}]', encoding="utf-8")
    metrics_path = tmp_path / "metrics.json"
    decisions_path = tmp_path / "decisions.jsonl"
    failures_path = tmp_path / "failures.json"
    calibration_path = tmp_path / "calibration.json"

    assert eval_main(["--input", str(input_path), "--mode", "local_only"]) == 0
    assert not metrics_path.exists()
    assert not decisions_path.exists()

    assert (
        eval_main(
            [
                "--input",
                str(input_path),
                "--mode",
                "local_only",
                "--metrics-output",
                str(metrics_path),
                "--decision-log-output",
                str(decisions_path),
                "--failure-report-output",
                str(failures_path),
                "--calibration-output",
                str(calibration_path),
            ]
        )
        == 0
    )

    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    decision = json.loads(decisions_path.read_text(encoding="utf-8"))
    assert metrics["total_tasks"] == 1
    assert metrics["routes_breakdown"] == {"deterministic": 1}
    assert decision["task_id"] == "m1"
    assert decision["used_remote"] is False
    assert json.loads(failures_path.read_text(encoding="utf-8"))["incorrect_task_ids"] == []
    assert "per_task_type_accuracy" in json.loads(calibration_path.read_text(encoding="utf-8"))


def test_eval_remote_all_dry_run_metrics_have_zero_remote_tokens(tmp_path, monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.delenv("ALLOWED_MODELS", raising=False)
    monkeypatch.delenv("FIREWORKS_MODEL", raising=False)
    input_path = tmp_path / "tasks.json"
    input_path.write_text('[{"task_id": "q1", "prompt": "Who wrote Emma?", "expected": "Jane Austen"}]', encoding="utf-8")
    metrics_path = tmp_path / "remote_metrics.json"
    decisions_path = tmp_path / "remote_decisions.jsonl"

    assert (
        eval_main(
            [
                "--input",
                str(input_path),
                "--mode",
                "remote_all",
                "--metrics-output",
                str(metrics_path),
                "--decision-log-output",
                str(decisions_path),
            ]
        )
        == 0
    )

    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    decision = json.loads(decisions_path.read_text(encoding="utf-8"))
    assert metrics["controlled_unavailable_count"] == 1
    assert metrics["remote_total_tokens"] == 0
    assert metrics["estimated_input_tokens"] > 0
    assert decision["route"] == "remote_unavailable"


def test_extended_fixture_writes_calibration_reports_without_public_output_pollution(tmp_path, monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.delenv("ALLOWED_MODELS", raising=False)
    monkeypatch.delenv("FIREWORKS_MODEL", raising=False)
    metrics_path = tmp_path / "metrics.json"
    decisions_path = tmp_path / "decisions.jsonl"
    failures_path = tmp_path / "failures.json"
    calibration_path = tmp_path / "calibration.json"

    assert (
        eval_main(
            [
                "--input",
                "examples/tasks_extended.json",
                "--mode",
                "local_only",
                "--metrics-output",
                str(metrics_path),
                "--decision-log-output",
                str(decisions_path),
                "--failure-report-output",
                str(failures_path),
                "--calibration-output",
                str(calibration_path),
            ]
        )
        == 0
    )

    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    calibration = json.loads(calibration_path.read_text(encoding="utf-8"))
    first_decision = json.loads(decisions_path.read_text(encoding="utf-8").splitlines()[0])
    failures = json.loads(failures_path.read_text(encoding="utf-8"))

    assert metrics["total_tasks"] == 46
    assert metrics["remote_calls"] == 0
    assert metrics["accuracy"] >= 0.95
    assert "math" in calibration["per_task_type_accuracy"]
    assert "unknown" in calibration["suggested_next_actions"]
    assert "route" in first_decision
    assert "solver" in first_decision
    assert "reason" in first_decision
    assert failures["incorrect_task_ids"] == ["ext-mixed-004"]


def test_hidden_style_fixture_covers_required_categories():
    tasks = load_tasks(Path("examples/tasks_hidden_style.json"))
    expected = json.loads(Path("examples/expected_hidden_style.json").read_text(encoding="utf-8"))
    categories = {task.task_type for task in tasks}

    assert len(tasks) >= 32
    assert len(expected) == len(tasks)
    assert {
        "factual_qa",
        "math",
        "sentiment",
        "summarization",
        "ner",
        "code_debug",
        "code_generation",
        "logic",
        "unknown",
    }.issubset(categories)
