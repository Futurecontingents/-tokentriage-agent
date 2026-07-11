from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--rubric", type=Path, required=True)
    parser.add_argument("--difficulty", default="")
    parser.add_argument("--group-field", default="category")
    parser.add_argument("--per-category", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    runtime = json.loads(args.runtime.read_text(encoding="utf-8"))
    rubrics = json.loads(args.rubric.read_text(encoding="utf-8"))
    runtime_by_id = {row["task_id"]: row for row in runtime}
    counts: dict[str, int] = {}
    selected_rubrics: list[dict[str, Any]] = []
    for rubric in rubrics:
        category = str(rubric["category"])
        difficulty = str(rubric.get("benchmark_meta", {}).get("difficulty", ""))
        group = (
            str(rubric.get("benchmark_meta", {}).get(args.group_field, ""))
            if args.group_field != "category"
            else category
        )
        if args.difficulty and difficulty != args.difficulty:
            continue
        if counts.get(group, 0) >= args.per_category:
            continue
        selected_rubrics.append(rubric)
        counts[group] = counts.get(group, 0) + 1
    selected_runtime = [runtime_by_id[row["task_id"]] for row in selected_rubrics]
    write_json(args.output / "runtime.json", selected_runtime)
    write_json(args.output / "rubric.json", selected_rubrics)
    write_json(args.output / "manifest.json", {"difficulty": args.difficulty, "group_field": args.group_field, "counts": counts, "total": len(selected_runtime)})
    print(json.dumps({"counts": counts, "total": len(selected_runtime)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
