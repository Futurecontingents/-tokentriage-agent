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
from tokentriage.schemas import CandidateAnswer, Task  # noqa: E402
from tokentriage.verifier import verify_candidate  # noqa: E402

MINIMAX = "accounts/fireworks/models/minimax-m3"
KIMI = "accounts/fireworks/models/kimi-k2p7-code"
MINIMAX_P0 = (
    "Solve the task exactly as requested. Return only the final answer in the requested "
    "format. Do not include explanations, reasoning, Markdown, or extra fields."
)
KIMI_P3 = (
    "Solve the task, silently verify the answer against every explicit requirement, then "
    "return only the final answer with no reasoning or extra text."
)
FINALISTS: tuple[str, ...] = ("A", "B", "D", "E", "F")


def load_runtime(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list) or not all(
        isinstance(row, dict) and set(row) == {"task_id", "prompt"} for row in payload
    ):
        raise ValueError("sealed runtime must contain only task_id and prompt")
    return payload


def provider(model: str) -> FireworksProvider:
    settings = Settings()
    settings.allowed_models = (model,)
    settings.fireworks_model = model
    settings.model_registry_path = None
    return FireworksProvider(settings)


def call(client: FireworksProvider, model: str, instruction: str, task: Task) -> dict[str, Any]:
    started = perf_counter()
    try:
        content, usage, diagnostics = client.chat_completion(
            model=model,
            messages=[
                {"role": "system", "content": instruction},
                {"role": "user", "content": task.prompt},
            ],
            max_tokens=512,
            response_format=False,
            reasoning_effort="none",
            temperature=0,
        )
        return {
            "answer": parse_response(content).answer,
            "usage": usage,
            "finish_reason": diagnostics.get("finish_reason", ""),
            "latency_ms": round((perf_counter() - started) * 1000, 3),
            "error": "",
        }
    except RemoteFailure as exc:
        return {
            "answer": "",
            "usage": {},
            "finish_reason": "",
            "latency_ms": round((perf_counter() - started) * 1000, 3),
            "error": exc.category,
        }


def objective_eligible(task: Task) -> bool:
    lower = task.prompt.lower()
    if task.task_type in {"math", "logic", "code_debug", "code_generation", "formatting"}:
        return True
    if task.task_type == "ner" and any(
        term in lower for term in ("source order", "extract", "json array")
    ):
        return True
    return any(term in lower for term in ("json only", "return only the resulting integer"))


def host_rank(task: Task, answer: Any, source: str) -> tuple[int, float, int]:
    verdict = verify_candidate(task, CandidateAnswer(answer, 1.0, source))
    return int(verdict.is_valid), verdict.score, int(answer not in ("", None))


def atomic_write(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def run(args: argparse.Namespace) -> dict[str, Any]:
    runtime = load_runtime(args.runtime)
    kimi_client = provider(KIMI)
    minimax_client = provider(MINIMAX)
    outputs: dict[str, list[dict[str, Any]]] = {name: [] for name in FINALISTS}
    ledger: list[dict[str, Any]] = []
    total_tokens = 0
    for raw in runtime:
        task = Task(str(raw["task_id"]), str(raw["prompt"]))
        task.task_type = classify_task(task)
        kimi = call(kimi_client, KIMI, KIMI_P3, task)
        minimax = call(minimax_client, MINIMAX, MINIMAX_P0, task)
        total_tokens += int(kimi["usage"].get("total_tokens", 0) or 0)
        total_tokens += int(minimax["usage"].get("total_tokens", 0) or 0)
        deterministic = solve_safe_deterministic(task, infer_answer_contract(task))
        eligible = objective_eligible(task)
        cross_answer = (
            minimax["answer"]
            if eligible
            and host_rank(task, minimax["answer"], "minimax")
            > host_rank(task, kimi["answer"], "kimi")
            else kimi["answer"]
        )
        selected = {
            "A": (kimi["answer"], "kimi"),
            "B": (
                (kimi["answer"], "kimi_code")
                if task.task_type in {"code_debug", "code_generation"}
                else (minimax["answer"], "minimax_general")
            ),
            "D": (cross_answer, "objective_cross" if eligible else "kimi_ineligible"),
            "E": (
                (deterministic.answer, deterministic.source)
                if deterministic is not None
                else (kimi["answer"], "kimi_fallback")
            ),
            "F": (
                (deterministic.answer, deterministic.source)
                if deterministic is not None
                else (cross_answer, "objective_cross" if eligible else "kimi_ineligible")
            ),
        }
        routes: dict[str, str] = {}
        for name in FINALISTS:
            answer, route = selected[name]
            outputs[name].append({"task_id": task.id, "answer": answer})
            routes[name] = route
            atomic_write(args.output_dir / f"{name}.json", outputs[name])
        ledger.append(
            {
                "task_id": task.id,
                "task_type": task.task_type,
                "objective_eligible": eligible,
                "deterministic": deterministic.source if deterministic is not None else "",
                "routes": routes,
                "kimi_error": kimi["error"],
                "minimax_error": minimax["error"],
                "kimi_latency_ms": kimi["latency_ms"],
                "minimax_latency_ms": minimax["latency_ms"],
            }
        )
        atomic_write(
            args.output_dir / "bundle_ledger.json",
            {
                "tasks_completed": len(ledger),
                "calls": len(ledger) * 2,
                "provider_tokens": total_tokens,
                "records": ledger,
            },
        )
    return {
        "tasks": len(runtime),
        "calls": len(runtime) * 2,
        "provider_tokens": total_tokens,
        "kimi_errors": sum(bool(row["kimi_error"]) for row in ledger),
        "minimax_errors": sum(bool(row["minimax_error"]) for row in ledger),
        "output_dir": str(args.output_dir),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    payload = run(args)
    print(json.dumps(payload, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
