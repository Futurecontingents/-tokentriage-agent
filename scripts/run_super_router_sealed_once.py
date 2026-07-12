#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.super_router.validators.reference import validate  # noqa: E402
from tokentriage.local_engines.candidate import ProofLevel  # noqa: E402
from tokentriage.local_engines.super_router import SuperRouterLocalEngine  # noqa: E402

RUNTIME = ROOT / "benchmarks/super_router/runtime/sealed.json"
KEY = ROOT / "benchmarks/super_router/sealed/key.json"
CANDIDATES = ROOT / "configs/super_router/candidates.json"
KNOWLEDGE = ROOT / "knowledge/normalized/super_router.sqlite"
OUTPUT_DIR = ROOT / "output/super_router_sealed"
LEDGER = ROOT / "research/data/super_router_sealed_ledger.jsonl"
REPORT = ROOT / "reports/super_router_sealed_aggregate.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(runtime: list[dict[str, str]], knowledge: Path | None) -> list[dict[str, str]]:
    engine = SuperRouterLocalEngine(knowledge)
    output: list[dict[str, str]] = []
    for row in runtime:
        result = engine.solve(row["prompt"])
        accepted = (
            result.verification.is_valid
            and result.candidate.consumed_input
            and result.candidate.proof_level
            in {ProofLevel.EXACT, ProofLevel.CHECKED, ProofLevel.STRUCTURAL}
        )
        answer = result.candidate.answer if accepted else ""
        output.append({"task_id": row["task_id"], "answer": str(answer)})
    engine.close()
    return output


def grade(
    outputs: list[dict[str, str]], keys: list[dict[str, Any]]
) -> tuple[dict[str, Any], dict[str, bool]]:
    key_by_id = {str(row["task_id"]): row for row in keys}
    correctness: dict[str, bool] = {}
    domains: dict[str, Counter[str]] = defaultdict(Counter)
    accepted = 0
    for row in outputs:
        key = key_by_id[row["task_id"]]
        nonempty = row["answer"] != ""
        correct = nonempty and validate(row["answer"], key)
        correctness[row["task_id"]] = bool(correct)
        domain = str(key["domain"])
        domains[domain]["total"] += 1
        domains[domain]["accepted"] += nonempty
        domains[domain]["correct"] += correct
        domains[domain]["false_accepts"] += nonempty and not correct
        accepted += nonempty
    total = len(outputs)
    correct_count = sum(correctness.values())
    return (
        {
            "tasks": total,
            "correct": correct_count,
            "accuracy": correct_count / total,
            "local_accepted": accepted,
            "local_coverage": accepted / total,
            "accepted_precision": correct_count / accepted if accepted else 1.0,
            "false_accepts": accepted - correct_count,
            "remote_calls": 0,
            "provider_tokens": 0,
            "per_domain": {domain: dict(counts) for domain, counts in sorted(domains.items())},
        },
        correctness,
    )


def exact_mcnemar(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, value) for value in range(min(b, c) + 1)) / (2**n)
    return min(1.0, 2.0 * tail)


def bootstrap_interval(values: list[float], *, seed: int, samples: int = 2_000) -> list[float]:
    rng = random.Random(seed)
    if not values:
        return [0.0, 0.0]
    estimates = []
    for _ in range(samples):
        estimates.append(sum(rng.choice(values) for _ in values) / len(values))
    estimates.sort()
    return [estimates[int(samples * 0.025)], estimates[min(samples - 1, int(samples * 0.975))]]


def paired_statistics(
    first: dict[str, bool], second: dict[str, bool], keys: list[dict[str, Any]]
) -> dict[str, Any]:
    ids = [str(row["task_id"]) for row in keys]
    wrong_to_correct = sum(not first[item] and second[item] for item in ids)
    correct_to_wrong = sum(first[item] and not second[item] for item in ids)
    deltas = [float(second[item]) - float(first[item]) for item in ids]
    families: dict[str, list[float]] = defaultdict(list)
    key_by_id = {str(row["task_id"]): row for row in keys}
    for item, delta in zip(ids, deltas, strict=True):
        families[str(key_by_id[item]["family_id"])].append(delta)
    family_means = [sum(values) / len(values) for values in families.values()]
    return {
        "wrong_to_correct": wrong_to_correct,
        "correct_to_wrong": correct_to_wrong,
        "unchanged": len(ids) - wrong_to_correct - correct_to_wrong,
        "net_gain": wrong_to_correct - correct_to_wrong,
        "exact_mcnemar_p": exact_mcnemar(correct_to_wrong, wrong_to_correct),
        "paired_bootstrap_accuracy_delta_95ci": bootstrap_interval(
            deltas, seed=20260712
        ),
        "family_bootstrap_accuracy_delta_95ci": bootstrap_interval(
            family_means, seed=20260713
        ),
    }


def main() -> int:
    if LEDGER.exists():
        raise RuntimeError("sealed ledger already exists; rerun is forbidden")
    candidates = json.loads(CANDIDATES.read_text(encoding="utf-8"))
    if candidates.get("status") != "frozen_for_one_pass_local_seal":
        raise RuntimeError("candidate manifest is not frozen")
    if sha256(RUNTIME) != candidates.get("sealed_runtime_sha256"):
        raise RuntimeError("sealed runtime hash mismatch")
    if sha256(KEY) != candidates.get("sealed_key_sha256"):
        raise RuntimeError("sealed key hash mismatch")
    runtime = json.loads(RUNTIME.read_text(encoding="utf-8"))
    if any(set(row) != {"task_id", "prompt"} for row in runtime):
        raise RuntimeError("sealed runtime contains non-public fields")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "S1": execute(runtime, None),
        "S2": execute(runtime, KNOWLEDGE),
    }
    for candidate, rows in outputs.items():
        path = OUTPUT_DIR / f"{candidate}.json"
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # External grading begins only after every frozen finalist output is durable.
    keys = json.loads(KEY.read_text(encoding="utf-8"))
    aggregates: dict[str, Any] = {}
    correctness: dict[str, dict[str, bool]] = {}
    for candidate, rows in outputs.items():
        aggregates[candidate], correctness[candidate] = grade(rows, keys)
    report = {
        "status": "SEALED_RUN_COMPLETE",
        "runtime_sha256": sha256(RUNTIME),
        "key_sha256": sha256(KEY),
        "candidate_manifest_sha256": sha256(CANDIDATES),
        "knowledge_sha256": sha256(KNOWLEDGE),
        "candidates": aggregates,
        "paired_S1_to_S2": paired_statistics(correctness["S1"], correctness["S2"], keys),
        "unavailable_candidates": {
            candidate: "missing injected remote authorization/configuration"
            for candidate in ("S0", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10")
        },
    }
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    ledger = {
        "event": "one_pass_local_sealed_bundle_completed",
        "runtime_sha256": report["runtime_sha256"],
        "key_sha256": report["key_sha256"],
        "candidate_manifest_sha256": report["candidate_manifest_sha256"],
        "finalists": ["S1", "S2"],
        "remote_calls": 0,
        "provider_tokens": 0,
        "aggregate_report": str(REPORT.relative_to(ROOT)),
    }
    LEDGER.write_text(json.dumps(ledger, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
