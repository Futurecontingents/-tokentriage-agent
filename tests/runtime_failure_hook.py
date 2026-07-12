from __future__ import annotations

import os
from pathlib import Path

from tokentriage.config import Settings
from tokentriage.io_contract import load_tasks
from tokentriage.providers import RemoteFailure
from tokentriage.router import TokenEfficientRouter
from tokentriage.runtime import run_tasks
from tokentriage.schemas import CandidateAnswer, Result, Task


class ForcedTaskRouter:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def set_deadline(self, deadline: float | None) -> None:
        return None

    def solve_task(self, task: Task, mode: str | None = None) -> Result:
        if task.id == "force-failure":
            raise RuntimeError("evaluator-only forced task failure")
        return Result(task.id, {"continued": True}, "hook_success", 1.0)


class ForcedProvider:
    def __init__(self, category: str) -> None:
        self.category = category

    def set_deadline(self, deadline: float | None) -> None:
        return None

    def solve(self, task: Task) -> CandidateAnswer:
        if self.category == "parser_error":
            raise RemoteFailure("parser_error", "forced malformed provider output")
        raise RemoteFailure("timeout", "forced provider timeout", retryable=True)


def main() -> int:
    settings = Settings()
    settings.input_path = Path("/input/tasks.json")
    settings.output_path = Path("/output/results.json")
    settings.diagnostics_path = None
    settings.include_debug_metadata = False
    settings.accuracy_mode = True
    settings.allow_remote = True
    tasks = load_tasks(
        settings.input_path,
        allow_legacy_wrappers=False,
        require_task_id=True,
    )
    mode = os.getenv("FAILURE_HOOK", "task")
    if mode == "task":
        run_tasks(tasks, settings, router_factory=ForcedTaskRouter)  # type: ignore[arg-type]
    else:
        provider = ForcedProvider(mode)
        run_tasks(
            tasks,
            settings,
            router_factory=lambda active: TokenEfficientRouter(
                active,
                remote_provider=provider,
            ),
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
