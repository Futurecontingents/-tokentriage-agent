#!/usr/bin/env python3
"""Fail when headline paper claims diverge from canonical frozen data."""

from __future__ import annotations

import csv
import hashlib
import re
import sys
from pathlib import Path


PAPER = Path(__file__).resolve().parents[1]
ROOT = PAPER.parent
DATA = PAPER / "data"
EXPECTED = {
    "A0": {"correct": 115, "total": 128, "tokens": 25798, "truncations": 13},
    "A6": {"correct": 119, "total": 128, "tokens": 23634, "truncations": 16},
    "A6.1": {"correct": 119, "total": 128, "tokens": 24140, "truncations": 14},
}
COMMIT = "3ac4e76bf503c09506c319ec07d9762d7c3394ef"
TAG = "post895-a61-3ac4e76"
IMAGE = "futurecontingents/tokentriage-agent:post895-a61-3ac4e76-single-amd64"
DIGEST = "sha256:6aa901304775ff86aaa692c0e5ea532d52d88afb879050248a124b88881fca08"


def load(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def fail(message: str) -> None:
    raise AssertionError(message)


def main() -> int:
    primary = {row["candidate"]: row for row in load("primary_results.csv")}
    for name, expected in EXPECTED.items():
        row = primary.get(name) or fail(f"missing {name}")
        actual = {"correct": int(row["correct"]), "total": int(row["total"]), "tokens": int(row["total_tokens"]), "truncations": int(row["truncations"])}
        if actual != expected:
            fail(f"{name} mismatch: {actual} != {expected}")
        if abs(float(row["accuracy"]) - expected["correct"] / expected["total"]) > 1e-12:
            fail(f"{name} accuracy is inconsistent")

    domain = [row for row in load("per_domain_results.csv") if row["candidate"] == "A6.1"]
    expected_domains = {"Code debugging": 16, "Code generation": 16, "Factual": 15, "Logic": 14, "Math": 14, "NER": 15, "Sentiment": 13, "Summarization": 16}
    if {row["domain"]: int(row["correct"]) for row in domain} != expected_domains:
        fail("A6.1 per-domain totals mismatch")
    if sum(int(row["correct"]) for row in domain) != 119 or sum(int(row["total"]) for row in domain) != 128:
        fail("A6.1 per-domain aggregate mismatch")

    reliability = {row["check"]: (int(row["passed"]), int(row["total"])) for row in load("runtime_reliability.csv")}
    for check, expected in {"Unit tests": (371, 371), "Output-safety matrix": (19, 19), "Docker routing profiles": (16, 16)}.items():
        if reliability.get(check) != expected:
            fail(f"reliability mismatch for {check}")

    text = "\n".join(path.read_text(encoding="utf-8") for path in sorted(PAPER.rglob("*.tex")) + [PAPER / "CLAIMS.md", PAPER / "README.md"] if path.exists())
    for value in (COMMIT, TAG, IMAGE, DIGEST):
        if value not in text:
            fail(f"paper metadata omits {value}")

    forbidden = [r"official[^\n]{0,40}92\.97", r"state[- ]of[- ]the[- ]art", r"perfect accuracy", r"guaranteed"]
    for pattern in forbidden:
        if re.search(pattern, text, re.IGNORECASE):
            fail(f"forbidden claim matched: {pattern}")

    required_tables = {"primary_results.tex", "per_domain_results.tex", "model_tournament.tex", "cap_ablation.tex", "reasoning_ablation.tex", "local_models.tex", "runtime_reliability.tex", "project_timeline.tex", "error_analysis.tex", "evidence_types.tex"}
    present = {path.name for path in (PAPER / "tables").glob("*.tex")}
    missing = required_tables - present
    if missing:
        fail(f"missing generated tables: {sorted(missing)}")

    registry_hash = hashlib.sha256((DATA / "experiment_registry.csv").read_bytes()).hexdigest()
    print(f"CLAIMS_VALID experiments={len(load('experiment_registry.csv'))} evidence={len(load('evidence_registry.csv'))} registry_sha256={registry_hash}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        print(f"CLAIMS_INVALID: {exc}", file=sys.stderr)
        raise SystemExit(1)
