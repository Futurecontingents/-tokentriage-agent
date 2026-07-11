#!/usr/bin/env python3
"""Demonstrate runtime faults that can produce evaluator-readable 0/N output.

This harness never calls a model endpoint and never accepts evaluator inputs. It
writes only synthetic rows and reports which controlled corruptions leave a
valid public JSON file while breaking strict task/answer matching.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

FIXTURE = [
    {"task_id": "task-A", "answer": "alpha-731"},
    {"task_id": "task-B", "answer": 42},
    {"task_id": "task-C", "answer": True},
    {"task_id": "task-D", "answer": ["x", "y"]},
]


def _apply_mode(mode: str) -> list[dict[str, Any]]:
    if mode in {"empty_allowlist_intersection", "all_provider_calls_blocked", "all_responses_empty", "all_placeholders_unchanged", "all_prompts_empty"}:
        return [{"task_id": row["task_id"], "answer": ""} for row in FIXTURE]
    if mode == "task_ids_shifted":
        return [
            {"task_id": FIXTURE[(index + 1) % len(FIXTURE)]["task_id"], "answer": row["answer"]}
            for index, row in enumerate(FIXTURE)
        ]
    if mode == "answers_shifted_by_one_row":
        return [
            {"task_id": row["task_id"], "answer": FIXTURE[(index + 1) % len(FIXTURE)]["answer"]}
            for index, row in enumerate(FIXTURE)
        ]
    if mode == "all_answers_double_encoded":
        return [
            {"task_id": row["task_id"], "answer": json.dumps(row["answer"])} for row in FIXTURE
        ]
    if mode == "wrong_row_schema":
        return [{"task_id": row["task_id"], "answer": {"answer": row["answer"]}} for row in FIXTURE]
    raise ValueError(f"unknown mode: {mode}")


def _strict_score(rows: list[dict[str, Any]]) -> int:
    return sum(row == expected for row, expected in zip(rows, FIXTURE, strict=True))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    modes = [
        "empty_allowlist_intersection",
        "all_provider_calls_blocked",
        "all_responses_empty",
        "all_placeholders_unchanged",
        "task_ids_shifted",
        "answers_shifted_by_one_row",
        "all_prompts_empty",
        "all_answers_double_encoded",
        "wrong_row_schema",
    ]
    summary = {}
    for mode in modes:
        rows = _apply_mode(mode)
        assert all(set(row) == {"task_id", "answer"} for row in rows)
        summary[mode] = {"valid_public_schema": True, "strict_score": _strict_score(rows)}
    args.output.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
