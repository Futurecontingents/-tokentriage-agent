from __future__ import annotations

import json
from pathlib import Path

from scripts.audit_benchmark_integrity import audit

ROOT = Path(__file__).resolve().parents[1]


def test_benchmark_manifest_meets_scale_and_family_gates() -> None:
    manifest = json.loads(
        (ROOT / "benchmarks/super_router/manifests/benchmark_manifest.json").read_text(
            encoding="utf-8"
        )
    )
    assert 15_000 <= manifest["total_tasks"] <= 25_000
    assert manifest["family_count_per_domain"] >= 30
    assert all(count >= 150 for count in manifest["domain_counts"].values())
    assert manifest["runtime_visible_fields"] == ["task_id", "prompt"]


def test_benchmark_integrity_audit_passes() -> None:
    report = audit(ROOT / "benchmarks/super_router")
    assert report["status"] == "PASS"
    assert report["duplicate_prompt_groups"] == 0
    assert report["leaked_families"] == {}
    assert report["validator_production_imports"] == []
