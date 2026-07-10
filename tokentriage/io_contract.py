from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from tokentriage.schemas import Result, Task

PROMPT_KEYS = ("prompt", "query", "question", "input", "instruction", "text")
TYPE_KEYS = ("type", "task_type", "category", "capability")
ID_KEYS = ("task_id", "id", "uid", "name")


class IOContractError(ValueError):
    """Raised when task input cannot be normalized."""


def load_tasks(path: Path) -> list[Task]:
    if not path.exists():
        raise IOContractError(f"Input path does not exist: {path}")

    with path.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    if isinstance(payload, dict):
        raw_tasks = payload.get("tasks") or payload.get("data") or payload.get("items")
    else:
        raw_tasks = payload

    if not isinstance(raw_tasks, list):
        raise IOContractError("Input JSON must be a list or an object with a tasks/data/items list")

    return [normalize_task(item, index) for index, item in enumerate(raw_tasks)]


def normalize_task(raw: Any, index: int) -> Task:
    if isinstance(raw, str):
        return Task(id=str(index), prompt=raw, raw={"input": raw})
    if not isinstance(raw, dict):
        raise IOContractError(f"Task #{index} must be an object or string")

    task_id = first_present(raw, ID_KEYS, default=str(index))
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


def first_present(raw: dict[str, Any], keys: tuple[str, ...], default: Any = None) -> Any:
    for key in keys:
        if key in raw and raw[key] is not None:
            return raw[key]
    return default


def write_results(path: Path, results: list[Result], include_debug: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [result.to_public_dict(include_debug=include_debug) for result in results]
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")
        temporary_path = Path(f.name)
    os.replace(temporary_path, path)
