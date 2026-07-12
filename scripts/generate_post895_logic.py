from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

OUT = Path("benchmarks/post_895/logic")


def main() -> int:
    runtime = []
    rubrics = []
    difficulties = ["easy"] * 32 + ["medium"] * 48 + ["hard"] * 32
    forms = ("prose", "bullets", "question_first", "question_last", "symbolic", "negative", "irrelevant")
    for index, difficulty in enumerate(difficulties):
        task_id = f"post895-logic-{index:03d}"
        family = index % 10
        a, b, c = f"A{index}", f"B{index}", f"C{index}"
        if family == 0:
            prompt = f"Exactly one of {a}, {b}, {c} is selected. {b} and {c} are not selected. Who is selected?"
            answer = a
        elif family == 1:
            prompt = f"{a} is before {b}; {b} is before {c}. Which item must be first?"
            answer = a
        elif family == 2:
            prompt = "All glims are nords. No nords are veks. Can any glim be a vek? Answer Yes or No."
            answer = "No"
        elif family == 3:
            prompt = "If the lamp is on, the switch is up. The lamp is on. Is the switch up? Answer Yes or No."
            answer = "Yes"
        elif family == 4:
            prompt = f"Every {a} is a {b}, and every {b} is a {c}. Is every {a} a {c}? Answer Yes or No."
            answer = "Yes"
        elif family == 5:
            prompt = f"One statement is true: (1) {a} is chosen. (2) {a} is not chosen. Statement 1 is false. Is {a} chosen?"
            answer = "No"
        elif family == 6:
            prompt = "Sequence: 2, 4, 8, 16. What is the next number?"
            answer = "32"
        elif family == 7:
            prompt = f"Either {a} or {b}, but not both. {a} is false. Which is true?"
            answer = b
        elif family == 8:
            prompt = "Which claim disproves 'all ravens are black': one black raven or one white raven?"
            answer = "one white raven"
        else:
            prompt = f"There are three positions. {a} cannot be first; {b} must be before {a}; {c} is last. Who is first?"
            answer = b
        form = forms[index % len(forms)]
        if form == "bullets":
            prompt = "Facts:\n- " + prompt.replace(". ", ".\n- ")
        elif form == "question_first":
            prompt = "Determine the logically necessary answer. " + prompt
        elif form == "question_last":
            prompt = "Use every fact. " + prompt
        elif form == "symbolic":
            prompt = "Logical case: " + prompt
        elif form == "negative":
            prompt = "Do not choose an answer that is merely possible. " + prompt
        elif form == "irrelevant":
            prompt = "Irrelevant note: the file color is violet. " + prompt
        runtime.append({"task_id": task_id, "prompt": prompt})
        rubrics.append({"task_id": task_id, "category": "logic", "required": [answer], "dimensions": ["semantic", "completeness", "format"], "benchmark_meta": {"difficulty": difficulty, "formulation": form, "generator_family": f"post895_logic_{family}"}})
    OUT.mkdir(parents=True, exist_ok=True)
    runtime_path = OUT / "runtime.json"
    rubric_path = OUT / "rubric.json"
    runtime_path.write_text(json.dumps(runtime, indent=2) + "\n", encoding="utf-8")
    rubric_path.write_text(json.dumps(rubrics, indent=2) + "\n", encoding="utf-8")
    manifest = {"created_at": datetime.now(UTC).isoformat(), "count": 112, "difficulty": {"easy": 32, "medium": 48, "hard": 32}, "candidate_outputs_seen": False, "runtime_sha256": digest(runtime_path), "rubric_sha256": digest(rubric_path)}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, sort_keys=True))
    return 0


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    raise SystemExit(main())
