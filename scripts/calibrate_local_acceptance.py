#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.evaluate_super_router import evaluate  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Calibrate local acceptance on family-disjoint splits")
    parser.add_argument("--output", type=Path, default=ROOT / "configs/super_router/acceptance.json")
    args = parser.parse_args()
    database = ROOT / "knowledge/normalized/super_router.sqlite"
    reports = {}
    for split in ("development", "validation"):
        report, _ = evaluate(
            ROOT / f"benchmarks/super_router/runtime/{split}.json",
            ROOT / f"benchmarks/super_router/{split}/key.json",
            database,
            None,
        )
        reports[split] = report
    domains = sorted(set(reports["development"]["per_domain"]) | set(reports["validation"]["per_domain"]))
    policies = {}
    for domain in domains:
        rows = [reports[split]["per_domain"][domain] for split in reports]
        minimum_precision = min(row["accepted_precision"] for row in rows)
        severe_false_accepts = sum(row["false_accepts"] for row in rows)
        policies[domain] = {
            "minimum_candidate_confidence": 1.0,
            "minimum_verifier_score": 1.0,
            "minimum_observed_precision": minimum_precision,
            "promoted": minimum_precision >= 0.99 and severe_false_accepts == 0,
            "required_proof_levels": ["EXACT", "CHECKED", "STRUCTURAL"],
        }
    payload = {
        "schema_version": 1,
        "evidence_splits": ["development", "validation"],
        "family_disjoint": True,
        "target_precision": 0.99,
        "policies": policies,
        "aggregate": {
            split: {
                key: reports[split][key]
                for key in (
                    "task_count",
                    "local_coverage",
                    "local_accepted_precision",
                    "false_accepts",
                )
            }
            for split in reports
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0 if all(row["promoted"] for row in policies.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
