from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from tokentriage.config import RunMode
from tokentriage.schemas import Result, Task
from tokentriage.token_accounting import estimate_tokens, parse_remote_usage


@dataclass(slots=True)
class RouteDecision:
    task_id: str
    mode: str
    task_type: str
    risk_level: str
    route: str
    solver: str
    used_remote: bool
    remote_model: str
    reason: str
    confidence: float
    verifier_score: float
    input_tokens_estimated: int
    output_tokens_estimated: int
    remote_input_tokens: int
    remote_output_tokens: int
    remote_total_tokens: int
    latency_ms: float | None = None
    error_type: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_route_decision(task: Task, result: Result, mode: RunMode) -> RouteDecision:
    metadata = result.metadata
    task_type = str(metadata.get("task_type") or task.task_type or "unknown")
    active_mode = str(metadata.get("mode") or mode)
    input_tokens_estimated = estimate_tokens(task.prompt)
    output_tokens_estimated = estimate_tokens(result.answer)
    used_remote = result.route in {"remote_fireworks", "gemma_judge"}

    remote_usage = parse_remote_usage(metadata.get("remote_usage", {}))
    if used_remote and remote_usage["total"] == 0:
        remote_usage = {
            "input": input_tokens_estimated,
            "output": output_tokens_estimated,
            "total": input_tokens_estimated + output_tokens_estimated,
        }
    if not used_remote:
        remote_usage = {"input": 0, "output": 0, "total": 0}

    return RouteDecision(
        task_id=task.id,
        mode=active_mode,
        task_type=task_type,
        risk_level=str(metadata.get("risk_level") or ""),
        route=canonical_route(result.route, metadata, active_mode),
        solver=solver_name(result.route),
        used_remote=used_remote,
        remote_model=str(metadata.get("model") or ""),
        reason=decision_reason(metadata),
        confidence=round(float(result.confidence), 4),
        verifier_score=round(float(result.confidence), 4),
        input_tokens_estimated=input_tokens_estimated,
        output_tokens_estimated=output_tokens_estimated,
        remote_input_tokens=remote_usage["input"],
        remote_output_tokens=remote_usage["output"],
        remote_total_tokens=remote_usage["total"],
        latency_ms=latency_value(metadata.get("latency_ms")),
        error_type=error_type(metadata),
    )


def canonical_route(route: str, metadata: dict[str, Any], mode: str) -> str:
    if route == "cache":
        return "cache"
    if route.startswith("deterministic_"):
        return "deterministic"
    if route == "remote_fireworks":
        return "remote_all" if mode == "remote_all" else "remote_fallback"
    if route == "gemma_judge":
        return "gemma_judge"
    if route == "remote_unavailable" or "remote_unavailable" in metadata:
        return "remote_unavailable"
    if route == "remote_error" or "remote_error" in metadata:
        return "remote_error"
    if route == "no_answer":
        return "local_unavailable"
    if route.startswith("fallback_best_local:"):
        return "local_llm" if "local_llm" in route else "deterministic"
    if "local_llm" in route:
        return "local_llm"
    return route


def solver_name(route: str) -> str:
    if route.startswith("fallback_best_local:"):
        return route.split(":", 1)[1]
    return route


def decision_reason(metadata: dict[str, Any]) -> str:
    if "remote_unavailable" in metadata:
        return str(metadata["remote_unavailable"])
    if "remote_error" in metadata:
        return str(metadata["remote_error"])
    reasons = metadata.get("verification_reasons")
    if isinstance(reasons, list) and reasons:
        return "; ".join(str(reason) for reason in reasons)
    attempts = metadata.get("attempts")
    if isinstance(attempts, list) and attempts:
        last = attempts[-1]
        if isinstance(last, dict) and isinstance(last.get("reasons"), list):
            return "; ".join(str(reason) for reason in last["reasons"])
    return ""


def error_type(metadata: dict[str, Any]) -> str:
    if "remote_unavailable" in metadata:
        return "RemoteUnavailable"
    if "remote_error" in metadata:
        return str(metadata["remote_error"])
    return ""


def latency_value(value: Any) -> float | None:
    if isinstance(value, (float, int)) and not isinstance(value, bool):
        return round(float(value), 3)
    return None


def write_decision_log(path: Path, decisions: list[RouteDecision]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for decision in decisions:
            f.write(json.dumps(decision.to_dict(), ensure_ascii=False, sort_keys=True))
            f.write("\n")
