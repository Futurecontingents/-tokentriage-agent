from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.ultimate_rubric_lab import grade  # noqa: E402
from tokentriage.answer_contract import infer_answer_contract  # noqa: E402
from tokentriage.config import Settings  # noqa: E402
from tokentriage.features import classify_task  # noqa: E402
from tokentriage.local_solvers.deterministic import solve_safe_deterministic  # noqa: E402
from tokentriage.output_contracts import (  # noqa: E402
    cap_for,
    compact_contract_text,
    infer_output_contract_class,
)
from tokentriage.providers.fireworks import FireworksProvider, RemoteFailure  # noqa: E402
from tokentriage.response_parser import parse_response  # noqa: E402
from tokentriage.schemas import Task  # noqa: E402

GENERAL = "accounts/fireworks/models/minimax-m3"
CODE = "accounts/fireworks/models/kimi-k2p7-code"
PROMPTS = {
    "P0": "Solve the task exactly as requested.",
    "P1": "Answer exactly as requested.",
    "P2": "Answer every requested part concisely and follow the required format.",
    "P4": "",
}
OUT = Path(os.environ.get("POST895_OUTPUT", "output/post_895"))
COST_PER_MILLION_USD = 4.0


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def append(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=False, sort_keys=True) + "\n")


def budget() -> dict[str, Any]:
    path = OUT / "budget_state.json"
    if path.exists():
        return read(path)
    return {"preferred_usd": 5, "hard_ceiling_usd": 8, "max_attempts": 700, "max_provider_tokens": 1500000, "max_long_context_tokens": 150000, "actual_attempts": 0, "actual_provider_tokens": 0, "estimated_cost_usd": 0.0, "long_context_tokens": 0}


