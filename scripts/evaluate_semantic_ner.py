#!/usr/bin/env python3
"""Evaluator-only scoring for manually reviewed semantic NER fixtures."""

# ruff: noqa: E402

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.schemas import Task
from tokentriage.semantic_ner import analyze_ner_task, verify_ner_answer


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate source-grounded semantic NER")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    raw = json.loads(args.input.read_text(encoding="utf-8"))
    tasks = raw.get("tasks") if isinstance(raw, dict) else None
    if not isinstance(tasks, list) or not all(isinstance(item, dict) for item in tasks):
        raise ValueError("semantic NER fixture requires an object with a tasks list")
    records = [evaluate_record(item) for item in tasks]
    summary = summarize(records)
    payload = {
        "fixture": str(args.input),
        "fixture_sha256": hashlib.sha256(args.input.read_bytes()).hexdigest(),
        "manifest": raw.get("manifest", {}),
        "records": records,
        "summary": summary,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


def evaluate_record(raw: dict[str, Any]) -> dict[str, Any]:
    task = Task(id=str(raw["task_id"]), prompt=str(raw["prompt"]), task_type="unknown")
    result = analyze_ner_task(task)
    verification = verify_ner_answer(task, result.candidate_answer, result)
    expected = raw.get("expected_answer")
    strict_correct = result.candidate_answer == expected if raw.get("supported_expected") else None
    return {
        "task_id": task.id,
        "template_family": str(raw.get("template_family", "")),
        "recognized_expected": bool(raw.get("recognition_expected")),
        "recognized": result.recognized,
        "supported_expected": bool(raw.get("supported_expected")),
        "supported": result.supported,
        "verified": verification.verified,
        "strict_correct": strict_correct,
        "failure_reasons": list(result.failure_reasons),
        "verification_reasons": list(verification.failure_reasons),
        "route_name": result.route_name,
        "runtime_ms": result.runtime_ms,
    }


def summarize(records: list[dict[str, Any]]) -> dict[str, object]:
    expected_recognized = [record for record in records if record["recognized_expected"]]
    actual_recognized = [record for record in records if record["recognized"]]
    true_positive = sum(record["recognized"] for record in expected_recognized)
    false_positive = sum(not record["recognized_expected"] for record in actual_recognized)
    false_negative = sum(not record["recognized"] for record in expected_recognized)
    supported = [record for record in records if record["supported_expected"]]
    exact = sum(record["strict_correct"] is True for record in supported)
    false_accepts = sum(
        record["supported"] and record["verified"] and not record["supported_expected"]
        for record in records
    )
    false_rejects = sum(
        record["supported_expected"] and not (record["supported"] and record["verified"])
        for record in records
    )
    return {
        "tasks": len(records),
        "recognition_precision": true_positive / len(actual_recognized) if actual_recognized else 1.0,
        "recognition_recall": true_positive / len(expected_recognized) if expected_recognized else 1.0,
        "recognition_false_positives": false_positive,
        "recognition_false_negatives": false_negative,
        "supported_tasks": len(supported),
        "strict_correct": exact,
        "strict_accuracy_supported": exact / len(supported) if supported else None,
        "semantic_false_accepts": false_accepts,
        "semantic_false_rejects": false_rejects,
        "unsupported_rate": sum(not record["supported"] for record in records) / len(records)
        if records
        else 0.0,
    }


if __name__ == "__main__":
    raise SystemExit(main())
