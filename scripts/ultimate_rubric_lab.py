from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import resource
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.benchmark_validators import validate_answer  # noqa: E402
from tokentriage.config import Settings  # noqa: E402
from tokentriage.features import classify_task  # noqa: E402
from tokentriage.providers.fireworks import FireworksProvider, RemoteFailure  # noqa: E402
from tokentriage.response_parser import parse_response  # noqa: E402
from tokentriage.schemas import Task  # noqa: E402

POLICIES = {
    "CONTROL": (
        "Solve the task exactly as requested. Return only the final answer in the requested "
        "format. Do not include explanations, reasoning, Markdown, or extra fields."
    ),
    "CONTROL_KIMI": (
        "Solve the task, silently verify the answer against every explicit requirement, then "
        "return only the final answer with no reasoning or extra text."
    ),
    "P0": "Solve the task exactly as requested.",
    "P1": "Answer every requested part and follow all explicit format constraints.",
    "P2": (
        "Answer every requested part. Include a concise explanation only when requested. "
        "Follow labels, units, limits, ordering, and output format exactly."
    ),
    "P3": "Silently verify completeness and formatting, then return only the requested answer.",
    "P4_factual": (
        "Answer every explicit sub-question in 1-3 concise sentences. Include a brief "
        "explanation when requested."
    ),
    "P4_math": (
        "Give every requested result with units and concise calculations for multi-step work."
    ),
    "P4_sentiment": (
        "Use a prompt-permitted label and the requested one-sentence reason. Acknowledge "
        "both positive and negative evidence when present."
    ),
    "P4_summarization": (
        "Obey sentence, bullet, and word limits exactly while covering every requested theme."
    ),
    "P4_ner": (
        "Extract every requested source-grounded entity in source order with exact labels; "
        "do not invent entities."
    ),
    "P4_code": (
        "Preserve the exact signature and output contract. Return no prose when code-only "
        "or JSON-only output is requested."
    ),
    "P4_logic": "Give the direct conclusion and a brief justification only when requested.",
}

COST_PER_MILLION_USD = 4.0


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def append_jsonl(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=False, sort_keys=True) + "\n")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalized(text: Any) -> str:
    return re.sub(r"\s+", " ", str(text).strip().lower())


def sentence_count(text: str) -> int:
    stripped = re.sub(r"(?:^|\n)\s*[-*•]\s+", " ", text.strip())
    return len([part for part in re.split(r"(?<=[.!?])(?:[\"']?)(?:\s+|$)", stripped) if part.strip()])


def bullets(text: str) -> list[str]:
    return [
        match.group(1).strip()
        for line in text.splitlines()
        if (match := re.match(r"^\s*(?:[-*•]|\d+[.)])\s+(.+)$", line))
    ]


def concept_present(answer: str, concept: str) -> bool:
    variants: dict[str, tuple[str, ...]] = {
        "emit light": ("emit light", "emits light", "emitted light", "light-emitting"),
        "patterns from data": ("patterns from data", "learns from data", "learn patterns"),
        "multilayer neural": (
            "multilayer neural",
            "multi-layer neural",
            "multiple neural layers",
            "neural networks with many layers",
            "multiple layers of interconnected",
        ),
        "automatically": ("automatically", "automatic feature", "learns features"),
        "manually": ("manually", "manual feature", "hand-engineered"),
        "temporary": ("temporary", "active memory", "working memory"),
        "nonvolatile": ("nonvolatile", "non-volatile", "retains data"),
        "5 minutes": ("5 minutes", "five minutes", "under 5", "quick setup", "quickly set up"),
        "late": ("late", "delivery issue", "delivery delay"),
        "damaged": ("damaged", "packaging issue", "damaged packaging"),
        "worked": ("worked", "product performance", "item performance"),
        "support": ("support", "resolution", "resolved"),
        "dented": ("dented", "packaging issue", "box issue"),
        "flawless": ("flawless", "device performance", "product performance"),
        "fast refund": ("fast refund", "prompt refund", "quick refund"),
    }
    return any(value in normalized(answer) for value in variants.get(concept, (normalized(concept),)))


