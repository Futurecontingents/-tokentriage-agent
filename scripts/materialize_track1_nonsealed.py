from __future__ import annotations

import argparse
import hashlib
import json
import sys
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.benchmark_validators import validate_answer  # noqa: E402

SUITES: tuple[str, ...] = (
    "dev",
    "validation",
    "ood_mixed",
    "contract_adversarial",
    "long_context",
)
LOGIC_NAMES: tuple[str, ...] = ("Ari", "Bea", "Cal", "Dee")
BUGGY_RULES = (
    "Exactly one person is selected. Rules: Bea is not selected. Cal is not selected. "
    "Dee is not selected."
)


def load(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list) or not all(isinstance(row, dict) for row in payload):
        raise ValueError(f"expected a JSON array of objects: {path}")
    return payload


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def correct_logic_task(task: dict[str, Any]) -> bool:
    if task.get("category") != "logic_constraint":
        return False
    answer = str(task.get("oracle_answer", ""))
    if answer not in LOGIC_NAMES:
        raise ValueError(f"unexpected logic oracle for {task.get('task_id')}")
    prompt = str(task.get("prompt", ""))
    if BUGGY_RULES not in prompt:
        raise ValueError(f"logic prompt shape changed for {task.get('task_id')}")
    excluded = [name for name in LOGIC_NAMES if name != answer]
    corrected_rules = "Exactly one person is selected. Rules: " + " ".join(
        f"{name} is not selected." for name in excluded
    )
    task["prompt"] = prompt.replace(BUGGY_RULES, corrected_rules, 1)
    return corrected_rules != BUGGY_RULES


def runtime_copy(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"task_id": task["task_id"], "prompt": task["prompt"]} for task in tasks]


def key_copy(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    fields = ("task_id", "category", "validator", "oracle_answer", "benchmark_meta")
    return [{field: task[field] for field in fields} for task in tasks]


def audit(tasks: list[dict[str, Any]]) -> None:
    for task in tasks:
        verdict = validate_answer(task["oracle_answer"], task["validator"])
        if not verdict.passed:
            raise ValueError(f"oracle validator failed for {task['task_id']}: {verdict.reasons}")
        if task.get("category") == "logic_constraint":
            answer = str(task["oracle_answer"])
            if f"{answer} is not selected." in str(task["prompt"]):
                raise ValueError(f"logic oracle excluded by prompt: {task['task_id']}")
            for other in LOGIC_NAMES:
                if other != answer and f"{other} is not selected." not in str(task["prompt"]):
                    raise ValueError(f"logic prompt is not fully constrained: {task['task_id']}")


def materialize(source: Path, output: Path) -> dict[str, Any]:
    manifest: dict[str, Any] = {
        "created_at": datetime.now(UTC).isoformat(),
        "source_root": str(source),
        "correction": "logic_constraint_oracle_exclusion_v1",
        "suites": {},
    }
    for suite in SUITES:
        source_path = source / f"{suite}.json"
        tasks = deepcopy(load(source_path))
        corrected_ids = [str(task["task_id"]) for task in tasks if correct_logic_task(task)]
        audit(tasks)
        source_out = output / f"{suite}.json"
        runtime_out = output / "runtime" / f"{suite}.json"
        key_out = output / "keys" / f"{suite}_key.json"
        write_json(source_out, tasks)
        write_json(runtime_out, runtime_copy(tasks))
        write_json(key_out, key_copy(tasks))
        manifest["suites"][suite] = {
            "count": len(tasks),
            "original_sha256": sha256(source_path),
            "source_sha256": sha256(source_out),
            "runtime_sha256": sha256(runtime_out),
            "key_sha256": sha256(key_out),
            "corrected_logic_count": len(corrected_ids),
            "corrected_logic_ids": corrected_ids,
        }
    write_json(output / "manifest.json", manifest)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = materialize(args.source, args.output)
    print(
        json.dumps(
            {
                suite: {
                    "count": details["count"],
                    "corrected_logic_count": details["corrected_logic_count"],
                }
                for suite, details in manifest["suites"].items()
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
