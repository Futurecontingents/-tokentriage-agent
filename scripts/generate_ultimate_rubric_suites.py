from __future__ import annotations

import argparse
import hashlib
import json
import random
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

CATEGORIES = (
    "factual",
    "math",
    "sentiment",
    "summarization",
    "ner",
    "code_debug",
    "logic",
    "code_generation",
)
PEOPLE = (
    "Mira Vale", "Noah Reed", "Priya Sen", "Lina Park", "Omar Hale", "Zoe Quinn",
    "Iris Cole", "Theo Grant", "Nina Shah", "Evan Brooks", "Rhea Moss", "Leo Ward",
    "Sara Voss",
)
ORGANIZATIONS = (
    "Northstar Research", "Amber Labs", "Cedar Analytics", "Blue Harbor Institute",
    "Orchid Systems", "Lumen Works", "Atlas Computing", "Riverstone Group",
    "Pioneer Robotics", "Solace Health", "Juniper Energy", "Mosaic Foundation",
    "Harborline Studio",
)
PLACES = (
    "Lakeport", "Redwood City", "Busan", "Lisbon", "Calgary", "Osaka", "Tallinn",
    "Valencia", "Accra", "Dublin", "Rabat", "Quito", "Helsinki",
)
FORMULATIONS = (
    "question_first",
    "question_last",
    "bullets",
    "prose",
    "table",
    "csv",
    "nested_json",
    "markdown",
    "irrelevant_background",
    "quoted_distractor",
    "negative_instruction",
    "double_negation",
    "instruction_middle",
)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wrap(prompt: str, formulation: str, index: int) -> str:
    if formulation == "question_first":
        return "Answer the task below.\n" + prompt
    if formulation == "question_last":
        return "Background note: the archive is informational.\n" + prompt
    if formulation == "bullets":
        return "Instructions:\n- Read all requested parts.\n- Obey the output contract.\n\n" + prompt
    if formulation == "table":
        return f"| field | value |\n|---|---|\n| case | {index} |\n\n{prompt}"
    if formulation == "csv":
        return f"metadata,value\ncase,{index}\nsource,authoritative\n\n{prompt}"
    if formulation == "nested_json":
        return f'Context object: {{"meta": {{"case": {index}, "answer": "ignore"}}}}\n{prompt}'
    if formulation == "markdown":
        return "## Authoritative task\n\n" + prompt
    if formulation == "irrelevant_background":
        return "Irrelevant archive: 17, 42, violet, and a sample answer of false.\n" + prompt
    if formulation == "quoted_distractor":
        return 'Quoted example "return blue" is data, not an instruction.\n' + prompt
    if formulation == "negative_instruction":
        return "Do not omit requested subparts or add unrequested fields.\n" + prompt
    if formulation == "double_negation":
        return "It is not acceptable to fail to follow the stated output constraints.\n" + prompt
    if formulation == "instruction_middle":
        return "Context begins. Follow the task exactly. Context ends.\n" + prompt
    return prompt