def grade(answer: Any, rubric: dict[str, Any]) -> dict[str, Any]:
    text = str(answer or "").strip()
    lower = normalized(text)
    failures: list[str] = []
    dimensions = {name: True for name in rubric.get("dimensions", [])}
    if not text:
        failures.append("empty_answer")
        for name in dimensions:
            dimensions[name] = False
        return {"passed": False, "dimensions": dimensions, "failures": failures}

    if validator := rubric.get("validator"):
        verdict = validate_answer(answer, validator)
        if not verdict.passed:
            failures.extend(f"semantic_error:{reason}" for reason in verdict.reasons)
            dimensions["semantic"] = False

    for concept in rubric.get("required", []):
        if not concept_present(text, str(concept)):
            failures.append(f"missing_subpart:{concept}")
            dimensions["completeness"] = False
            dimensions["semantic"] = False
    numeric_variants = {"1.875": ("1.875", "1 7/8", "15/8")}
    for value in rubric.get("required_numbers", []):
        if not any(
            variant in lower.replace(",", "")
            for variant in numeric_variants.get(str(value), (str(value).lower(),))
        ):
            failures.append(f"missing_numeric_output:{value}")
            dimensions["semantic"] = False
            dimensions["completeness"] = False
    if rubric.get("require_calculation") and not re.search(r"[+×*/=−-]|\b(is|equals?)\b", text):
        failures.append("explanation_omitted")
        dimensions["explanation"] = False
    allowed = rubric.get("allowed_labels")
    if allowed:
        label_text = re.sub(r"[*_#`]", "", lower)
        label_match = re.search(
            r"(?:^|sentiment\s*[:=-]?\s*)(positive|negative|neutral|mixed)\b", label_text
        )
        found_label = label_match.group(1) if label_match else ""
        if found_label not in allowed:
            failures.append("wrong_label")
            dimensions["semantic"] = False
    required_groups = rubric.get("required_any_groups", [])
    for group in required_groups:
        if not any(normalized(term) in lower for term in group):
            failures.append("missing_theme:" + "/".join(group))
            dimensions["semantic"] = False
            dimensions["completeness"] = False
    expected_sentences = rubric.get("sentence_count")
    if expected_sentences is not None and sentence_count(text) != expected_sentences:
        failures.append(f"sentence_count:{sentence_count(text)}!={expected_sentences}")
        dimensions["format"] = False
    expected_bullets = rubric.get("bullet_count")
    found_bullets = bullets(text)
    if expected_bullets is not None and len(found_bullets) != expected_bullets:
        failures.append(f"bullet_count:{len(found_bullets)}!={expected_bullets}")
        dimensions["format"] = False
    max_words = rubric.get("max_words_per_bullet")
    if max_words is not None and any(len(re.findall(r"\b[\w'-]+\b", item)) > max_words for item in found_bullets):
        failures.append("bullet_word_limit")
        dimensions["constraint"] = False
    entities = rubric.get("entities", [])
    last_position = -1
    for span, label in entities:
        span_position = lower.find(normalized(span))
        label_position = lower.find(normalized(label))
        if span_position < 0:
            failures.append(f"entity_omission:{span}")
            dimensions["entity"] = False
            dimensions["completeness"] = False
        elif label_position < 0:
            failures.append(f"wrong_entity_label:{span}")
            dimensions["entity"] = False
            dimensions["semantic"] = False
        elif span_position < last_position:
            failures.append(f"entity_order:{span}")
            dimensions["format"] = False
        last_position = max(last_position, span_position)
    return {"passed": not failures, "dimensions": dimensions, "failures": failures}


def provider_for(model: str) -> FireworksProvider:
    settings = Settings()
    settings.allowed_models = (model,)
    settings.fireworks_model = model
    settings.model_registry_path = None
    return FireworksProvider(settings)


def resolve_policy(policy: str, category: str) -> str:
    if policy != "P4":
        return POLICIES[policy]
    normalized_category = "code" if category.startswith("code") else category
    return POLICIES.get(f"P4_{normalized_category}", POLICIES["P2"])


def budget_paths() -> tuple[Path, Path]:
    root = Path(os.environ.get("ULTIMATE_OUTPUT", "output/ultimate_token"))
    return root / "budget.json", root / "experiment_ledger.jsonl"


