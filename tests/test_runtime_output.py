from __future__ import annotations

import json
from pathlib import Path

import pytest

from tokentriage.config import Settings
from tokentriage.io_contract import IOContractError, initialize_results, write_results
from tokentriage.main import main
from tokentriage.router import TokenEfficientRouter
from tokentriage.runtime import DeadlineScheduler, run_tasks
from tokentriage.schemas import CandidateAnswer, Result, Task


class RecordingRouter:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.calls: list[str] = []
        self.deadline: float | None = None

    def set_deadline(self, deadline: float | None) -> None:
        self.deadline = deadline

    def solve_task(self, task: Task, mode: str | None = None) -> Result:
        self.calls.append(task.id)
        if task.id == "fails":
            raise RuntimeError("forced task failure")
        answer: object = {"ok": True} if task.id == "typed" else f"answer-{task.id}"
        return Result(task.id, answer, "test", 1.0)


class MutableClock:
    def __init__(self) -> None:
        self.value = 0.0

    def __call__(self) -> float:
        return self.value

    def advance(self, seconds: float) -> None:
        self.value += seconds


class TimedPrimaryRouter(RecordingRouter):
    def __init__(self, settings: Settings, clock: MutableClock, latencies: list[float]) -> None:
        super().__init__(settings)
        self.clock = clock
        self.latencies = latencies
        self.optional_flags: list[bool] = []

    def solve_task(self, task: Task, mode: str | None = None) -> Result:
        self.calls.append(task.id)
        self.optional_flags.append(bool(task.metadata["_deadline_optional_allowed"]))
        self.clock.advance(self.latencies.pop(0))
        return Result(
            task.id,
            f"answer-{task.id}",
            "remote_fireworks",
            1.0,
            metadata={"selected_model": "runtime/models/reasoning-pro"},
        )


def _settings(output: Path) -> Settings:
    settings = Settings()
    settings.output_path = output
    settings.diagnostics_path = None
    settings.include_debug_metadata = False
    settings.global_deadline_s = 570
    settings.finalization_reserve_s = 30
    settings.task_deadline_s = 110
    return settings


def test_output_exists_before_router_initialization(tmp_path):
    output = tmp_path / "nested" / "results.json"
    tasks = [Task("a", "Solve this", raw={"task_id": "a", "prompt": "Solve this"})]

    def factory(settings: Settings) -> RecordingRouter:
        assert json.loads(settings.output_path.read_text(encoding="utf-8")) == [
            {"task_id": "a", "answer": "Unable to produce a valid answer."}
        ]
        return RecordingRouter(settings)

    run_tasks(tasks, _settings(output), router_factory=factory)  # type: ignore[arg-type]

    assert json.loads(output.read_text(encoding="utf-8")) == [
        {"task_id": "a", "answer": "answer-a"}
    ]


def test_empty_tasks_write_empty_list(tmp_path):
    output = tmp_path / "output" / "results.json"

    run_tasks([], _settings(output), router_factory=RecordingRouter)  # type: ignore[arg-type]

    assert json.loads(output.read_text(encoding="utf-8")) == []


def test_initial_results_preserve_order_and_contract_shaped_non_null_fallbacks():
    tasks = [
        Task("scalar", "Return a short answer"),
        Task("array", "Return a JSON array of names"),
        Task(
            "object",
            'Return JSON matching {"name": "value"}',
            raw={"answer_contract": "json_object"},
        ),
    ]

    rows = [item.to_public_dict() for item in initialize_results(tasks)]

    assert [row["task_id"] for row in rows] == ["scalar", "array", "object"]
    assert rows[0]["answer"] == "Unable to produce a valid answer."
    assert rows[1]["answer"] == []
    assert rows[2]["answer"] == {}
    assert all(set(row) == {"task_id", "answer"} for row in rows)


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        ("already a string", "already a string"),
        (["Ada", "서울"], '["Ada","서울"]'),
        ({"name": "Ada"}, '{"name":"Ada"}'),
        (42, "42"),
        (2.5, "2.5"),
        (True, "true"),
        (None, "null"),
        ('[{"text":"Google"}]', '[{"text":"Google"}]'),
    ],
)
def test_atomic_checkpoints_normalize_every_answer_to_a_string(tmp_path, answer, expected):
    output = tmp_path / "results.json"

    write_results(output, [Result("typed", answer, "test", 1.0)])

    assert json.loads(output.read_text(encoding="utf-8")) == [
        {"task_id": "typed", "answer": expected}
    ]


