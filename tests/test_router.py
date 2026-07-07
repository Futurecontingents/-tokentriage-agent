from __future__ import annotations

from tokentriage.config import Settings
from tokentriage.router import TokenEfficientRouter
from tokentriage.schemas import Task


def test_router_solves_math_without_remote(tmp_path):
    settings = Settings()
    settings.allow_remote = False
    settings.output_path = tmp_path / "results.json"
    router = TokenEfficientRouter(settings)

    result = router.solve_task(Task(id="1", prompt="What is 2 + 2?", task_type="math"))

    assert result.answer == "4"
    assert result.route == "deterministic_math"


def test_router_returns_empty_when_no_local_and_no_remote(tmp_path):
    settings = Settings()
    settings.allow_remote = False
    settings.output_path = tmp_path / "results.json"
    router = TokenEfficientRouter(settings)

    result = router.solve_task(Task(id="qa", prompt="Who wrote Pride and Prejudice?", task_type="factual_qa"))

    assert result.route == "no_answer"
