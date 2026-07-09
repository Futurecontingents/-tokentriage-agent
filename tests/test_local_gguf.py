from __future__ import annotations

import time

from tokentriage.models.local_gguf import LocalGGUFConfig, LocalGGUFSolver
from tokentriage.schemas import Task


def test_local_gguf_disabled_path_returns_none():
    solver = LocalGGUFSolver(LocalGGUFConfig(enabled=False, model_path=""))

    assert solver.solve(Task(id="t", prompt="Question?", task_type="unknown")) is None
    assert solver.last_error == "local_gguf_disabled"


def test_local_gguf_missing_model_path_graceful_failure(tmp_path):
    solver = LocalGGUFSolver(LocalGGUFConfig(enabled=True, model_path=str(tmp_path / "missing.gguf")))

    assert solver.solve(Task(id="t", prompt="Question?", task_type="unknown")) is None
    assert solver.last_error == "local_gguf_model_not_found"


def test_local_gguf_mocked_answer(tmp_path):
    model = tmp_path / "mock.gguf"
    model.write_text("not a real model", encoding="utf-8")
    solver = LocalGGUFSolver(LocalGGUFConfig(enabled=True, model_path=str(model)))

    def fake_model(prompt: str, max_tokens: int, temperature: float, stop: list[str]) -> dict[str, object]:
        return {"choices": [{"text": "final answer"}]}

    solver._load_model = lambda: fake_model  # type: ignore[method-assign]

    result = solver.solve(Task(id="t", prompt="Question?", task_type="unknown"))

    assert result is not None
    assert result.answer == "final answer"
    assert result.source == "local_gguf"


def test_local_gguf_timeout_path(tmp_path):
    model = tmp_path / "mock.gguf"
    model.write_text("not a real model", encoding="utf-8")
    solver = LocalGGUFSolver(LocalGGUFConfig(enabled=True, model_path=str(model), timeout_s=0.01))

    def slow_model(prompt: str, max_tokens: int, temperature: float, stop: list[str]) -> dict[str, object]:
        time.sleep(0.1)
        return {"choices": [{"text": "late"}]}

    solver._load_model = lambda: slow_model  # type: ignore[method-assign]

    assert solver.solve(Task(id="t", prompt="Question?", task_type="unknown")) is None
    assert solver.last_error == "local_gguf_timeout"
