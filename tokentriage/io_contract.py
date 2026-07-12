from __future__ import annotations

import json
import os
from contextlib import suppress
from pathlib import Path
from typing import Any

from tokentriage.answer_contract import infer_answer_contract
from tokentriage.schemas import Result, Task

PROMPT_KEYS = ("prompt", "query", "question", "input", "instruction", "text")
TYPE_KEYS = ("type", "task_type", "category", "capability")
ID_KEYS = ("task_id", "id", "uid", "name")


class IOContractError(ValueError):
    """Raised when task input cannot be normalized."""


def load_tasks(
    path: Path,
    *,
    allow_legacy_wrappers: bool = True,
    require_task_id: bool = False,
) -> list[Task]:
    if not path.exists():
        raise IOContractError(f"Input path does not exist: {path}")

    try:
        with path.open("r", encoding="utf-8") as f:
            payload = json.load(f)
    except json.JSONDecodeError as exc:
        raise IOContractError(
            f"Input JSON is malformed at line {exc.lineno}, column {exc.colno}"
        ) from exc
    except (OSError, UnicodeError) as exc:
        raise IOContractError(f"Input could not be read: {type(exc).__name__}") from exc

    if isinstance(payload, dict):
        if not allow_legacy_wrappers:
            raise IOContractError("Input JSON must be a top-level list")
        raw_tasks = payload.get("tasks") or payload.get("data") or payload.get("items")
    else:
        raw_tasks = payload

    if not isinstance(raw_tasks, list):
        raise IOContractError("Input JSON must be a list or an object with a tasks/data/items list")

    tasks = [
        normalize_task(item, index, require_task_id=require_task_id)
        for index, item in enumerate(raw_tasks)
    ]
    validate_tasks(tasks)
    return tasks


def normalize_task(raw: Any, index: int, *, require_task_id: bool = False) -> Task:
    if isinstance(raw, str):
        if require_task_id:
            raise IOContractError(f"Task #{index} must be an object with a task_id")
        return Task(id=str(index), prompt=raw, raw={"input": raw})
    if not isinstance(raw, dict):
        raise IOContractError(f"Task #{index} must be an object or string")

    task_id = first_present(raw, ID_KEYS, default=None)
    if task_id is None:
        if require_task_id:
            raise IOContractError(f"Task #{index} is missing task_id")
        task_id = str(index)
    if not str(task_id).strip():
        raise IOContractError(f"Task #{index} has an empty task_id")
    prompt = first_present(raw, PROMPT_KEYS, default=None)
    if prompt is None:
        raise IOContractError(f"Task #{index} is missing one of prompt keys: {PROMPT_KEYS}")

    task_type = first_present(raw, TYPE_KEYS, default="unknown")
    metadata = raw.get("metadata", {}) if isinstance(raw.get("metadata", {}), dict) else {}

    return Task(
        id=str(task_id),
        prompt=str(prompt),
        task_type=str(task_type or "unknown").strip().lower(),
        metadata=metadata,
        raw=raw,
    )


def validate_tasks(tasks: list[Task]) -> None:
    for index, task in enumerate(tasks):
        if not task.id.strip():
            raise IOContractError(f"Task #{index} has an empty task_id")


def first_present(raw: dict[str, Any], keys: tuple[str, ...], default: Any = None) -> Any:
    for key in keys:
        if key in raw and raw[key] is not None:
            return raw[key]
    return default


def initialize_results(tasks: list[Task]) -> list[Result]:
    """Create ordered, non-null fallback rows before any model or network work."""
    return [
        Result(
            id=task.id,
            answer=fallback_answer(task),
            route="pending",
            confidence=0.0,
            metadata={
                "fallback_reason": "runtime_initialization",
                "runtime_state": "PENDING",
            },
        )
        for task in tasks
    ]


def fallback_answer(task: Task) -> object:
    contract = infer_answer_contract(task)
    if contract.kind in {"ordered_list", "list_of_strings", "json_array"}:
        return []
    if contract.kind == "json_object":
        return {}
    return "Unable to produce a valid answer."


def write_results(path: Path, results: list[Result], include_debug: bool = False) -> None:
    payload = [
        _normalize_public_result(result.to_public_dict(include_debug=include_debug))
        for result in results
    ]
    _validate_result_payload(payload, include_debug=include_debug)
    serialized = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_name(path.name + ".tmp")
    try:
        with temporary_path.open("w", encoding="utf-8") as handle:
            handle.write(serialized)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_path, path)
        _fsync_directory(path.parent)
    except Exception:
        with suppress(OSError):
            temporary_path.unlink(missing_ok=True)
        raise


def _validate_result_payload(payload: list[dict[str, Any]], *, include_debug: bool) -> None:
    for index, row in enumerate(payload):
        if not include_debug and set(row) != {"task_id", "answer"}:
            raise IOContractError(f"Result #{index} has invalid public keys")
        task_id = row.get("task_id")
        if not isinstance(task_id, str) or not task_id.strip():
            raise IOContractError(f"Result #{index} has an invalid task_id")
        if "answer" not in row:
            raise IOContractError(f"Result #{index} is missing answer")
        if not isinstance(row["answer"], str):
            raise IOContractError(f"Result #{index} answer must be a string")
        try:
            json.dumps(row["answer"], ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise IOContractError(f"Result #{index} answer is not JSON-serializable") from exc


def _normalize_public_result(row: dict[str, Any]) -> dict[str, Any]:
    """Project every persisted answer onto the official string-only boundary."""
    normalized = dict(row)
    answer = normalized.get("answer")
    if not isinstance(answer, str):
        try:
            normalized["answer"] = json.dumps(
                answer,
                ensure_ascii=False,
                separators=(",", ":"),
                allow_nan=False,
            )
        except (TypeError, ValueError) as exc:
            raise IOContractError("Result answer is not JSON-serializable") from exc
    return normalized


def _fsync_directory(path: Path) -> None:
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    try:
        directory_fd = os.open(path, flags)
    except OSError:
        return
    try:
        os.fsync(directory_fd)
    except OSError:
        pass
    finally:
        os.close(directory_fd)