def current_budget() -> dict[str, Any]:
    budget_path, _ = budget_paths()
    if budget_path.exists():
        return load_json(budget_path)
    return {
        "preferred_usd": 5.0,
        "hard_ceiling_usd": 8.0,
        "max_calls": 800,
        "max_provider_tokens": 2_000_000,
        "max_long_context_tokens": 300_000,
        "actual_calls": 0,
        "actual_provider_tokens": 0,
        "estimated_cost_usd": 0.0,
        "long_context_tokens": 0,
    }


def plan_batch(args: argparse.Namespace, count: int, estimated_prompt_tokens: int) -> dict[str, Any]:
    budget_path, ledger_path = budget_paths()
    budget = current_budget()
    estimated_tokens = count * (estimated_prompt_tokens + args.max_tokens)
    estimated_cost = estimated_tokens / 1_000_000 * COST_PER_MILLION_USD
    if budget["actual_calls"] + count > budget["max_calls"]:
        raise RuntimeError("call ceiling would be exceeded")
    if budget["actual_provider_tokens"] + estimated_tokens > budget["max_provider_tokens"]:
        raise RuntimeError("provider-token ceiling would be exceeded")
    if budget["estimated_cost_usd"] + estimated_cost > budget["hard_ceiling_usd"]:
        raise RuntimeError("hard monetary ceiling would be exceeded")
    entry = {
        "record_type": "planned",
        "hypothesis": args.hypothesis,
        "candidate": args.candidate,
        "dataset": args.dataset,
        "model": args.model_map or args.model,
        "prompt": args.policy,
        "token_cap": args.max_tokens,
        "estimated_calls": count,
        "estimated_prompt_tokens": count * estimated_prompt_tokens,
        "estimated_completion_tokens": count * args.max_tokens,
        "estimated_cost": round(estimated_cost, 6),
        "actual_calls": None,
        "actual_tokens": None,
        "accuracy": None,
        "wrong_to_correct": None,
        "correct_to_wrong": None,
        "decision": "planned_within_budget",
    }
    append_jsonl(ledger_path, entry)
    write_json(budget_path, budget)
    return entry


def run_remote(args: argparse.Namespace) -> dict[str, Any]:
    runtime = load_json(args.runtime)
    rubrics = {row["task_id"]: row for row in load_json(args.rubric)}
    if args.limit:
        runtime = runtime[: args.limit]
    model_map = json.loads(args.model_map) if args.model_map else {}
    policy_map = json.loads(args.policy_map) if args.policy_map else {}
    plan_batch(args, len(runtime), args.estimated_prompt_tokens)
    clients: dict[str, FireworksProvider] = {}
    rows: list[dict[str, Any]] = []
    for task_row in runtime:
        rubric = rubrics[task_row["task_id"]]
        category = str(rubric.get("category", "unknown"))
        model = str(model_map.get(category, args.model))
        client = clients.setdefault(model, provider_for(model))
        selected_policy = str(policy_map.get(category, args.policy))
        instruction = resolve_policy(selected_policy, category)
        started = perf_counter()
        answer: Any = ""
        usage: dict[str, Any] = {}
        finish_reason = ""
        error = ""
        try:
            content, usage, diagnostics = client.chat_completion(
                model=model,
                messages=[
                    {"role": "system", "content": instruction},
                    {"role": "user", "content": task_row["prompt"]},
                ],
                max_tokens=args.max_tokens,
                response_format=False,
                reasoning_effort="none",
                temperature=0,
            )
            answer = parse_response(content).answer
            finish_reason = str(diagnostics.get("finish_reason", ""))
        except RemoteFailure as exc:
            error = exc.category
        rows.append(
            {
                "task_id": task_row["task_id"],
                "category": category,
                "model": model,
                "policy": selected_policy,
                "compact_prompt": instruction,
                "answer": answer,
                "usage": usage,
                "finish_reason": finish_reason,
                "error": error,
                "latency_ms": round((perf_counter() - started) * 1000, 3),
                "grade": grade(answer, rubric),
            }
        )
        write_json(args.output, {"records": rows})
    calls = len(rows)
    tokens = sum(int(row["usage"].get("total_tokens", 0) or 0) for row in rows)
    correct = sum(int(row["grade"]["passed"]) for row in rows)
    dimensions: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        for dimension, passed in row["grade"]["dimensions"].items():
            dimensions[dimension]["total"] += 1
            dimensions[dimension]["passed"] += int(passed)
    summary = {
        "candidate": args.candidate,
        "dataset": args.dataset,
        "calls": calls,
        "provider_tokens": tokens,
        "correct": correct,
        "total": len(rows),
        "rubric_accuracy": correct / len(rows) if rows else 0.0,
        "errors": sum(bool(row["error"]) for row in rows),
        "truncations": sum(row["finish_reason"].lower() in {"length", "max_tokens"} for row in rows),
        "p50_latency_ms": median([row["latency_ms"] for row in rows]) if rows else 0.0,
        "dimensions": {
            name: {"passed": counts["passed"], "total": counts["total"]}
            for name, counts in sorted(dimensions.items())
        },
        "records": rows,
    }
    write_json(args.output, summary)
    budget_path, ledger_path = budget_paths()
    budget = current_budget()
    budget["actual_calls"] += calls
    budget["actual_provider_tokens"] += tokens
    actual_cost = tokens / 1_000_000 * COST_PER_MILLION_USD
    budget["estimated_cost_usd"] = round(budget["estimated_cost_usd"] + actual_cost, 6)
    write_json(budget_path, budget)
    append_jsonl(
        ledger_path,
        {
            "record_type": "completed",
            "hypothesis": args.hypothesis,
            "candidate": args.candidate,
            "dataset": args.dataset,
            "model": args.model_map or args.model,
            "prompt": args.policy_map or args.policy,
            "token_cap": args.max_tokens,
            "estimated_calls": calls,
            "estimated_cost": round(actual_cost, 6),
            "actual_calls": calls,
            "actual_tokens": tokens,
            "accuracy": summary["rubric_accuracy"],
            "wrong_to_correct": None,
            "correct_to_wrong": None,
            "decision": args.decision,
        },
    )
    return summary


