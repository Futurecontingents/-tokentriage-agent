from __future__ import annotations

import json
import sys
from collections.abc import Callable
from time import monotonic

from tokentriage.config import Settings
from tokentriage.io_contract import initialize_results, write_results
from tokentriage.router import TokenEfficientRouter
from tokentriage.schemas import Result, Task

RouterFactory = Callable[[Settings], TokenEfficientRouter]


def run_tasks(
    tasks: list[Task],
    settings: Settings,
    *,
    router_factory: RouterFactory = TokenEfficientRouter,
    clock: Callable[[], float] = monotonic,
    started_at: float | None = None,
) -> list[Result]:
    """Run a batch while keeping an ordered, valid public checkpoint on disk."""
    started = clock() if started_at is None else started_at
    final_deadline = started + settings.global_deadline_s
    work_deadline = final_deadline - settings.finalization_reserve_s

    results = initialize_results(tasks)
    write_results(
        settings.output_path,
        results,
        include_debug=settings.include_debug_metadata,
    )

    router = router_factory(settings)
    for index, task in enumerate(tasks):
        now = clock()
        if now >= work_deadline:
            _record_runtime_event(
                settings,
                task,
                "global_deadline_reached",
                "finalization reserve reached; remaining tasks kept as fallbacks",
            )
            break

        task_deadline = min(work_deadline, now + settings.task_deadline_s)
        router.set_deadline(task_deadline)
        try:
            result = router.solve_task(task, mode=settings.run_mode)
        except Exception as exc:  # noqa: BLE001 - isolate every task from the batch
            _record_runtime_event(
                settings,
                task,
                "task_exception",
                type(exc).__name__,
            )
            print(
                f"Task {task.id!r} failed; preserving fallback ({type(exc).__name__})",
                file=sys.stderr,
                flush=True,
            )
        else:
            results[index] = result

        write_results(
            settings.output_path,
            results,
            include_debug=settings.include_debug_metadata,
        )

    write_results(
        settings.output_path,
        results,
        include_debug=settings.include_debug_metadata,
    )
    return results


def _record_runtime_event(
    settings: Settings,
    task: Task,
    category: str,
    detail: str,
) -> None:
    if settings.diagnostics_path is None:
        return
    record = {
        "task_id": task.id,
        "runtime_category": category,
        "detail": detail,
        "final_route": "runtime_fallback",
    }
    try:
        settings.diagnostics_path.parent.mkdir(parents=True, exist_ok=True)
        with settings.diagnostics_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
            handle.flush()
    except OSError as exc:
        print(
            f"Diagnostics write failed ({type(exc).__name__})",
            file=sys.stderr,
            flush=True,
        )
