from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from scripts import benchmark_fireworks_models as benchmark


def experiment(**overrides: Any) -> benchmark.ExperimentConfig:
    values: dict[str, Any] = {
        "variant": "A4",
        "max_tokens_simple": 128,
        "max_tokens_default": 512,
        "max_tokens_reasoning": 1024,
        "max_tokens_code": 1024,
        "max_tokens_structured": 512,
        "max_tokens_summarization": 512,
        "prompt_style": "strict_final",
        "response_mode": "contract_native",
        "reasoning_mode": "none",
        "temperature": 0.0,
    }
    values.update(overrides)
    return benchmark.ExperimentConfig(**values)


class FakeProvider:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def chat_completion(self, **kwargs: Any) -> tuple[str, dict[str, Any], dict[str, Any]]:
        self.calls.append(kwargs)
        return (
            "4",
            {"prompt_tokens": 7, "completion_tokens": 3, "total_tokens": 10},
            {
                "finish_reason": "stop",
                "http_status": 200,
                "attempt_http_status_class": "2xx",
                "reasoning_content_present": True,
                "reasoning_content_length": 9,
                "raw_content_length": 1,
            },
        )


def test_real_benchmark_propagates_experiment_and_records_telemetry():
    provider = FakeProvider()
    payload, stopped = benchmark.run_real_benchmark(
        provider=provider,  # type: ignore[arg-type]
        tasks=[
            {
                "task_id": "math-1",
                "category": "arithmetic",
                "prompt": "What is 2 + 2?",
                "validator": {"type": "numeric_exact", "expected": 4},
            }
        ],
        models=["accounts/fireworks/models/kimi-k2p6"],
        budget=benchmark.Budget(1, 2000, 1.0),
        fail_on_budget_stop=True,
        experiment=experiment(),
    )

    assert stopped is False
    assert provider.calls[0]["max_tokens"] == 128
    assert provider.calls[0]["response_format"] is False
    assert provider.calls[0]["reasoning_effort"] == "none"
    assert provider.calls[0]["temperature"] == 0.0
    record = payload["records"][0]
    assert record["variant"] == "A4"
    assert record["prompt_style"] == "strict_final"
    assert record["strict_correct"] is True
    assert record["contract_valid"] is True
    assert record["parse_success"] is True
    assert record["finish_reason"] == "stop"
    assert record["http_status"] == 200
    assert record["prompt_tokens"] == 7
    assert record["completion_tokens"] == 3
    assert record["total_tokens"] == 10
    assert record["reasoning_content_length"] == 9
    assert record["raw_content_length"] == 1


def test_experiment_artifacts_are_isolated_and_sanitized(tmp_path: Path):
    payload = {
        "mode": "dry_run",
        "experiment": experiment().to_dict(),
        "budget": {},
        "summary": {"network_calls_made": 0},
        "records": [{"task_id": "x", "variant": "A4", "provider_called": False}],
    }

    benchmark.write_experiment_artifacts(tmp_path / "A4", payload)

    artifact_dir = tmp_path / "A4"
    assert {path.name for path in artifact_dir.iterdir()} == {
        "metrics.json",
        "calls.jsonl",
        "failures.json",
        "summary.md",
    }
    assert json.loads((artifact_dir / "metrics.json").read_text())["experiment"]["variant"] == "A4"
    assert "FIREWORKS_API_KEY" not in (artifact_dir / "summary.md").read_text()


def test_real_benchmark_reports_each_completed_call_before_interruption():
    class InterruptingProvider(FakeProvider):
        def chat_completion(self, **kwargs: Any) -> tuple[str, dict[str, Any], dict[str, Any]]:
            if self.calls:
                raise KeyboardInterrupt
            return super().chat_completion(**kwargs)

    snapshots: list[tuple[int, int]] = []

    def on_record(
        records: list[dict[str, Any]], usage: benchmark.BudgetUsage, stopped: bool
    ) -> None:
        snapshots.append((len(records), usage.remote_calls))
        assert stopped is False

    tasks = [
        {
            "task_id": task_id,
            "category": "arithmetic",
            "prompt": "What is 2 + 2?",
            "validator": {"type": "numeric_exact", "expected": 4},
        }
        for task_id in ("math-1", "math-2")
    ]

    with pytest.raises(KeyboardInterrupt):
        benchmark.run_real_benchmark(
            provider=InterruptingProvider(),  # type: ignore[arg-type]
            tasks=tasks,
            models=["accounts/fireworks/models/kimi-k2p6"],
            budget=benchmark.Budget(2, 4000, 1.0),
            fail_on_budget_stop=True,
            experiment=experiment(),
            on_record=on_record,
        )

    assert snapshots == [(1, 1)]


def test_real_benchmark_resume_skips_completed_tasks():
    tasks = [
        {
            "task_id": task_id,
            "category": "arithmetic",
            "prompt": "What is 2 + 2?",
            "validator": {"type": "numeric_exact", "expected": 4},
        }
        for task_id in ("math-1", "math-2")
    ]
    first_payload, _ = benchmark.run_real_benchmark(
        provider=FakeProvider(),  # type: ignore[arg-type]
        tasks=tasks[:1],
        models=["accounts/fireworks/models/kimi-k2p6"],
        budget=benchmark.Budget(2, 4000, 1.0),
        fail_on_budget_stop=True,
        experiment=experiment(),
    )
    provider = FakeProvider()
    resumed_payload, _ = benchmark.run_real_benchmark(
        provider=provider,  # type: ignore[arg-type]
        tasks=tasks,
        models=["accounts/fireworks/models/kimi-k2p6"],
        budget=benchmark.Budget(2, 4000, 1.0),
        fail_on_budget_stop=True,
        experiment=experiment(),
        existing_records=first_payload["records"],
        run_attempt=2,
    )

    assert len(provider.calls) == 1
    assert [record["task_id"] for record in resumed_payload["records"]] == ["math-1", "math-2"]
    assert resumed_payload["records"][-1]["run_attempt"] == 2


def test_real_benchmark_runs_each_task_for_each_model():
    tasks = [
        {
            "task_id": "math-1",
            "category": "arithmetic",
            "prompt": "What is 2 + 2?",
            "validator": {"type": "numeric_exact", "expected": 4},
        }
    ]
    provider = FakeProvider()

    payload, stopped = benchmark.run_real_benchmark(
        provider=provider,  # type: ignore[arg-type]
        tasks=tasks,
        models=["model-a", "model-b"],
        budget=benchmark.Budget(2, 4000, 1.0),
        fail_on_budget_stop=True,
        experiment=experiment(),
    )

    assert stopped is False
    assert len(provider.calls) == 2
    assert [(record["model"], record["task_id"]) for record in payload["records"]] == [
        ("model-a", "math-1"),
        ("model-b", "math-1"),
    ]


def test_dry_run_writes_artifacts_without_network(tmp_path: Path, monkeypatch):
    def fail_post(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("dry runs must not use the network")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fail_post)
    output = tmp_path / "dry.json"
    artifacts = tmp_path / "A2"
    exit_code = benchmark.main(
        [
            "--dry-run",
            "--limit",
            "1",
            "--variant",
            "A2",
            "--output",
            str(output),
            "--artifact-dir",
            str(artifacts),
        ]
    )

    assert exit_code == 0
    assert json.loads(output.read_text())["summary"]["network_calls_made"] == 0
    assert json.loads(output.read_text())["experiment"]["temperature"] == 0.0
    assert (artifacts / "calls.jsonl").exists()
