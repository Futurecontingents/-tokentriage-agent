#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.super_router.validators.reference import validate  # noqa: E402
from tokentriage.calibration.precision import precision_coverage_curve  # noqa: E402
from tokentriage.local_engines.candidate import ProofLevel  # noqa: E402
from tokentriage.local_engines.super_router import SuperRouterLocalEngine  # noqa: E402


def percentile(values: list[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, math.ceil(fraction * len(ordered)) - 1)
    return ordered[index]


def target_domain(key: dict[str, Any]) -> str:
    domain = str(key["domain"])
    if domain == "code":
        return str(key.get("subdomain", "code_generation"))
    if domain == "mixed_unknown":
        return "multiple_choice"
    return domain


def classifier_metrics(targets: list[str], predictions: list[str]) -> dict[str, Any]:
    labels = sorted(set(targets) | set(predictions))
    per_label: dict[str, Any] = {}
    precision_values: list[float] = []
    recall_values: list[float] = []
    f1_values: list[float] = []
    confusion = {label: Counter() for label in labels}
    for target, prediction in zip(targets, predictions, strict=True):
        confusion[target][prediction] += 1
    for label in labels:
        tp = sum(t == label and p == label for t, p in zip(targets, predictions, strict=True))
        fp = sum(t != label and p == label for t, p in zip(targets, predictions, strict=True))
        fn = sum(t == label and p != label for t, p in zip(targets, predictions, strict=True))
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        precision_values.append(precision)
        recall_values.append(recall)
        f1_values.append(f1)
        per_label[label] = {"precision": precision, "recall": recall, "f1": f1, "support": targets.count(label)}
    unsafe = sum(t != p and p != "unknown" for t, p in zip(targets, predictions, strict=True))
    return {
        "macro_precision": statistics.fmean(precision_values),
        "macro_recall": statistics.fmean(recall_values),
        "macro_f1": statistics.fmean(f1_values),
        "unsafe_false_route_rate": unsafe / len(targets) if targets else 0.0,
        "per_label": per_label,
        "confusion_matrix": {label: dict(confusion[label]) for label in labels},
    }


def evaluate(
    runtime_path: Path,
    key_path: Path,
    knowledge_db: Path | None,
    limit: int | None,
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    runtime = json.loads(runtime_path.read_text(encoding="utf-8"))
    keys = json.loads(key_path.read_text(encoding="utf-8"))
    if limit is not None:
        runtime = runtime[:limit]
        keys = keys[:limit]
    key_by_id = {str(row["task_id"]): row for row in keys}
    if {str(row["task_id"]) for row in runtime} != set(key_by_id):
        raise ValueError("runtime/key task IDs differ")

    startup = perf_counter()
    engine = SuperRouterLocalEngine(knowledge_db)
    startup_ms = (perf_counter() - startup) * 1000
    accepted = correct = false_accepts = 0
    latencies: list[float] = []
    route_counts = Counter()
    domain_rows: dict[str, Counter[str]] = defaultdict(Counter)
    calibration: list[tuple[float, bool]] = []
    targets: list[str] = []
    predictions: list[str] = []
    public_results: list[dict[str, str]] = []
    for row in runtime:
        key = key_by_id[str(row["task_id"])]
        started = perf_counter()
        result = engine.solve(str(row["prompt"]))
        latencies.append((perf_counter() - started) * 1000)
        prediction = result.classification.primary
        target = target_domain(key)
        targets.append(target)
        predictions.append(prediction)
        can_accept = (
            result.verification.is_valid
            and result.candidate.consumed_input
            and result.candidate.proof_level in {ProofLevel.EXACT, ProofLevel.CHECKED, ProofLevel.STRUCTURAL}
        )
        candidate_answer = result.candidate.answer if can_accept else ""
        is_correct = can_accept and validate(candidate_answer, key)
        route = result.candidate.source if can_accept else "abstain"
        route_counts[route] += 1
        domain = str(key["domain"])
        domain_rows[domain]["total"] += 1
        if can_accept:
            accepted += 1
            domain_rows[domain]["accepted"] += 1
            correct += is_correct
            domain_rows[domain]["correct"] += is_correct
            false_accepts += not is_correct
            domain_rows[domain]["false_accepts"] += not is_correct
            calibration.append((result.candidate.confidence, bool(is_correct)))
        public_results.append({"task_id": str(row["task_id"]), "answer": str(candidate_answer)})
    engine.close()

    per_domain = {}
    for domain, counts in sorted(domain_rows.items()):
        domain_accepted = counts["accepted"]
        per_domain[domain] = {
            **counts,
            "coverage": domain_accepted / counts["total"],
            "accepted_precision": counts["correct"] / domain_accepted if domain_accepted else 1.0,
        }
    report = {
        "task_count": len(runtime),
        "strict_correct": correct,
        "accuracy": correct / len(runtime) if runtime else 0.0,
        "local_accepted": accepted,
        "local_coverage": accepted / len(runtime) if runtime else 0.0,
        "local_accepted_precision": correct / accepted if accepted else 1.0,
        "false_accepts": false_accepts,
        "abstentions": len(runtime) - accepted,
        "remote_calls": 0,
        "provider_tokens": 0,
        "route_counts": dict(route_counts),
        "per_domain": per_domain,
        "classifier": classifier_metrics(targets, predictions),
        "calibration_curve": [asdict(point) for point in precision_coverage_curve(calibration)],
        "startup_ms": startup_ms,
        "p50_latency_ms": percentile(latencies, 0.50),
        "p95_latency_ms": percentile(latencies, 0.95),
        "wall_time_ms": sum(latencies),
        "knowledge_database_bytes": knowledge_db.stat().st_size if knowledge_db else 0,
    }
    return report, public_results


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate proof-gated super-router local tiers")
    parser.add_argument("--runtime", type=Path, default=ROOT / "benchmarks/super_router/runtime/validation.json")
    parser.add_argument("--key", type=Path, default=ROOT / "benchmarks/super_router/validation/key.json")
    parser.add_argument("--knowledge-db", type=Path, default=ROOT / "knowledge/normalized/super_router.sqlite")
    parser.add_argument("--no-knowledge", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "output/super_router_validation_report.json")
    parser.add_argument("--results", type=Path, default=ROOT / "output/super_router_validation_results.json")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    if "sealed" in {part.casefold() for part in args.runtime.parts + args.key.parts}:
        raise ValueError("sealed evaluation requires the frozen one-pass tournament runner")
    report, results = evaluate(
        args.runtime,
        args.key,
        None if args.no_knowledge else args.knowledge_db,
        args.limit,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    args.results.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
