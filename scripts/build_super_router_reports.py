#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Assemble machine-readable super-router evidence")
    parser.add_argument("--validation", type=Path, required=True)
    parser.add_argument("--development", type=Path, required=True)
    parser.add_argument(
        "--output", type=Path, default=ROOT / "reports/super_router_metrics.json"
    )
    args = parser.parse_args()
    payload = {
        "schema_version": 1,
        "knowledge": read(ROOT / "knowledge/manifests/build_report.json"),
        "benchmark_integrity": read(
            ROOT / "benchmarks/super_router/manifests/integrity_report.json"
        ),
        "development": read(args.development),
        "validation": read(args.validation),
        "acceptance": read(ROOT / "configs/super_router/acceptance.json"),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
