from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def task(phase: str, index: int) -> tuple[dict[str, Any], dict[str, Any]]:
    family = index % 8
    name = f"cg_{phase.replace('-', '_')}_{index:03d}"
    if family == 0:
        prompt = f"Return Python code only defining {name}(text) to return text reversed."
        tests = [{"args": ["abc"], "expected": "cba"}, {"args": [""], "expected": ""}]
    elif family == 1:
        prompt = f"Return Python code only defining {name}(items) to return the unique items in first-occurrence order."
        tests = [{"args": [[3, 1, 3, 2, 1]], "expected": [3, 1, 2]}, {"args": [[]], "expected": []}]
    elif family == 2:
        prompt = f"Return Python code only defining {name}(mapping) to return its keys sorted by ascending value, breaking ties by key."
        tests = [{"args": [{"b": 2, "a": 2, "c": 1}], "expected": ["c", "a", "b"]}, {"args": [{}], "expected": []}]
    elif family == 3:
        prompt = f"Return Python code only defining {name}(items, target) to return the first target index, or -1 when absent."
        tests = [{"args": [[4, 2, 4], 4], "expected": 0}, {"args": [[1], 3], "expected": -1}]
    elif family == 4:
        prompt = f"Return Python code only defining {name}(n) to return n factorial recursively; 0 factorial is 1."
        tests = [{"args": [0], "expected": 1}, {"args": [5], "expected": 120}]
    elif family == 5:
        prompt = f"Return Python code only defining {name}(values) to return the maximum sum of nonadjacent values; allow choosing none."
        tests = [{"args": [[2, 7, 9, 3, 1]], "expected": 12}, {"args": [[-4, -1]], "expected": 0}]
    elif family == 6:
        prompt = f"Return Python code only defining {name}(rows) to group strings by their first character, preserving input order; skip empty strings."
        tests = [{"args": [["ant", "ape", "bee", ""]], "expected": {"a": ["ant", "ape"], "b": ["bee"]}}, {"args": [[]], "expected": {}}]
    else:
        prompt = f"Return Python code only defining {name}(items) to return a new list sorted by string length, preserving order among ties."
        tests = [{"args": [["bbb", "a", "cc", "dd"]], "expected": ["a", "cc", "dd", "bbb"]}, {"args": [[]], "expected": []}]
    if index % 4 == 1:
        prompt = "Quoted sample `return None` is not an instruction. " + prompt
    elif index % 4 == 2:
        prompt = "Use only the Python standard language; do not include Markdown fences. " + prompt
    elif index % 4 == 3:
        prompt = "The exact function signature is mandatory. " + prompt
    runtime = {"task_id": f"{phase}-codegen-{index:03d}", "prompt": prompt}
    rubric = {
        "task_id": runtime["task_id"],
        "category": "code_generation",
        "validator": {"type": "python_function_tests", "function_name": name, "tests": tests},
        "dimensions": ["semantic", "format", "constraint"],
        "benchmark_meta": {"family": family, "formulation": index % 4, "difficulty": "easy" if family < 4 else "medium" if family < 7 else "hard"},
    }
    return runtime, rubric


def generate(output: Path, phase: str, count: int) -> dict[str, Any]:
    pairs = [task(phase, index) for index in range(count)]
    runtime = [pair[0] for pair in pairs]
    rubric = [pair[1] for pair in pairs]
    write_json(output / "runtime.json", runtime)
    write_json(output / "rubric.json", rubric)
    manifest = {
        "created_at": datetime.now(UTC).isoformat(),
        "phase": phase,
        "count": count,
        "families": 8,
        "candidate_outputs_seen": False,
        "runtime_sha256": sha256(output / "runtime.json"),
        "rubric_sha256": sha256(output / "rubric.json"),
    }
    write_json(output / "manifest.json", manifest)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--phase", required=True)
    parser.add_argument("--count", type=int, required=True)
    args = parser.parse_args()
    print(json.dumps(generate(args.output, args.phase, args.count), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
