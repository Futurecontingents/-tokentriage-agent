from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from tokentriage.eval.metrics import summarize_results
from tokentriage.io_contract import load_tasks, write_results
from tokentriage.schemas import Result


def test_load_tasks_supports_official_track1_array_shape(tmp_path):
    path = tmp_path / "tasks.json"
    path.write_text(json.dumps([{"task_id": "a", "prompt": "What is 1+1?"}]), encoding="utf-8")

    tasks = load_tasks(path)

    assert tasks[0].id == "a"
    assert tasks[0].prompt == "What is 1+1?"


def test_load_tasks_prefers_task_id_and_supports_legacy_wrappers(tmp_path):
    path = tmp_path / "tasks.json"
    path.write_text(
        json.dumps(
            {"tasks": [{"id": "legacy", "task_id": "official", "question": "What is 2+2?"}]}
        ),
        encoding="utf-8",
    )

    tasks = load_tasks(path)

    assert tasks[0].id == "official"
    assert tasks[0].prompt == "What is 2+2?"


def test_write_results_minimal_by_default(tmp_path):
    path = tmp_path / "results.json"
    write_results(
        path, [Result(id="1", answer="ok", route="test", confidence=1.0)], include_debug=False
    )

    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload == [{"task_id": "1", "answer": "ok"}]


def test_write_results_debug_keeps_official_task_id_key(tmp_path):
    path = tmp_path / "results.json"
    write_results(
        path, [Result(id="1", answer="ok", route="test", confidence=1.0)], include_debug=True
    )

    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload[0]["task_id"] == "1"
    assert "id" not in payload[0]
    assert payload[0]["route"] == "test"


def test_duplicate_ids_and_order_are_preserved_without_dictionary_collapse(tmp_path):
    path = tmp_path / "tasks.json"
    ids = ["001", "uuid:abc", "same", "same", "한글 / id"]
    path.write_text(
        json.dumps([{"task_id": task_id, "prompt": "x"} for task_id in ids]),
        encoding="utf-8",
    )

    tasks = load_tasks(path, allow_legacy_wrappers=False, require_task_id=True)
    output = tmp_path / "results.json"
    write_results(
        output,
        [
            Result(id=task.id, answer=index, route="test", confidence=1.0)
            for index, task in enumerate(tasks)
        ],
    )

    assert [row["task_id"] for row in json.loads(output.read_text(encoding="utf-8"))] == ids


def test_extended_fixture_loads_and_covers_required_task_types():
    tasks = load_tasks(Path("examples/tasks_extended.json"))
    raw_distribution = Counter(task.raw["task_type"] for task in tasks)

    assert len(tasks) == 46
    assert all("expected_answer" in task.raw for task in tasks)
    for task_type in (
        "math",
        "formatting",
        "sentiment",
        "ner",
        "factual_qa",
        "summarization",
        "code_debug",
        "code_generation",
        "logic",
        "unknown",
    ):
        assert raw_distribution[task_type] > 0


def test_eval_scoring_accepts_expected_answer_fixture_key():
    summary = summarize_results(
        [],
        [],
    )
    assert summary["scored"] == 0

    tasks = load_tasks(Path("examples/tasks_extended.json"))
    result = Result(
        id=tasks[0].id,
        answer=tasks[0].raw["expected_answer"],
        route="deterministic_test",
        confidence=1.0,
    )

    scored = summarize_results([tasks[0]], [result])

    assert scored["scored"] == 1
    assert scored["correct"] == 1
