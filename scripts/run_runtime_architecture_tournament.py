#!/usr/bin/env python3
"""Budget-guarded runtime model/architecture tournament.

The harness never supplies model IDs. It enumerates the exact process-level
ALLOWED_MODELS registry and sends every request through FireworksProvider.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, field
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
from tokentriage.local_solvers.deterministic import solve_safe_deterministic  # noqa: E402
from tokentriage.model_registry import (  # noqa: E402
    CRITIC,
    DIRECT_ANSWER,
    FALLBACK,
    REPAIR,
    SEMANTIC_PARSER,
    VERIFIER,
    RuntimeModelRegistry,
)
from tokentriage.providers.fireworks import FireworksProvider, RemoteFailure  # noqa: E402
from tokentriage.research.runtime_architecture_selector import (  # noqa: E402
    RUNTIME_ROLES,
    RuntimeArchitectureSelector,
)
from tokentriage.response_parser import parse_response  # noqa: E402
from tokentriage.router import TokenEfficientRouter  # noqa: E402
from tokentriage.schemas import Task  # noqa: E402
from tokentriage.token_accounting import parse_remote_usage  # noqa: E402
from tokentriage.verifier import verify_candidate  # noqa: E402

DATA_ROOT = ROOT / "benchmarks" / "final_architecture_tournament"
OUTPUT_ROOT = ROOT / "reports" / "runtime_architecture_tournament"
PILOT_PER_CATEGORY = 2
MAX_CALLS = 500
MAX_PROVIDER_TOKENS = 300_000
MAX_ESTIMATED_USD = 3.0


@dataclass(frozen=True, slots=True)
class Candidate:
    candidate_id: str
    architecture: str
    roles: dict[str, str]
    probe_role: str = ""


@dataclass(slots=True)
class CallLedger:
    calls: list[dict[str, Any]] = field(default_factory=list)

    @property
    def provider_tokens(self) -> int:
        return sum(int(row.get("tokens", {}).get("total", 0)) for row in self.calls)

    @property
    def input_tokens(self) -> int:
        return sum(int(row.get("tokens", {}).get("input", 0)) for row in self.calls)

    @property
    def output_tokens(self) -> int:
        return sum(int(row.get("tokens", {}).get("output", 0)) for row in self.calls)

    @property
    def estimated_usd(self) -> float:
        # Conservative role-independent estimate for budget stopping only. Reports
        # retain input/output counts so exact runtime pricing can replace it later.
        return self.input_tokens / 1_000_000 + self.output_tokens * 4 / 1_000_000

    def ensure_budget(self) -> None:
        if len(self.calls) >= MAX_CALLS:
            raise RuntimeError("remote_call_budget_exhausted")
        if self.provider_tokens >= MAX_PROVIDER_TOKENS:
            raise RuntimeError("provider_token_budget_exhausted")
        if self.estimated_usd >= MAX_ESTIMATED_USD:
            raise RuntimeError("estimated_credit_budget_exhausted")


class RecordingProvider(FireworksProvider):
    def __init__(self, settings: Settings, ledger: CallLedger) -> None:
        super().__init__(settings)
        self.ledger = ledger
        self.active_role = "unknown"

    def chat_completion(self, *args: Any, **kwargs: Any) -> tuple[str, dict[str, Any], dict[str, Any]]:
        self.ledger.ensure_budget()
        model = str(kwargs.get("model", args[0] if args else ""))
        started = perf_counter()
        try:
            content, usage, diagnostics = super().chat_completion(*args, **kwargs)
        except RemoteFailure as exc:
            self.ledger.calls.append(
                {
                    "role": self.active_role,
                    "model": model,
                    "tokens": {"input": 0, "output": 0, "total": 0},
                    "latency_ms": round((perf_counter() - started) * 1000, 3),
                    "failure": exc.category,
                    "retry": 0,
                }
            )
            raise
        tokens = parse_remote_usage(usage)
        self.ledger.calls.append(
            {
                "role": self.active_role,
                "model": model,
                "tokens": tokens,
                "latency_ms": diagnostics.get("latency_ms"),
                "failure": "",
                "retry": 0,
            }
        )
        return content, usage, diagnostics


def runtime_registry(settings: Settings) -> RuntimeModelRegistry:
    return RuntimeModelRegistry.from_allowed_models(settings.allowed_models)


def candidate_matrix(registry: RuntimeModelRegistry, stage: str) -> list[Candidate]:
    models = tuple(sorted(registry.model_ids, key=str.casefold))
    if not models:
        return []
    selector = RuntimeArchitectureSelector(registry)
    provisional = selector.assignment()
    candidates = [Candidate("A0", "stable_production", provisional)]
    for index, model in enumerate(models):
        candidates.extend(
            (
                Candidate(f"A1-M{index}", "direct", {DIRECT_ANSWER: model}),
                Candidate(f"A2-M{index}", "semantic_parser", {SEMANTIC_PARSER: model}),
                Candidate(f"A4-M{index}", "hybrid", {FALLBACK: model}),
            )
        )
    parser = provisional.get(SEMANTIC_PARSER, "")
    critic = provisional.get(CRITIC, "")
    if parser and critic:
        candidates.append(
            Candidate(
                "A3-provisional",
                "parser_critic",
                {
                    SEMANTIC_PARSER: parser,
                    CRITIC: critic,
                    VERIFIER: provisional.get(VERIFIER, critic),
                    REPAIR: provisional.get(REPAIR, critic),
                },
            )
        )
    if stage == "role_screen":
        for index, model in enumerate(models):
            for role in RUNTIME_ROLES:
                roles = dict(provisional)
                roles[role] = model
                candidates.append(
                    Candidate(f"ROLE-{role}-M{index}", "role_probe", roles, probe_role=role)
                )
    return candidates


def load_rows(set_name: str, *, pilot: bool) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    directory = DATA_ROOT / set_name
    runtime = json.loads((directory / "runtime.json").read_text(encoding="utf-8"))
    keys = json.loads((directory / "key.json").read_text(encoding="utf-8"))
    key_map = {str(row["task_id"]): row for row in keys}
    if pilot:
        counts: dict[str, int] = {}
        selected: list[dict[str, Any]] = []
        for row in runtime:
            category = str(key_map[str(row["task_id"])].get("category", "unknown"))
            if counts.get(category, 0) >= PILOT_PER_CATEGORY:
                continue
            selected.append(row)
            counts[category] = counts.get(category, 0) + 1
        runtime = selected
    return runtime, key_map


def load_candidate_manifest(path: Path) -> list[Candidate]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("candidate manifest must be a JSON list")
    return [
        Candidate(
            candidate_id=str(row["candidate_id"]),
            architecture=str(row["architecture"]),
            roles={str(key): str(value) for key, value in row.get("roles", {}).items()},
            probe_role=str(row.get("probe_role", "")),
        )
        for row in payload
    ]


def remove_pilot_rows(
    runtime: list[dict[str, Any]],
    keys: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    counts: dict[str, int] = {}
    remaining: list[dict[str, Any]] = []
    for row in runtime:
        category = str(keys[str(row["task_id"])].get("category", "unknown"))
        seen = counts.get(category, 0)
        counts[category] = seen + 1
        if seen >= PILOT_PER_CATEGORY:
            remaining.append(row)
    return remaining


def direct_answer(provider: RecordingProvider, task: Task, model: str, role: str) -> str:
    provider.active_role = role
    content, _, _ = provider.chat_completion(
        model=model,
        messages=[
            {"role": "system", "content": "Solve every requested part exactly. Return only the requested final answer."},
            {"role": "user", "content": task.prompt},
        ],
        max_tokens=384 if task.task_type in {"code_generation", "code_debug"} else 220,
        response_format=False,
        reasoning_effort="none",
        temperature=0.0,
    )
    return str(parse_response(content).answer)


def semantic_graph(provider: RecordingProvider, task: Task, model: str) -> dict[str, Any]:
    provider.active_role = SEMANTIC_PARSER
    content, _, _ = provider.chat_completion(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Parse and solve the request. Return JSON only with task_type, obligations, "
                    "format, and final_answer. final_answer must be the exact user-facing answer."
                ),
            },
            {"role": "user", "content": task.prompt},
        ],
        max_tokens=384,
        response_format=True,
        reasoning_effort="none",
        temperature=0.0,
    )
    try:
        payload = json.loads(content)
    except json.JSONDecodeError:
        payload = {"final_answer": parse_response(content).answer, "parse_error": "non_json"}
    return payload if isinstance(payload, dict) else {"final_answer": str(payload)}


def execute_graph(graph: dict[str, Any]) -> str:
    answer = graph.get("final_answer", graph.get("answer", ""))
    if isinstance(answer, (dict, list)):
        return json.dumps(answer, ensure_ascii=False, separators=(",", ":"))
    return str(answer)


def critique_graph(
    provider: RecordingProvider,
    task: Task,
    graph: dict[str, Any],
    model: str,
) -> dict[str, Any]:
    provider.active_role = CRITIC
    content, _, _ = provider.chat_completion(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Independently check semantic correctness, completeness, and format. Return JSON "
                    "only with verdict (accept or repair), issues, and final_answer."
                ),
            },
            {"role": "user", "content": f"REQUEST:\n{task.prompt}\n\nCANDIDATE_GRAPH:\n{json.dumps(graph, ensure_ascii=False)}"},
        ],
        max_tokens=320,
        response_format=True,
        reasoning_effort="none",
        temperature=0.0,
    )
    try:
        payload = json.loads(content)
    except json.JSONDecodeError:
        payload = {"verdict": "repair", "final_answer": parse_response(content).answer, "issues": ["non_json_critic"]}
    return payload if isinstance(payload, dict) else {"verdict": "repair", "final_answer": str(payload)}


def check_or_repair_answer(
    provider: RecordingProvider,
    task: Task,
    candidate_answer: str,
    model: str,
    role: str,
) -> dict[str, Any]:
    provider.active_role = role
    action = "verify and correct if necessary" if role == VERIFIER else "repair"
    content, _, _ = provider.chat_completion(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    f"Independently {action} the candidate against the request. Return JSON only "
                    "with valid, issues, and final_answer."
                ),
            },
            {
                "role": "user",
                "content": f"REQUEST:\n{task.prompt}\n\nCANDIDATE:\n{candidate_answer}",
            },
        ],
        max_tokens=320,
        response_format=True,
        reasoning_effort="none",
        temperature=0.0,
    )
    try:
        payload = json.loads(content)
    except json.JSONDecodeError:
        payload = {"valid": False, "issues": ["non_json"], "final_answer": parse_response(content).answer}
    return payload if isinstance(payload, dict) else {"valid": False, "final_answer": str(payload)}


def run_candidate(
    candidate: Candidate,
    task: Task,
    settings: Settings,
    provider: RecordingProvider,
) -> tuple[str, dict[str, Any] | None, str]:
    if candidate.architecture == "stable_production":
        provider.active_role = DIRECT_ANSWER
        result = TokenEfficientRouter(settings, remote_provider=provider).solve_task(task)
        return str(result.answer), None, result.route
    if candidate.architecture == "direct":
        return direct_answer(provider, task, candidate.roles[DIRECT_ANSWER], DIRECT_ANSWER), None, "direct"
    if candidate.architecture == "semantic_parser":
        graph = semantic_graph(provider, task, candidate.roles[SEMANTIC_PARSER])
        return execute_graph(graph), graph, "semantic_parser_local_executor"
    if candidate.architecture == "category_parser":
        model = candidate.roles.get(f"category:{task.task_type}", candidate.roles[FALLBACK])
        graph = semantic_graph(provider, task, model)
        return execute_graph(graph), graph, "category_parser_local_executor"
    if candidate.architecture == "parser_critic":
        graph = semantic_graph(provider, task, candidate.roles[SEMANTIC_PARSER])
        critique = critique_graph(provider, task, graph, candidate.roles[CRITIC])
        answer = critique.get("final_answer") if critique.get("verdict") == "repair" else graph.get("final_answer")
        merged = {"parser": graph, "critic": critique}
        return execute_graph({"final_answer": answer}), merged, "parser_critic_local_executor"
    if candidate.architecture == "role_probe":
        role = candidate.probe_role
        if role == DIRECT_ANSWER:
            return direct_answer(provider, task, candidate.roles[role], role), None, "role_probe_direct"
        if role == SEMANTIC_PARSER:
            graph = semantic_graph(provider, task, candidate.roles[role])
            return execute_graph(graph), graph, "role_probe_parser"
        if role == CRITIC:
            graph = semantic_graph(provider, task, candidate.roles[SEMANTIC_PARSER])
            critique = critique_graph(provider, task, graph, candidate.roles[role])
            answer = critique.get("final_answer") if critique.get("verdict") == "repair" else graph.get("final_answer")
            return execute_graph({"final_answer": answer}), {"parser": graph, "critic": critique}, "role_probe_critic"
        if role in {VERIFIER, REPAIR}:
            source = direct_answer(provider, task, candidate.roles[DIRECT_ANSWER], DIRECT_ANSWER)
            checked = check_or_repair_answer(provider, task, source, candidate.roles[role], role)
            return execute_graph(checked), {"source_answer": source, role: checked}, f"role_probe_{role}"
        if role == FALLBACK:
            return direct_answer(provider, task, candidate.roles[role], role), None, "role_probe_fallback"
        raise ValueError(f"unknown probe role: {role}")
    if candidate.architecture == "hybrid":
        contract = infer_answer_contract(task)
        local = solve_safe_deterministic(task, contract)
        if local is not None and verify_candidate(task, local, contract).is_valid:
            return str(local.answer), None, "verified_local"
        return direct_answer(provider, task, candidate.roles[FALLBACK], FALLBACK), None, "hybrid_fallback"
    raise ValueError(f"unknown architecture: {candidate.architecture}")


def grade(answer: str, key: dict[str, Any]) -> tuple[bool, list[str]]:
    validators = key.get("validators", [])
    if not validators:
        return grade_public(answer, key)
    reasons: list[str] = []
    passed = True
    for validator in validators:
        result = validate_answer(answer, validator)
        passed &= result.passed
        reasons.extend(result.reasons)
    return passed, reasons


def grade_public(answer: str, key: dict[str, Any]) -> tuple[bool, list[str]]:
    lower = " ".join(answer.casefold().split())
    failures: list[str] = []
    aliases = {
        "emit light": (
            "emit light",
            "emits light",
            "emitted light",
            "emissive",
            "light-emitting",
        ),
        "patterns from data": ("patterns from data", "learns from data"),
        "multilayer neural": (
            "multilayer neural",
            "multi-layered neural",
            "multiple neural layers",
            "neural networks with many layers",
            "many layers",
        ),
        "manually": ("manually", "manual feature", "hand-crafted", "hand-engineered"),
        "nonvolatile": ("nonvolatile", "non-volatile", "retains data"),
        "5 minutes": ("5 minutes", "five minutes", "under 5"),
    }
    for concept in key.get("required", []):
        if not any(term in lower for term in aliases.get(concept, (str(concept).casefold(),))):
            failures.append(f"missing:{concept}")
    for value in key.get("required_numbers", []):
        if str(value) not in answer.replace(",", ""):
            failures.append(f"missing_number:{value}")
    if (labels := key.get("allowed_labels")) and not any(
        str(label).casefold() in lower for label in labels
    ):
        failures.append("wrong_label")
    for group in key.get("required_any_groups", []):
        if not any(str(term).casefold() in lower for term in group):
            failures.append("missing_theme")
    for span, label in key.get("entities", []):
        if str(span).casefold() not in lower or str(label).casefold() not in lower:
            failures.append(f"missing_entity:{span}")
    if count := key.get("bullet_count"):
        bullets = [line for line in answer.splitlines() if line.lstrip().startswith(("-", "*", "•"))]
        if len(bullets) != count:
            failures.append("bullet_count")
    return not failures, failures


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in records:
        grouped.setdefault(str(row["candidate_id"]), []).append(row)
    return {
        candidate_id: {
            "architecture": rows[0]["architecture"],
            "roles": rows[0]["roles"],
            "correct": sum(bool(row["correct"]) for row in rows),
            "total": len(rows),
            "accuracy": sum(bool(row["correct"]) for row in rows) / len(rows),
            "provider_tokens": sum(int(row["provider_tokens"]) for row in rows),
            "accuracy_per_1k_tokens": (
                (sum(bool(row["correct"]) for row in rows) / len(rows)) * 1000
                / max(1, sum(int(row["provider_tokens"]) for row in rows))
            ),
            "latency_ms": round(sum(float(row["latency_ms"]) for row in rows), 3),
            "failures": sum(bool(row["error"]) for row in rows),
            "retries": 0,
        }
        for candidate_id, rows in grouped.items()
    }


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def plan(settings: Settings, stage: str) -> dict[str, Any]:
    registry = runtime_registry(settings)
    matrix = candidate_matrix(registry, stage) if registry.model_ids else []
    return {
        "status": "ready" if registry.model_ids else "blocked_missing_runtime_allowed_models",
        "configuration_class": os.getenv("TOURNAMENT_CONFIGURATION_CLASS", "UNCLASSIFIED_RUNTIME"),
        "runtime_models": [
            {"id": model.model_id, "family": model.family, "capabilities": sorted(model.capabilities)}
            for model in registry.models
        ],
        "provisional_role_assignment": RuntimeArchitectureSelector(registry).assignment(),
        "stage": stage,
        "candidate_count": len(matrix),
        "candidates": [
            {
                "candidate_id": row.candidate_id,
                "architecture": row.architecture,
                "roles": row.roles,
                "probe_role": row.probe_role,
            }
            for row in matrix
        ],
        "budget": {
            "max_calls": MAX_CALLS,
            "max_provider_tokens": MAX_PROVIDER_TOKENS,
            "max_estimated_usd": MAX_ESTIMATED_USD,
        },
    }


def run(args: argparse.Namespace) -> int:
    settings = Settings()
    payload = plan(settings, args.stage)
    write_json(args.output.with_name(args.output.stem + "_plan.json"), payload)
    if payload["status"] != "ready":
        print(json.dumps(payload, sort_keys=True))
        return 2
    if os.getenv("RUN_REAL_RUNTIME_TOURNAMENT") != "1":
        payload["status"] = "dry_run_no_inference"
        write_json(args.output, payload)
        print(json.dumps(payload, sort_keys=True))
        return 0
    if not settings.fireworks_api_key or not settings.fireworks_base_url:
        payload["status"] = "blocked_missing_runtime_credentials"
        write_json(args.output, payload)
        print(json.dumps(payload, sort_keys=True))
        return 2

    runtime, keys = load_rows(args.set_name, pilot=args.pilot)
    if args.skip_pilot:
        if args.pilot:
            raise ValueError("--skip-pilot requires --no-pilot")
        runtime = remove_pilot_rows(runtime, keys)
    registry = runtime_registry(settings)
    candidates = (
        load_candidate_manifest(args.candidate_manifest)
        if args.candidate_manifest is not None
        else candidate_matrix(registry, args.stage)
    )
    allowed = set(registry.model_ids)
    if any(model not in allowed for row in candidates for model in row.roles.values()):
        raise ValueError("candidate manifest contains a model outside runtime ALLOWED_MODELS")
    ledger = CallLedger()
    provider = RecordingProvider(settings, ledger)
    records: list[dict[str, Any]] = []
    for candidate in candidates:
        for raw in runtime:
            task = Task(str(raw["task_id"]), str(raw["prompt"]))
            task.task_type = classify_task(task)
            before = len(ledger.calls)
            started = perf_counter()
            answer = ""
            parser_output: dict[str, Any] | None = None
            route = ""
            error = ""
            try:
                answer, parser_output, route = run_candidate(candidate, task, settings, provider)
            except (RemoteFailure, RuntimeError, ValueError) as exc:
                error = exc.category if isinstance(exc, RemoteFailure) else str(exc)
            task_calls = ledger.calls[before:]
            correct, grade_reasons = grade(answer, keys[task.id])
            records.append(
                {
                    "task_id": task.id,
                    "category": keys[task.id].get("category", "unknown"),
                    "prompt": task.prompt,
                    "expected": keys[task.id].get("validators", keys[task.id]),
                    "candidate_id": candidate.candidate_id,
                    "architecture": candidate.architecture,
                    "roles": candidate.roles,
                    "selected_runtime_models": sorted({row.get("model", "") for row in task_calls if row.get("model")}),
                    "parser_output": parser_output,
                    "final_answer": answer,
                    "correct": correct,
                    "grade_reasons": grade_reasons,
                    "root_cause": "" if correct else (error or ";".join(grade_reasons)),
                    "route": route,
                    "provider_tokens": sum(int(row.get("tokens", {}).get("total", 0)) for row in task_calls),
                    "provider_calls": len(task_calls),
                    "retries": 0,
                    "latency_ms": round((perf_counter() - started) * 1000, 3),
                    "error": error,
                }
            )
            write_json(
                args.output,
                {
                    "status": "in_progress",
                    "configuration_class": payload["configuration_class"],
                    "runtime_models": payload["runtime_models"],
                    "records": records,
                    "summary": summarize(records),
                    "ledger": {
                        "calls": len(ledger.calls),
                        "provider_tokens": ledger.provider_tokens,
                        "input_tokens": ledger.input_tokens,
                        "output_tokens": ledger.output_tokens,
                        "estimated_usd": ledger.estimated_usd,
                        "estimated_remaining_from_six_usd": max(0.0, 6.0 - ledger.estimated_usd),
                    },
                },
            )
    final = json.loads(args.output.read_text(encoding="utf-8"))
    final["status"] = "complete"
    write_json(args.output, final)
    print(json.dumps({"status": "complete", "summary": final["summary"], "ledger": final["ledger"]}, sort_keys=True))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("pilot", "role_screen"), default="pilot")
    parser.add_argument("--set-name", default="set_b_development")
    parser.add_argument("--pilot", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--skip-pilot", action="store_true")
    parser.add_argument("--candidate-manifest", type=Path)
    parser.add_argument("--output", type=Path, default=OUTPUT_ROOT / "pilot.json")
    args = parser.parse_args()
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