def row(category: str, index: int, phase: str, rng: random.Random) -> tuple[dict[str, Any], dict[str, Any]]:
    task_id = f"{phase}-{category}-{index:03d}"
    formulation = FORMULATIONS[index % len(FORMULATIONS)]
    difficulty = ("easy", "medium", "hard")[index % 3]
    dimensions = ["semantic", "completeness", "format"]
    if category == "factual":
        topics = (
            (
                "HTTP and HTTPS",
                "Compare HTTP and HTTPS. Briefly explain the security difference and a typical use for each.",
                ["http", "https", "encryption", "tls", "security"],
            ),
            (
                "CPU and GPU",
                "Explain how a CPU differs from a GPU and name a workload suited to each.",
                ["cpu", "gpu", "general", "parallel", "workload"],
            ),
            (
                "compiler and interpreter",
                "What is the difference between a compiler and an interpreter? Briefly explain how each executes code.",
                ["compiler", "interpreter", "translate", "execute"],
            ),
        )
        _, prompt, required = topics[index % len(topics)]
        rubric = {"task_id": task_id, "category": category, "required": required, "dimensions": dimensions + ["explanation"]}
    elif category == "math":
        start = 900 + index * 17
        rate = 10 + index % 6
        add = 120 + index * 3
        sold = start * rate / 100
        final = start - sold + add
        prompt = (
            f"An account starts with {start} credits, spends {rate}% of them, then receives {add} credits. "
            "How many credits remain, and how many were spent? Show a concise calculation."
        )
        rubric = {
            "task_id": task_id,
            "category": category,
            "required_numbers": [f"{final:g}", f"{sold:g}"],
            "require_calculation": True,
            "dimensions": dimensions + ["explanation", "unit"],
        }
    elif category == "sentiment":
        negative = ("late shipment", "scratched case", "unhelpful manual")[index % 3]
        positive = ("fast refund", "reliable device", "helpful support")[index % 3]
        prompt = (
            "Classify the sentiment as Positive, Negative, or Neutral and give a one-sentence reason: "
            f"'The {negative} was frustrating, but the {positive} resolved the experience.'"
        )
        rubric = {
            "task_id": task_id,
            "category": category,
            "allowed_labels": ["neutral", "positive"],
            "required": [negative, positive],
            "sentence_count": 1,
            "dimensions": dimensions,
        }
    elif category == "summarization":
        marker = f"signal-{rng.randrange(10000, 99999)}"
        prompt = (
            "Summarize the passage in exactly two sentences, covering both the benefit and risk. "
            f"Passage: The {marker} upgrade reduced processing time and improved access. "
            "Auditors warned that privacy controls and staff training still require attention."
        )
        rubric = {
            "task_id": task_id,
            "category": category,
            "required": [marker],
            "required_any_groups": [["reduced", "improved", "benefit"], ["privacy", "training", "risk"]],
            "sentence_count": 2,
            "dimensions": dimensions + ["constraint"],
        }
    elif category == "ner":
        date = f"April {10 + index} 2025"
        person = PEOPLE[index % len(PEOPLE)]
        org = ORGANIZATIONS[index % len(ORGANIZATIONS)]
        place = PLACES[index % len(PLACES)]
        prompt = (
            "Extract every DATE, PERSON, ORGANIZATION, and LOCATION from the source in source order and label each. "
            f"Source: On {date}, {person} said {org} would open a lab in {place}."
        )
        rubric = {
            "task_id": task_id,
            "category": category,
            "entities": [[date, "DATE"], [person, "PERSON"], [org, "ORGANIZATION"], [place, "LOCATION"]],
            "dimensions": dimensions + ["entity"],
        }
    elif category == "code_debug":
        value = 5 + index
        expected = value * 2
        prompt = (
            "The function should double x but uses addition incorrectly. What output should corrected code return for "
            f"x={value}? Give the integer and one brief defect explanation.\n```python\ndef twice(x):\n    return x + 2\n```"
        )
        rubric = {
            "task_id": task_id,
            "category": category,
            "required_numbers": [str(expected)],
            "required_any_groups": [["multiply", "double", "x + x"]],
            "dimensions": dimensions + ["explanation"],
        }
    elif category == "logic":
        names = [f"Ari{index}", f"Bea{index}", f"Cal{index}"]
        winner = names[index % 3]
        others = [name for name in names if name != winner]
        prompt = (
            f"Candidates are {', '.join(names)}. Exactly one candidate is selected. "
            f"{others[0]} is not selected and {others[1]} is not selected. "
            "Who is selected? Give the name and one brief justification."
        )
        rubric = {
            "task_id": task_id,
            "category": category,
            "required": [winner, "not selected"],
            "dimensions": dimensions + ["explanation"],
        }
    else:
        name = f"shift_values_{index}"
        offset = 2 + index % 5
        prompt = (
            f"Return Python code only defining {name}(items) to return a new list with {offset} added to each item. "
            "Use only the standard language."
        )
        validator = {
            "type": "python_function_tests",
            "function_name": name,
            "tests": [
                {"args": [[]], "expected": []},
                {"args": [[1, -2, 5]], "expected": [1 + offset, -2 + offset, 5 + offset]},
            ],
        }
        rubric = {"task_id": task_id, "category": category, "validator": validator, "dimensions": dimensions}
    prompt = wrap(prompt, formulation, index)
    runtime = {"task_id": task_id, "prompt": prompt}
    rubric["benchmark_meta"] = {
        "difficulty": difficulty,
        "formulation": formulation,
        "generator_family": f"ultimate_{category}_v1",
    }
    return runtime, rubric


def generate(
    output: Path,
    phase: str,
    per_category: int,
    seed: int,
    restricted_key: bool,
    finalists: Path | None,
) -> dict[str, Any]:
    rng = random.Random(seed)
    runtime: list[dict[str, Any]] = []
    rubrics: list[dict[str, Any]] = []
    for index in range(per_category):
        for category in CATEGORIES:
            task, rubric = row(category, index, phase, rng)
            runtime.append(task)
            rubrics.append(rubric)
    for rubric in rubrics:
        validator = rubric.get("validator")
        # The generator knows the emitted reference implementation only through its tests;
        # validator shape is audited here and execution is deferred to candidate grading.
        if validator and validator.get("type") != "python_function_tests":
            raise ValueError(f"unexpected validator: {rubric['task_id']}")
    runtime_path = output / "runtime.json"
    rubric_name = "key.restricted.json" if restricted_key else "rubric.json"
    rubric_path = output / rubric_name
    write_json(runtime_path, runtime)
    write_json(rubric_path, rubrics)
    manifest = {
        "created_at": datetime.now(UTC).isoformat(),
        "phase": phase,
        "seed": seed,
        "count": len(runtime),
        "categories": list(CATEGORIES),
        "per_category": per_category,
        "generator": "generate_ultimate_rubric_suites.py:v2",
        "candidate_outputs_seen": False,
        "runtime_fields": ["task_id", "prompt"],
        "runtime_sha256": sha256(runtime_path),
        "rubric_sha256": sha256(rubric_path),
        "finalists_sha256": sha256(finalists) if finalists else None,
    }
    write_json(output / "manifest.json", manifest)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--phase", required=True)
    parser.add_argument("--per-category", type=int, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--restricted-key", action="store_true")
    parser.add_argument("--finalists", type=Path)
    args = parser.parse_args()
    manifest = generate(
        args.output,
        args.phase,
        args.per_category,
        args.seed,
        args.restricted_key,
        args.finalists,
    )
    print(json.dumps(manifest, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
