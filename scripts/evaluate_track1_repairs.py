from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.answer_contract import infer_answer_contract  # noqa: E402
from tokentriage.benchmark_validators import validate_answer  # noqa: E402
from tokentriage.config import Settings  # noqa: E402
from tokentriage.features import classify_task  # noqa: E402
from tokentriage.local_solvers.deterministic import (  # noqa: E402
    solve_safe_deterministic,
)
from tokentriage.providers.fireworks import (  # noqa: E402
    FireworksProvider,
    RemoteFailure,
)
from tokentriage.response_parser import parse_response  # noqa: E402
from tokentriage.schemas import Task  # noqa: E402


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def provider(model: str) -> FireworksProvider:
    settings = Settings()
    settings.allowed_models = (model,)
    settings.fireworks_model = model
    settings.model_registry_path = None
    return FireworksProvider(settings)


def run(args: argparse.Namespace) -> dict[str, Any]:
    runtime = load(args.runtime)
    keys = {str(row["task_id"]): row for row in load(args.key)}
    baseline_payload = load(args.baseline)
    baseline = {str(row["task_id"]): row for row in baseline_payload["records"]}
    client = provider(args.model)
    records: list[dict[str, Any]] = []
    for raw in runtime:
        task_id = str(raw["task_id"])
        task = Task(task_id, str(raw["prompt"]))
        task.task_type = classify_task(task)
        exact = solve_safe_deterministic(task, infer_answer_contract(task))
        if exact is None or exact.answer == baseline[task_id]["answer"]:
            continue
        prompt = (
            f"Original task:\n{task.prompt}\n\n"
            f"Previous answer:\n{json.dumps(baseline[task_id]['answer'], ensure_ascii=False)}\n\n"
            "A deterministic full-input parser proved that the exact requested literal is:\n"
            f"{exact.answer}\n\n"
            "Repair only this machine-checkable serialization defect. Return only the exact "
            "literal above with no explanation or Markdown."
        )
        started = perf_counter()
        repaired: Any = ""
        usage: dict[str, Any] = {}
        error = ""
        try:
            content, usage, _ = client.chat_completion(
                model=args.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=64,
                response_format=False,
                reasoning_effort="none",
            )
            repaired = parse_response(content).answer
        except RemoteFailure as exc:
            error = exc.category
        key = keys[task_id]
        baseline_ok = validate_answer(baseline[task_id]["answer"], key["validator"]).passed
        repaired_ok = validate_answer(repaired, key["validator"]).passed
        exact_ok = validate_answer(exact.answer, key["validator"]).passed
        selected = repaired if repaired_ok and exact_ok else exact.answer
        records.append(
            {
                "task_id": task_id,
                "baseline_correct": baseline_ok,
                "repaired_correct": repaired_ok,
                "selected_correct": validate_answer(selected, key["validator"]).passed,
                "error": error,
                "usage": usage,
                "latency_ms": round((perf_counter() - started) * 1000, 3),
            }
        )
    payload = {
        "candidate": args.candidate,
        "model": args.model,
        "triggers": len(records),
        "repair_correct": sum(row["repaired_correct"] for row in records),
        "selected_correct": sum(row["selected_correct"] for row in records),
        "wrong_to_correct": sum(
            row["selected_correct"] and not row["baseline_correct"] for row in records
        ),
        "correct_to_wrong": sum(
            not row["selected_correct"] and row["baseline_correct"] for row in records
        ),
        "provider_tokens": sum(
            int(row["usage"].get("total_tokens", 0) or 0) for row in records
        ),
        "errors": sum(bool(row["error"]) for row in records),
        "records": records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = run(args)
    print(json.dumps({key: value for key, value in payload.items() if key != "records"}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
