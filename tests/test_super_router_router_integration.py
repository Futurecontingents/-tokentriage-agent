from __future__ import annotations

from pathlib import Path

from tokentriage.config import Settings
from tokentriage.router import TokenEfficientRouter
from tokentriage.schemas import Task

ROOT = Path(__file__).resolve().parents[1]


class FailingRemote:
    def solve(self, task: Task) -> None:
        raise AssertionError(f"remote called for exact task {task.id}")

    def set_deadline(self, deadline: float | None) -> None:
        del deadline


def test_accuracy_router_accepts_verified_super_router_answer_without_remote() -> None:
    settings = Settings(
        accuracy_mode=True,
        allow_remote=True,
        super_router_enabled=True,
        super_router_knowledge_path=ROOT / "knowledge/normalized/super_router.sqlite",
        disable_cache=True,
    )
    router = TokenEfficientRouter(settings, remote_provider=FailingRemote())
    result = router.solve_task(
        Task("exact-math", "Compute the integer product 12 * 7. Return an integer. No explanation."),
        mode="router",
    )
    assert result.answer == 84
    assert result.route == "super_router_math_exact"
    assert result.metadata["runtime_state"] == "LOCAL_FINAL"