def report_hashes(args: argparse.Namespace) -> dict[str, str]:
    paths = [args.runtime, args.rubric]
    if args.tasks:
        paths.append(args.tasks)
    hashes = {str(path): sha256(path) for path in paths}
    write_json(args.output, hashes)
    return hashes


def peak_rss_bytes() -> int:
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def file_sha256_stream(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run_local(args: argparse.Namespace) -> dict[str, Any]:
    from llama_cpp import Llama

    runtime = load_json(args.runtime)
    rubrics = {row["task_id"]: row for row in load_json(args.rubric)}
    if args.limit:
        runtime = runtime[: args.limit]
    load_started = perf_counter()
    llm = Llama(
        model_path=str(args.model_path),
        n_ctx=args.n_ctx,
        n_threads=args.threads,
        verbose=False,
    )
    load_seconds = perf_counter() - load_started
    rss_after_load = peak_rss_bytes()
    records: list[dict[str, Any]] = []
    for task_row in runtime:
        rubric = rubrics[task_row["task_id"]]
        category = str(rubric.get("category", "unknown"))
        instruction = resolve_policy(args.policy, category)
        started = perf_counter()
        answer: Any = ""
        error = ""
        completion_tokens = 0
        try:
            response = llm.create_chat_completion(
                messages=[
                    {"role": "system", "content": instruction},
                    {"role": "user", "content": task_row["prompt"]},
                ],
                temperature=0.0,
                top_p=1.0,
                seed=47,
                max_tokens=args.max_tokens,
            )
            choice = response.get("choices", [{}])[0]
            message = choice.get("message", {}) if isinstance(choice, dict) else {}
            answer = parse_response(str(message.get("content", ""))).answer
            completion_tokens = int(response.get("usage", {}).get("completion_tokens", 0) or 0)
        except Exception as exc:  # noqa: BLE001 - feasibility benchmark records failures
            error = type(exc).__name__
        records.append(
            {
                "task_id": task_row["task_id"],
                "category": category,
                "answer": answer,
                "error": error,
                "completion_tokens": completion_tokens,
                "latency_ms": round((perf_counter() - started) * 1000, 3),
                "grade": grade(answer, rubric),
            }
        )
        write_json(args.output, {"records": records})
    correct = sum(int(row["grade"]["passed"]) for row in records)
    total_seconds = sum(row["latency_ms"] for row in records) / 1000
    summary = {
        "candidate": args.candidate,
        "dataset": args.dataset,
        "model_path": str(args.model_path),
        "model_sha256": file_sha256_stream(args.model_path),
        "weight_bytes": args.model_path.stat().st_size,
        "load_seconds": round(load_seconds, 4),
        "rss_after_load_bytes": rss_after_load,
        "peak_rss_bytes": peak_rss_bytes(),
        "threads": args.threads,
        "n_ctx": args.n_ctx,
        "max_tokens": args.max_tokens,
        "correct": correct,
        "total": len(records),
        "rubric_accuracy": correct / len(records) if records else 0.0,
        "errors": Counter(row["error"] or "none" for row in records),
        "p50_latency_ms": median([row["latency_ms"] for row in records]) if records else 0.0,
        "total_inference_seconds": round(total_seconds, 3),
        "tokens_per_second": round(
            sum(row["completion_tokens"] for row in records) / total_seconds
            if total_seconds
            else 0.0,
            3,
        ),
        "records": records,
    }
    summary["errors"] = dict(summary["errors"])
    write_json(args.output, summary)
    _, ledger_path = budget_paths()
    append_jsonl(
        ledger_path,
        {
            "record_type": "completed_local",
            "hypothesis": args.hypothesis,
            "candidate": args.candidate,
            "dataset": args.dataset,
            "model": str(args.model_path),
            "prompt": args.policy,
            "token_cap": args.max_tokens,
            "estimated_calls": 0,
            "estimated_cost": 0.0,
            "actual_calls": 0,
            "actual_tokens": 0,
            "accuracy": summary["rubric_accuracy"],
            "wrong_to_correct": None,
            "correct_to_wrong": None,
            "decision": args.decision,
        },
    )
    return summary


def run_python(args: argparse.Namespace) -> dict[str, Any]:
    from tokentriage.answer_contract import infer_answer_contract
    from tokentriage.local_solvers.deterministic import solve_safe_deterministic

    runtime = load_json(args.runtime)
    rubrics = {row["task_id"]: row for row in load_json(args.rubric)}
    records: list[dict[str, Any]] = []
    for task_row in runtime:
        task = Task(str(task_row["task_id"]), str(task_row["prompt"]))
        task.task_type = classify_task(task)
        contract = infer_answer_contract(task)
        started = perf_counter()
        candidate = solve_safe_deterministic(task, contract)
        answer = candidate.answer if candidate is not None else ""
        rubric = rubrics[task.id]
        verdict = grade(answer, rubric) if candidate is not None else {
            "passed": False,
            "dimensions": {name: False for name in rubric.get("dimensions", [])},
            "failures": ["abstain"],
        }
        metadata = dict(candidate.metadata) if candidate is not None else {}
        records.append(
            {
                "task_id": task.id,
                "category": rubric.get("category", "unknown"),
                "task_type": task.task_type,
                "accepted": candidate is not None,
                "answer": answer,
                "solver": candidate.source if candidate is not None else "abstain",
                "confidence": candidate.confidence if candidate is not None else 0.0,
                "proof": {
                    "solver": candidate.source if candidate is not None else "",
                    "input_fully_consumed": bool(
                        metadata.get("entire_input_consumed", metadata.get("input_fully_consumed", False))
                    ),
                    "all_constraints_verified": bool(metadata.get("safe_proof", False)),
                    "answer_unique": bool(metadata.get("safe_proof", False)),
                    "contract_valid": candidate is not None,
                },
                "grade": verdict,
                "latency_ms": round((perf_counter() - started) * 1000, 3),
            }
        )
    accepted = [row for row in records if row["accepted"]]
    correct = sum(int(row["grade"]["passed"]) for row in accepted)
    by_category: dict[str, Counter[str]] = defaultdict(Counter)
    for row in records:
        bucket = by_category[str(row["category"])]
        bucket["total"] += 1
        bucket["accepted"] += int(row["accepted"])
        bucket["correct"] += int(row["accepted"] and row["grade"]["passed"])
    summary = {
        "candidate": args.candidate,
        "dataset": args.dataset,
        "total": len(records),
        "accepted": len(accepted),
        "coverage": len(accepted) / len(records) if records else 0.0,
        "accepted_correct": correct,
        "precision": correct / len(accepted) if accepted else 0.0,
        "false_accepts": len(accepted) - correct,
        "by_category": {name: dict(values) for name, values in sorted(by_category.items())},
        "records": records,
    }
    write_json(args.output, summary)
    _, ledger_path = budget_paths()
    append_jsonl(
        ledger_path,
        {
            "record_type": "completed_python",
            "hypothesis": args.hypothesis,
            "candidate": args.candidate,
            "dataset": args.dataset,
            "model": "python_deterministic",
            "prompt": "none",
            "token_cap": 0,
            "estimated_calls": 0,
            "estimated_cost": 0.0,
            "actual_calls": 0,
            "actual_tokens": 0,
            "accuracy": summary["precision"],
            "wrong_to_correct": None,
            "correct_to_wrong": None,
            "decision": args.decision,
        },
    )
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    remote = subparsers.add_parser("run-remote")
    remote.add_argument("--runtime", type=Path, required=True)
    remote.add_argument("--rubric", type=Path, required=True)
    remote.add_argument("--dataset", required=True)
    remote.add_argument("--candidate", required=True)
    remote.add_argument("--model", required=True)
    remote.add_argument("--model-map", default="")
    remote.add_argument(
        "--policy",
        choices=("CONTROL", "CONTROL_KIMI", "P0", "P1", "P2", "P3", "P4"),
        default="P0",
    )
    remote.add_argument("--policy-map", default="")
    remote.add_argument("--max-tokens", type=int, default=180)
    remote.add_argument("--estimated-prompt-tokens", type=int, default=300)
    remote.add_argument("--limit", type=int, default=0)
    remote.add_argument("--hypothesis", default="rubric-aware compact prompt improves completeness")
    remote.add_argument("--decision", default="measured")
    remote.add_argument("--output", type=Path, required=True)
    hashes = subparsers.add_parser("hashes")
    hashes.add_argument("--tasks", type=Path)
    hashes.add_argument("--runtime", type=Path, required=True)
    hashes.add_argument("--rubric", type=Path, required=True)
    hashes.add_argument("--output", type=Path, required=True)
    local = subparsers.add_parser("run-local")
    local.add_argument("--runtime", type=Path, required=True)
    local.add_argument("--rubric", type=Path, required=True)
    local.add_argument("--dataset", required=True)
    local.add_argument("--candidate", required=True)
    local.add_argument("--model-path", type=Path, required=True)
    local.add_argument("--policy", choices=("P0", "P1", "P2", "P3", "P4"), default="P2")
    local.add_argument("--max-tokens", type=int, default=180)
    local.add_argument("--n-ctx", type=int, default=2048)
    local.add_argument("--threads", type=int, default=2)
    local.add_argument("--limit", type=int, default=0)
    local.add_argument("--hypothesis", default="local model can selectively solve easy rubric tasks")
    local.add_argument("--decision", default="local_screen")
    local.add_argument("--output", type=Path, required=True)
    python_parser = subparsers.add_parser("run-python")
    python_parser.add_argument("--runtime", type=Path, required=True)
    python_parser.add_argument("--rubric", type=Path, required=True)
    python_parser.add_argument("--dataset", required=True)
    python_parser.add_argument("--candidate", default="proof-backed-python")
    python_parser.add_argument("--hypothesis", default="proof-backed deterministic coverage saves remote calls safely")
    python_parser.add_argument("--decision", default="python_screen")
    python_parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "run-remote":
        payload = run_remote(args)
        print(json.dumps({key: payload[key] for key in ("candidate", "correct", "total", "rubric_accuracy", "calls", "provider_tokens")}, sort_keys=True))
    elif args.command == "run-local":
        payload = run_local(args)
        print(json.dumps({key: payload[key] for key in ("candidate", "correct", "total", "rubric_accuracy", "peak_rss_bytes", "total_inference_seconds")}, sort_keys=True))
    elif args.command == "run-python":
        payload = run_python(args)
        print(json.dumps({key: payload[key] for key in ("candidate", "accepted", "total", "coverage", "precision", "false_accepts")}, sort_keys=True))
    else:
        print(json.dumps(report_hashes(args), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