def test_atomic_write_preserves_existing_file_on_serialization_failure(tmp_path):
    output = tmp_path / "results.json"
    previous = [Result("previous", "valid", "test", 1.0)]
    write_results(output, previous)

    with pytest.raises(IOContractError, match="not JSON-serializable"):
        write_results(output, [Result("bad", object(), "test", 0.0)])

    assert json.loads(output.read_text(encoding="utf-8")) == [
        {"task_id": "previous", "answer": "valid"}
    ]


def test_stale_temporary_file_cannot_corrupt_replacement(tmp_path):
    output = tmp_path / "results.json"
    stale = tmp_path / "results.json.tmp"
    stale.write_text("{broken", encoding="utf-8")

    write_results(output, [Result("typed", [1, True, {"x": 2}], "test", 1.0)])

    assert json.loads(output.read_text(encoding="utf-8")) == [
        {"task_id": "typed", "answer": '[1,true,{"x":2}]'}
    ]
    assert not stale.exists()


def test_one_task_exception_keeps_fallback_and_later_task_completes(tmp_path, capsys):
    output = tmp_path / "results.json"
    tasks = [Task("fails", "fail"), Task("typed", "continue")]

    run_tasks(tasks, _settings(output), router_factory=RecordingRouter)  # type: ignore[arg-type]

    assert json.loads(output.read_text(encoding="utf-8")) == [
        {"task_id": "fails", "answer": "Unable to produce a valid answer."},
        {"task_id": "typed", "answer": '{"ok":true}'},
    ]
    assert "RuntimeError" in capsys.readouterr().err


def test_six_category_runtime_output_keeps_order_and_string_answers(tmp_path):
    class SixCategoryRouter(RecordingRouter):
        def solve_task(self, task: Task, mode: str | None = None) -> Result:
            answers: dict[str, object] = {
                "factual": "Jane Austen",
                "math": 22,
                "sentiment": "positive",
                "summary": "A concise summary.",
                "ner": [
                    {"text": "Sundar Pichai", "label": "PERSON"},
                    {"text": "Google", "label": "ORGANIZATION"},
                ],
                "code": "print('ok')",
            }
            return Result(task.id, answers[task.id], "test", 1.0)

    output = tmp_path / "results.json"
    tasks = [
        Task("factual", "Who wrote Pride and Prejudice?", "factual_qa"),
        Task("math", "What is 12 + 30 / 3?", "math"),
        Task("sentiment", "Classify: excellent", "sentiment"),
        Task("summary", "Summarize this text.", "summarization"),
        Task("ner", "Extract named entities.", "ner"),
        Task("code", "Fix this function.", "code_debug"),
    ]

    run_tasks(tasks, _settings(output), router_factory=SixCategoryRouter)  # type: ignore[arg-type]

    payload = json.loads(output.read_text(encoding="utf-8"))
    assert [row["task_id"] for row in payload] == [task.id for task in tasks]
    assert all(set(row) == {"task_id", "answer"} for row in payload)
    assert all(isinstance(row["task_id"], str) for row in payload)
    assert all(isinstance(row["answer"], str) for row in payload)
    assert payload[4]["answer"] == (
        '[{"text":"Sundar Pichai","label":"PERSON"},{"text":"Google","label":"ORGANIZATION"}]'
    )


def test_top_level_router_initialization_failure_preserves_initial_checkpoint(tmp_path):
    output = tmp_path / "results.json"
    tasks = [Task("a", "task")]

    def raising_factory(settings: Settings) -> RecordingRouter:
        raise MemoryError("forced initialization failure")

    with pytest.raises(MemoryError):
        run_tasks(tasks, _settings(output), router_factory=raising_factory)  # type: ignore[arg-type]

    assert json.loads(output.read_text(encoding="utf-8")) == [
        {"task_id": "a", "answer": "Unable to produce a valid answer."}
    ]


def test_finalization_reserve_stops_new_tasks_and_keeps_valid_output(tmp_path):
    output = tmp_path / "results.json"
    router: RecordingRouter | None = None

    def factory(settings: Settings) -> RecordingRouter:
        nonlocal router
        router = RecordingRouter(settings)
        return router

    settings = _settings(output)
    run_tasks(
        [Task("late", "task")],
        settings,
        router_factory=factory,  # type: ignore[arg-type]
        clock=lambda: 541.0,
        started_at=0.0,
    )

    assert router is not None and router.calls == []
    assert json.loads(output.read_text(encoding="utf-8")) == [
        {"task_id": "late", "answer": "Unable to produce a valid answer."}
    ]


