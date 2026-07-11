from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.answer_contract import infer_answer_contract  # noqa: E402
from tokentriage.benchmark_validators import validate_answer  # noqa: E402
from tokentriage.features import classify_task  # noqa: E402
from tokentriage.local_solvers.deterministic import (  # noqa: E402
    solve_safe_deterministic,
)
from tokentriage.schemas import CandidateAnswer, Task  # noqa: E402
from tokentriage.verifier import verify_candidate  # noqa: E402

SUITES: tuple[str, ...] = ("validation", "ood_mixed", "contract_adversarial")


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def records(path: Path) -> dict[str, dict[str, Any]]:
    payload = load(path)
    return {str(row["task_id"]): row for row in payload["records"]}


def host_rank(task: Task, answer: Any, source: str) -> tuple[int, float, int]:
    verdict = verify_candidate(task, CandidateAnswer(answer, 1.0, source))
    return int(verdict.is_valid), verdict.score, int(answer not in ("", None))


def architecture_answers(
    task: Task,
    minimax: dict[str, Any],
    kimi: dict[str, Any],
) -> dict[str, tuple[Any, str]]:
    minimax_answer = minimax["answer"]
    kimi_answer = kimi["answer"]
    deterministic = solve_safe_deterministic(task, infer_answer_contract(task))
    deterministic_answer = deterministic.answer if deterministic is not None else None

    h0 = (
        (kimi_answer, "kimi_code")
        if task.task_type in {"code_debug", "code_generation"}
        else (minimax_answer, "minimax_general")
    )
    minimax_valid = host_rank(task, minimax_answer, "minimax")
    h1 = (
        (minimax_answer, "minimax_primary")
        if minimax_valid[0]
        else (kimi_answer, "kimi_objective_fallback")
    )
    cross = (
        (minimax_answer, "minimax_host_rank")
        if host_rank(task, minimax_answer, "minimax")
        > host_rank(task, kimi_answer, "kimi")
        else (kimi_answer, "kimi_tie_or_host_rank")
    )
    hybrid = (
        (deterministic_answer, deterministic.source)
        if deterministic is not None
        else (kimi_answer, "kimi_fallback")
    )
    ensemble = (
        (deterministic_answer, deterministic.source)
        if deterministic is not None
        else cross
    )
    return {
        "A_best_single_kimi": (kimi_answer, "kimi"),
        "B_minimax_kimi_code_router": h0,
        "D_objective_two_model": cross,
        "E_deterministic_kimi_hybrid": hybrid,
        "F_max_accuracy_objective": ensemble,
        "G_token_efficient_gate": hybrid,
        "S0_minimax_direct": (minimax_answer, "minimax"),
        "H1_minimax_kimi_fallback": h1,
    }


def evaluate(args: argparse.Namespace) -> dict[str, Any]:
    output: dict[str, Any] = {"architectures": {}, "suites": {}}
    aggregate_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for suite in SUITES:
        runtime = load(args.dataset_root / "runtime" / f"{suite}.json")
        keys = {
            str(row["task_id"]): row
            for row in load(args.dataset_root / "keys" / f"{suite}_key.json")
        }
        minimax = records(args.results_root / f"minimax-P0-{suite}.json")
        kimi = records(args.results_root / f"kimi-P3-{suite}.json")
        suite_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for raw in runtime:
            task_id = str(raw["task_id"])
            task = Task(task_id, str(raw["prompt"]))
            task.task_type = classify_task(task)
            key = keys[task_id]
            selected = architecture_answers(task, minimax[task_id], kimi[task_id])
            baseline_ok = validate_answer(kimi[task_id]["answer"], key["validator"]).passed
            for name, (answer, route) in selected.items():
                correct = validate_answer(answer, key["validator"]).passed
                row = {
                    "task_id": task_id,
                    "category": key["category"],
                    "correct": correct,
                    "baseline_correct": baseline_ok,
                    "route": route,
                }
                suite_rows[name].append(row)
                aggregate_rows[name].append(row)
        output["suites"][suite] = {
            name: {
                "correct": sum(row["correct"] for row in rows),
                "total": len(rows),
                "wrong_to_correct": sum(
                    row["correct"] and not row["baseline_correct"] for row in rows
                ),
                "correct_to_wrong": sum(
                    not row["correct"] and row["baseline_correct"] for row in rows
                ),
                "routes": dict(Counter(str(row["route"]) for row in rows)),
            }
            for name, rows in suite_rows.items()
        }
    for name, rows in aggregate_rows.items():
        output["architectures"][name] = {
            "correct": sum(row["correct"] for row in rows),
            "total": len(rows),
            "strict_accuracy": sum(row["correct"] for row in rows) / len(rows),
            "wrong_to_correct": sum(
                row["correct"] and not row["baseline_correct"] for row in rows
            ),
            "correct_to_wrong": sum(
                not row["correct"] and row["baseline_correct"] for row in rows
            ),
            "routes": dict(Counter(str(row["route"]) for row in rows)),
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-root", type=Path, required=True)
    parser.add_argument("--results-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = evaluate(args)
    print(json.dumps(payload["architectures"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
