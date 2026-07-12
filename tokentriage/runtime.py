from __future__ import annotations

import json
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from time import monotonic
from typing import Any

from tokentriage.config import Settings
from tokentriage.io_contract import initialize_results, write_results
from tokentriage.router import TokenEfficientRouter
from tokentriage.schemas import Result, Task

RouterFactory = Callable[[Settings], TokenEfficientRouter]


@dataclass(slots=True)
class DeadlineScheduler:
    """Reserve durable output time while prioritizing one remote call per task.

    The scheduler deliberately uses a low, bounded reservation for *future*
    primary attempts.  Reserving the provider's whole read timeout for every
    remaining task made a normal single-model batch abandon serviceable work.
    Optional repair instead needs a full adaptive primary budget for every
    remaining task and is disabled first when that capacity disappears.
    """

    work_deadline: float
    total_tasks: int
    default_primary_s: float = 6.25
    minimum_primary_s: float = 0.5
    maximum_estimate_s: float = 8.0
    recent_window: int = 12
    _latencies: list[float] = field(default_factory=list)
    _model_latencies: dict[str, list[float]] = field(default_factory=dict)

    def estimate_primary_s(self, model: str = "") -> float:
        samples = self._model_latencies.get(model, []) if model else []
        samples = samples or self._latencies
        if not samples:
            return self.default_primary_s
        ordered = sorted(samples)
        p75 = ordered[min(len(ordered) - 1, int((len(ordered) - 1) * 0.75))]
        recent = self._latencies[-self.recent_window :]
        recent_p75 = sorted(recent)[min(len(recent) - 1, int((len(recent) - 1) * 0.75))]
        return min(self.maximum_estimate_s, max(self.minimum_primary_s, p75, recent_p75))

    def primary_allowed(self, now: float, remaining_tasks: int, model: str = "") -> bool:
        remaining = self.work_deadline - now
        future_minimum = max(0, remaining_tasks - 1) * self.minimum_primary_s
        return remaining >= self.estimate_primary_s(model) + future_minimum

    def optional_allowed(self, now: float, remaining_tasks: int, model: str = "") -> bool:
        remaining = self.work_deadline - now
        estimate = self.estimate_primary_s(model)
        return remaining >= estimate * (remaining_tasks + 1)

    def task_deadline(self, now: float, task_deadline_s: float, model: str = "") -> float:
        estimate = self.estimate_primary_s(model)
        # Keep enough headroom for measured remote tail latency without allowing
        # one request to exceed the Track 1 30-second request boundary. Global
        # primary-coverage checks still stop new work before batch starvation.
        allowance = min(25.0, max(12.0, estimate * 4.0))
        return min(self.work_deadline, now + min(task_deadline_s, allowance))

    def record_primary_latency(self, latency_s: float, model: str = "") -> None:
        bounded = max(0.0, min(float(latency_s), self.maximum_estimate_s))
        self._latencies.append(bounded)
        if model:
            self._model_latencies.setdefault(model, []).append(bounded)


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
    scheduler = DeadlineScheduler(work_deadline=work_deadline, total_tasks=len(tasks))

    results = initialize_results(tasks)
    write_results(
        settings.output_path,
        results,
        include_debug=settings.include_debug_metadata,
    )

    router = router_factory(settings)
    for index, task in enumerate(tasks):
        now = clock()
        remaining_tasks = len(tasks) - index
        if not scheduler.primary_allowed(now, remaining_tasks):
            _record_runtime_event(
                settings,
                task,
                "global_deadline_reached",
                "insufficient time for another primary call while preserving finalization reserve",
            )
            break

        primary_budget = scheduler.estimate_primary_s()
        task.metadata["_deadline_primary_budget_s"] = primary_budget
        task.metadata["_deadline_optional_allowed"] = scheduler.optional_allowed(
            now, remaining_tasks
        )
        task_deadline = scheduler.task_deadline(now, settings.task_deadline_s)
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
            model = str(result.metadata.get("selected_model", ""))
            if model:
                scheduler.record_primary_latency(clock() - now, model)

        write_results(
            settings.output_path,
            results,
            include_debug=settings.include_debug_metadata,
        )

    _finalize_pending_results(results)
    write_results(
        settings.output_path,
        results,
        include_debug=settings.include_debug_metadata,
    )
    _write_runtime_diagnostics(
        settings,
        tasks,
        results,
        verified_intersection=tuple(
            getattr(getattr(router, "remote_provider", None), "production_allowed_models", ())
        ),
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
        "runtime_category": category,
        "detail": detail,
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


def _finalize_pending_results(results: list[Result]) -> None:
    """Never exit successfully while an initialized placeholder is still pending."""
    for index, result in enumerate(results):
        if result.route != "pending":
            continue
        metadata = dict(result.metadata)
        metadata["fallback_reason"] = "runtime_pending_finalized"
        metadata["runtime_state"] = "SAFE_FAILURE"
        results[index] = Result(result.id, result.answer, "safe_failure", 0.0, metadata)


def _write_runtime_diagnostics(
    settings: Settings,
    tasks: list[Task],
    results: list[Result],
    *,
    verified_intersection: tuple[str, ...],
) -> None:
    """Write one sanitized aggregate record outside the public result file."""
    if settings.diagnostics_path is None:
        return
    route_counts: dict[str, int] = {}
    answer_type_counts: dict[str, int] = {}
    calls_attempted: dict[str, int] = {}
    calls_completed: dict[str, int] = {}
    for result in results:
        route_counts[result.route] = route_counts.get(result.route, 0) + 1
        answer_type = type(result.answer).__name__
        answer_type_counts[answer_type] = answer_type_counts.get(answer_type, 0) + 1
        attempts = result.metadata.get("remote_attempts", [])
        if not isinstance(attempts, list):
            continue
        for attempt in attempts:
            if not isinstance(attempt, dict):
                continue
            model = str(attempt.get("model", "unknown"))
            if attempt.get("model"):
                calls_attempted[model] = calls_attempted.get(model, 0) + 1
                if not attempt.get("error_category"):
                    calls_completed[model] = calls_completed.get(model, 0) + 1
    prompt_lengths = [len(task.prompt) for task in tasks]
    record: dict[str, Any] = {
        "task_count": len(tasks),
        "input_schema_variant": "official_top_level_list",
        "id_count": len(tasks),
        "prompt_length_buckets": {
            "empty": sum(length == 0 for length in prompt_lengths),
            "1_256": sum(0 < length <= 256 for length in prompt_lengths),
            "257_4096": sum(256 < length <= 4096 for length in prompt_lengths),
            "over_4096": sum(length > 4096 for length in prompt_lengths),
        },
        "parsed_allowlist_count": len(settings.allowed_models),
        "verified_intersection_count": len(verified_intersection),
        "route_counts": route_counts,
        "calls_attempted_by_model": calls_attempted,
        "calls_completed_by_model": calls_completed,
        "pending_count": sum(result.route == "pending" for result in results),
        "safe_failure_count": route_counts.get("safe_failure", 0),
        "nonempty_answer_count": sum(
            result.answer not in (None, "", [], {}) for result in results
        ),
        "answer_type_counts": answer_type_counts,
        "checkpoint_count": len(results) + 2,
    }
    try:
        settings.diagnostics_path.parent.mkdir(parents=True, exist_ok=True)
        settings.diagnostics_path.write_text(
            json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8"
        )
    except OSError as exc:
        print(
            f"Diagnostics write failed ({type(exc).__name__})",
            file=sys.stderr,
            flush=True,
        )