@pytest.mark.parametrize(
    ("count", "latencies"),
    [
        (19, [0.5] * 19),
        (64, [1.0] * 64),
        (77, [0.5 + (index % 6) * 0.5 for index in range(77)]),
        (77, [10.0] + [1.0] * 76),
        (100, [1.0] * 100),
    ],
)
def test_adaptive_scheduler_preserves_primary_coverage_under_normal_profiles(
    tmp_path, count, latencies
):
    output = tmp_path / "results.json"
    clock = MutableClock()
    router: TimedPrimaryRouter | None = None

    def factory(settings: Settings) -> TimedPrimaryRouter:
        nonlocal router
        router = TimedPrimaryRouter(settings, clock, list(latencies))
        return router

    settings = _settings(output)
    run_tasks(
        [Task(f"task-{index}", "Resolve an unknown task") for index in range(count)],
        settings,
        router_factory=factory,  # type: ignore[arg-type]
        clock=clock,
        started_at=0.0,
    )

    assert router is not None
    assert len(router.calls) == count
    assert all(set(row) == {"task_id", "answer"} for row in json.loads(output.read_text()))
    assert clock.value < settings.global_deadline_s - settings.finalization_reserve_s


def test_optional_work_is_disabled_before_primary_coverage_is_sacrificed():
    scheduler = DeadlineScheduler(work_deadline=540.0, total_tasks=77)

    assert scheduler.primary_allowed(200.0, 77)
    assert not scheduler.optional_allowed(200.0, 77)


def test_initial_task_deadline_covers_measured_kimi_tail_but_stays_under_30_seconds():
    scheduler = DeadlineScheduler(work_deadline=540.0, total_tasks=112)

    deadline = scheduler.task_deadline(100.0, 110.0)

    assert deadline == 125.0
    assert deadline - 100.0 < 30.0


def test_adaptive_estimate_moves_down_and_up_without_one_outlier_starvation():
    scheduler = DeadlineScheduler(work_deadline=540.0, total_tasks=77)

    scheduler.record_primary_latency(0.5, "kimi")
    assert scheduler.estimate_primary_s("kimi") == 0.5
    scheduler.record_primary_latency(10.0, "kimi")
    assert scheduler.estimate_primary_s("kimi") == 0.5
    scheduler.record_primary_latency(5.0, "kimi")
    scheduler.record_primary_latency(5.0, "kimi")
    scheduler.record_primary_latency(5.0, "kimi")
    assert scheduler.estimate_primary_s("kimi") == 5.0


def test_router_does_not_start_remote_call_without_full_call_budget():
    class Remote:
        calls = 0

        def solve(self, task: Task) -> CandidateAnswer:
            self.calls += 1
            return CandidateAnswer("answer", 1.0, "remote")

    settings = Settings()
    settings.accuracy_mode = True
    settings.remote_connect_timeout_s = 5
    settings.remote_read_timeout_s = 45
    remote = Remote()
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]
    router.set_deadline(__import__("time").perf_counter() + 49)

    result = router.solve_task(Task("late", "Resolve an unknown benchmark task"))

    assert remote.calls == 0
    assert result.answer == "Unable to produce a valid answer."
    assert result.metadata["fallback_reason"] == "deadline_before_remote_call"


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        ("{invalid", "malformed"),
        (json.dumps({"tasks": []}), "top-level list"),
        (json.dumps([{"prompt": "missing id"}]), "missing task_id"),
        (
            json.dumps(
                [
                    {"task_id": "same", "prompt": "one"},
                    {"task_id": "same", "prompt": "two"},
                ]
            ),
            None,
        ),
    ],
)
def test_production_main_rejects_invalid_input_without_corrupted_output(
    tmp_path, capsys, payload, message
):
    input_path = tmp_path / "tasks.json"
    output_path = tmp_path / "output" / "results.json"
    input_path.write_text(payload, encoding="utf-8")

    if message is None:
        assert main(["--input", str(input_path), "--output", str(output_path), "--no-remote"]) == 0
        payload = json.loads(output_path.read_text(encoding="utf-8"))
        assert [row["task_id"] for row in payload] == ["same", "same"]
    else:
        assert main(["--input", str(input_path), "--output", str(output_path)]) == 2
        assert message in capsys.readouterr().err
        assert not output_path.exists()
        assert not output_path.with_name("results.json.tmp").exists()