def candidate_config(name: str) -> dict[str, Any]:
    configs = {
        "A0": {"prompt": "P0", "caps": "universal", "logic_kimi": False, "math_local": False},
        "A1": {"prompt": "P0", "caps": "standard", "logic_kimi": False, "math_local": False},
        "A2": {"prompt": "P1", "caps": "standard", "logic_kimi": False, "math_local": False},
        "A3": {"prompt": "P4", "caps": "standard", "logic_kimi": False, "math_local": False},
        "A4": {"prompt": "P0", "caps": "safe", "logic_kimi": False, "math_local": False},
        "A5": {"prompt": "P0", "caps": "standard", "logic_kimi": False, "math_local": True},
        "A6": {"prompt": "P0", "caps": "safe", "logic_kimi": True, "math_local": False},
        "A7": {"prompt": "P0", "caps": "safe", "logic_kimi": True, "math_local": True},
        "A8": {"prompt": "P0", "caps": "expanded", "logic_kimi": True, "math_local": False},
        "A9": {"prompt": "P0", "caps": "standard", "logic_kimi": True, "math_local": True},
    }
    return configs[name]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--rubric", type=Path, required=True)
    parser.add_argument("--candidate", choices=[f"A{i}" for i in range(10)], required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--offset", type=int, default=0)
    args = parser.parse_args()
    tasks = read(args.runtime)[args.offset :]
    if args.limit:
        tasks = tasks[: args.limit]
    keys = {row["task_id"]: row for row in read(args.rubric)}
    cfg = candidate_config(args.candidate)
    estimated_prompt = sum((len(row["prompt"]) + 3) // 4 + 16 for row in tasks)
    worst_completion = sum(selected_cap(row["prompt"], cfg) for row in tasks)
    state = budget()
    estimated_total = estimated_prompt + worst_completion
    if state["actual_attempts"] + len(tasks) > state["max_attempts"] or state["actual_provider_tokens"] + estimated_total > state["max_provider_tokens"] or state["estimated_cost_usd"] + estimated_total / 1_000_000 * COST_PER_MILLION_USD > state["hard_ceiling_usd"]:
        raise RuntimeError("planned batch exceeds post-895 budget")
    append(OUT / "experiment_ledger.jsonl", {"record_type": "planned", "hypothesis": "prompt-derived caps reduce tokens without accuracy loss", "candidate": args.candidate, "dataset": args.dataset, "model": "MiniMax general; Kimi code/optional logic", "prompt": cfg["prompt"], "contract_class": "per-task", "completion_cap": cfg["caps"], "estimated_tokens": estimated_total, "actual_provider_tokens": None, "calls": len(tasks), "accuracy": None, "completeness": None, "truncations": None, "wrong_to_correct": None, "correct_to_wrong": None, "decision": "within_budget"})
    clients = {model: provider(model) for model in (GENERAL, CODE)}
    rows: list[dict[str, Any]] = []
    for row in tasks:
        task = Task(str(row["task_id"]), str(row["prompt"]))
        task.task_type = classify_task(task)
        rubric = keys[task.id]
        category = str(rubric["category"])
        contract = infer_output_contract_class(task.prompt)
        answer: Any = ""
        route = "remote"
        usage: dict[str, Any] = {}
        diagnostics: dict[str, Any] = {}
        error = ""
        started = perf_counter()
        if cfg.get("math_local") and category == "math":
            local = solve_safe_deterministic(task, infer_answer_contract(task))
            if local is not None and local.metadata.get("safe_proof") and local.metadata.get("entire_input_consumed"):
                answer, route = local.answer, "deterministic"
        if route == "remote":
            model = CODE if category.startswith("code") or (cfg.get("logic_kimi") and category == "logic") else GENERAL
            instruction = selected_prompt(task.prompt, cfg)
            messages = ([{"role": "system", "content": instruction}] if instruction else []) + [{"role": "user", "content": task.prompt}]
            try:
                content, usage, diagnostics = clients[model].chat_completion(model=model, messages=messages, max_tokens=selected_cap(task.prompt, cfg), response_format=False, reasoning_effort="none", temperature=0)
                answer = parse_response(content).answer
            except RemoteFailure as exc:
                error = exc.category
        else:
            model = "python_deterministic"
            instruction = ""
        verdict = grade(answer, rubric)
        reasoning = _reasoning_tokens(usage)
        rows.append({"task_id": task.id, "category": category, "contract_class": contract.code, "model": model, "prompt": cfg["prompt"], "completion_cap": selected_cap(task.prompt, cfg), "prompt_characters": len(task.prompt) + len(instruction), "estimated_prompt_tokens": (len(task.prompt) + len(instruction) + 3) // 4, "provider_prompt_tokens": int(usage.get("prompt_tokens", 0) or 0), "provider_completion_tokens": int(usage.get("completion_tokens", 0) or 0), "provider_reasoning_tokens": reasoning, "provider_total_tokens": int(usage.get("total_tokens", 0) or 0), "attempt_count": int(route == "remote"), "route": route, "latency_seconds": round(perf_counter() - started, 4), "finish_reason": str(diagnostics.get("finish_reason", "")), "truncated": str(diagnostics.get("finish_reason", "")).lower() in {"length", "max_tokens"}, "error": error, "answer": answer, "grade": verdict})
        write(args.output, {"candidate": args.candidate, "dataset": args.dataset, "records": rows})
    summary = summarize(args.candidate, args.dataset, rows)
    write(args.output, summary)
    actual = summary["provider_total_tokens"]
    state["actual_attempts"] += summary["calls"]
    state["actual_provider_tokens"] += actual
    state["estimated_cost_usd"] = round(state["estimated_cost_usd"] + actual / 1_000_000 * COST_PER_MILLION_USD, 6)
    write(OUT / "budget_state.json", state)
    append(OUT / "experiment_ledger.jsonl", {"record_type": "completed", "hypothesis": "prompt-derived caps reduce tokens without accuracy loss", "candidate": args.candidate, "dataset": args.dataset, "model": "routed", "prompt": cfg["prompt"], "contract_class": "per-task", "completion_cap": cfg["caps"], "estimated_tokens": estimated_total, "actual_provider_tokens": actual, "calls": summary["calls"], "accuracy": summary["accuracy"], "completeness": summary["completeness"], "truncations": summary["truncations"], "wrong_to_correct": None, "correct_to_wrong": None, "decision": "measured"})
    print(json.dumps({key: summary[key] for key in ("candidate", "correct", "total", "accuracy", "calls", "provider_prompt_tokens", "provider_completion_tokens", "provider_total_tokens", "truncations")}, sort_keys=True))
    return 0


def provider(model: str) -> FireworksProvider:
    settings = Settings()
    settings.allowed_models = (model,)
    settings.fireworks_model = model
    settings.model_registry_path = None
    return FireworksProvider(settings)


def selected_prompt(prompt: str, cfg: dict[str, Any]) -> str:
    if cfg["prompt"] == "P3":
        return f"Answer concisely. Required form: {compact_contract_text(prompt)}."
    return PROMPTS[cfg["prompt"]]


def selected_cap(prompt: str, cfg: dict[str, Any]) -> int:
    if cfg["caps"] == "universal":
        return 220
    tier = cfg["caps"]
    contract = infer_output_contract_class(prompt)
    if tier == "safe":
        tier = "expanded" if contract.code in {"C3", "C5", "C10", "C11", "C12"} else "standard"
    if cfg.get("expand_complex") and contract.code in {"C10", "C11", "C12"}:
        tier = "expanded"
    return cap_for(prompt, tier)


def _reasoning_tokens(usage: dict[str, Any]) -> int:
    details = usage.get("completion_tokens_details", {})
    return int(details.get("reasoning_tokens", 0) or usage.get("reasoning_tokens", 0) or 0) if isinstance(details, dict) else int(usage.get("reasoning_tokens", 0) or 0)


def summarize(candidate: str, dataset: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    dimensions: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        for name, passed in row["grade"]["dimensions"].items():
            dimensions[name]["total"] += 1
            dimensions[name]["passed"] += int(passed)
    correct = sum(int(row["grade"]["passed"]) for row in rows)
    return {"candidate": candidate, "dataset": dataset, "correct": correct, "total": len(rows), "accuracy": correct / len(rows) if rows else 0.0, "completeness": sum(int(row["grade"]["dimensions"].get("completeness", True)) for row in rows) / len(rows) if rows else 0.0, "calls": sum(row["attempt_count"] for row in rows), "provider_prompt_tokens": sum(row["provider_prompt_tokens"] for row in rows), "provider_completion_tokens": sum(row["provider_completion_tokens"] for row in rows), "provider_reasoning_tokens": sum(row["provider_reasoning_tokens"] for row in rows), "provider_total_tokens": sum(row["provider_total_tokens"] for row in rows), "truncations": sum(row["truncated"] for row in rows), "errors": sum(bool(row["error"]) for row in rows), "latency_seconds": round(sum(row["latency_seconds"] for row in rows), 3), "dimensions": {name: dict(values) for name, values in dimensions.items()}, "records": rows}


if __name__ == "__main__":
    raise SystemExit(main())