def test_pending_rows_become_safe_failures_and_diagnostics_are_aggregate_only(tmp_path):
    output = tmp_path / "results.json"
    diagnostics = tmp_path / "diagnostics.json"
    settings = _settings(output)
    settings.diagnostics_path = diagnostics

    run_tasks(
        [Task("first", "first task"), Task("second", "second task")],
        settings,
        router_factory=RecordingRouter,  # type: ignore[arg-type]
        clock=lambda: 541.0,
        started_at=0.0,
    )

    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload == [
        {"task_id": "first", "answer": "Unable to produce a valid answer."},
        {"task_id": "second", "answer": "Unable to produce a valid answer."},
    ]
    diagnostic = json.loads(diagnostics.read_text(encoding="utf-8"))
    assert diagnostic["pending_count"] == 0
    assert diagnostic["safe_failure_count"] == 2
    assert "first" not in diagnostics.read_text(encoding="utf-8")


def test_submission_safe_configuration_defaults(monkeypatch):
    for name in (
        "INPUT_PATH",
        "OUTPUT_PATH",
        "INCLUDE_DEBUG_METADATA",
        "ENABLE_CATEGORY_PROMPTS",
        "GLOBAL_DEADLINE_S",
        "FINALIZATION_RESERVE_S",
    ):
        monkeypatch.delenv(name, raising=False)

    settings = Settings()

    assert settings.input_path == Path("/input/tasks.json")
    assert settings.output_path == Path("/output/results.json")
    assert settings.include_debug_metadata is False
    assert settings.enable_category_prompts is False
    assert settings.global_deadline_s == 570
    assert settings.finalization_reserve_s >= 30


def test_production_dockerfile_is_runtime_only_and_has_explicit_entrypoint():
    dockerfile = Path("Dockerfile").read_text(encoding="utf-8")

    assert 'ENTRYPOINT ["python", "-m", "tokentriage.main"]' in dockerfile
    assert "COPY benchmarks" not in dockerfile
    assert "COPY docs" not in dockerfile
    assert "COPY scripts" not in dockerfile
    assert "COPY tests" not in dockerfile
    assert "tokentriage/eval" not in dockerfile
    assert "tokentriage/benchmark_validators.py" not in dockerfile


def test_production_dockerfile_uses_runtime_model_registry_without_submission_flags():
    dockerfile = Path("Dockerfile").read_text(encoding="utf-8")
    expected = {
        "RUN_MODE=router",
        "ACCURACY_MODE=true",
        "PRODUCTION_ARCHITECTURE=a2",
        "MAX_REMOTE_ATTEMPTS=2",
        "ENABLE_CATEGORY_PROMPTS=false",
        "ENABLE_SEMANTIC_NER=false",
        "ENABLE_LOCAL_GGUF=false",
        "MODEL_JUDGE_ENABLED=false",
        "ENABLE_ADJUDICATION=false",
        "ENABLE_ADAPTIVE_RESAMPLING=false",
        "ENABLE_ALTERNATE_MODEL_REPAIR=false",
        "FIREWORKS_PROMPT_STYLE=ultimate_p0",
        "FIREWORKS_REASONING_MODE=none",
        "FIREWORKS_RESPONSE_MODE=plain_text",
        "PRESERVE_REMOTE_CANDIDATE=true",
        "FIREWORKS_MAX_TOKENS_DEFAULT=220",
        "FIREWORKS_MAX_TOKENS_CODE=220",
    }

    assert all(item in dockerfile for item in expected)
    assert "FIREWORKS_SECONDARY_MODEL=" not in dockerfile
    assert "MODEL_REGISTRY_PATH=" not in dockerfile


def test_production_runtime_has_no_task_id_answer_hardcoding_or_expected_answer_import():
    production_files = [
        Path("tokentriage/main.py"),
        Path("tokentriage/runtime.py"),
        Path("tokentriage/router.py"),
        Path("tokentriage/io_contract.py"),
        Path("tokentriage/providers/fireworks.py"),
    ]
    source = "\n".join(path.read_text(encoding="utf-8") for path in production_files)

    assert "task.id ==" not in source
    assert "expected_answer" not in source
    assert "tokentriage.eval" not in source
    assert "tokentriage.benchmark_validators" not in source
