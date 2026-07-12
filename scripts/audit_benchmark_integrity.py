#!/usr/bin/env python3
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.super_router.validators.reference import validate  # noqa: E402


def normalize_prompt(prompt: str) -> str:
    return " ".join(prompt.casefold().split())


def skeleton(prompt: str) -> str:
    text = normalize_prompt(prompt)
    text = re.sub(r"https?://\S+|[\w.+-]+@[\w.-]+", "<span>", text)
    text = re.sub(r"\b\d+(?:\.\d+)?\b", "<n>", text)
    text = re.sub(r"item-[a-z0-9_-]+|product-[a-z0-9_-]+|record-[a-z0-9_-]+", "<id>", text)
    return text


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validator_imports_production(path: Path) -> bool:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(alias.name == "tokentriage" or alias.name.startswith("tokentriage.") for alias in node.names):
                return True
        elif isinstance(node, ast.ImportFrom) and (
            node.module == "tokentriage" or str(node.module).startswith("tokentriage.")
        ):
            return True
    return False


def audit(root: Path) -> dict[str, Any]:
    manifest_path = root / "manifests/benchmark_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    split_summaries: dict[str, Any] = {}
    all_ids: set[str] = set()
    normalized_prompts: dict[str, list[tuple[str, str]]] = defaultdict(list)
    skeleton_splits: dict[str, set[str]] = defaultdict(set)
    family_splits: dict[str, set[str]] = defaultdict(set)
    domain_counts = Counter()
    self_validation_failures = 0
    ambiguous_count = 0
    unreachable_count = 0

    for split, artifact in manifest["artifacts"].items():
        runtime_path = ROOT / artifact["runtime"]
        key_path = ROOT / artifact["key"]
        if sha256(runtime_path) != artifact["runtime_sha256"]:
            errors.append(f"{split}: runtime hash mismatch")
        if sha256(key_path) != artifact["key_sha256"]:
            errors.append(f"{split}: key hash mismatch")
        runtime = json.loads(runtime_path.read_text(encoding="utf-8"))
        keys = json.loads(key_path.read_text(encoding="utf-8"))
        if len(runtime) != len(keys):
            errors.append(f"{split}: runtime/key length mismatch")
        key_by_id = {str(row["task_id"]): row for row in keys}
        if len(key_by_id) != len(keys):
            errors.append(f"{split}: duplicate key task IDs")
        split_ids: set[str] = set()
        for row in runtime:
            if set(row) != {"task_id", "prompt"}:
                errors.append(f"{split}: runtime row contains non-public fields")
                continue
            task_id = str(row["task_id"])
            prompt = str(row["prompt"])
            if not re.fullmatch(r"sr-[0-9a-f]{16}", task_id):
                errors.append(f"{split}: task ID format leaks structure")
            if task_id in all_ids or task_id in split_ids:
                errors.append(f"{split}: duplicate task ID {task_id}")
            split_ids.add(task_id)
            all_ids.add(task_id)
            normalized_prompts[normalize_prompt(prompt)].append((split, task_id))
            skeleton_splits[skeleton(prompt)].add(split)
            key = key_by_id.get(task_id)
            if key is None:
                errors.append(f"{split}: missing key for {task_id}")
                continue
            domain = str(key.get("domain", ""))
            family = str(key.get("family_id", ""))
            domain_counts[domain] += 1
            family_splits[family].add(split)
            ambiguous_count += bool(key.get("ambiguous", False))
            unreachable_count += not bool(key.get("reachable", False))
            if not validate(key.get("expected_answer"), key):
                self_validation_failures += 1
            answer_text = re.sub(
                r"[^a-z0-9]", "", json.dumps(key.get("expected_answer"), ensure_ascii=False).casefold()
            )
            if len(answer_text) >= 6 and answer_text in task_id.casefold():
                errors.append(f"{split}: answer leakage in task ID {task_id}")
        if set(key_by_id) != split_ids:
            errors.append(f"{split}: orphan runtime or key rows")
        split_summaries[split] = {
            "tasks": len(runtime),
            "runtime_sha256": sha256(runtime_path),
            "key_sha256": sha256(key_path),
        }

    duplicate_prompt_groups = [rows for rows in normalized_prompts.values() if len(rows) > 1]
    if duplicate_prompt_groups:
        errors.append(f"duplicate normalized prompts: {len(duplicate_prompt_groups)} groups")
    leaked_families = {family: sorted(splits) for family, splits in family_splits.items() if len(splits) > 1}
    if leaked_families:
        errors.append(f"template family leakage: {len(leaked_families)} families")
    cross_split_near_duplicate_skeletons = sum(len(splits) > 1 for splits in skeleton_splits.values())
    if self_validation_failures:
        errors.append(f"invalid expected answers: {self_validation_failures}")
    if ambiguous_count:
        errors.append(f"ambiguous tasks: {ambiguous_count}")
    if unreachable_count:
        errors.append(f"unreachable tasks: {unreachable_count}")

    validator_paths = sorted((root / "validators").glob("*.py"))
    production_imports = [
        str(path.relative_to(ROOT)) for path in validator_paths if validator_imports_production(path)
    ]
    if production_imports:
        errors.append("validators import production code")

    expected_total = int(manifest["total_tasks"])
    if sum(domain_counts.values()) != expected_total:
        errors.append("manifest total does not match audited keys")
    family_counts = Counter(family.split("-family-")[0] for family in family_splits)
    under_family_gate = {domain: count for domain, count in family_counts.items() if count < 30}
    if under_family_gate:
        errors.append(f"domains below 30-family gate: {under_family_gate}")

    return {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "total_tasks": expected_total,
        "split_summaries": split_summaries,
        "domain_counts": dict(sorted(domain_counts.items())),
        "family_counts": dict(sorted(family_counts.items())),
        "duplicate_prompt_groups": len(duplicate_prompt_groups),
        "cross_split_near_duplicate_skeletons": cross_split_near_duplicate_skeletons,
        "near_duplicate_policy": "audit-only; exact prompt and family overlap are promotion blockers",
        "leaked_families": leaked_families,
        "task_id_leakage_findings": sum("task ID" in error for error in errors),
        "answer_self_validation_failures": self_validation_failures,
        "ambiguous_tasks": ambiguous_count,
        "unreachable_tasks": unreachable_count,
        "validator_production_imports": production_imports,
        "manifest_sha256": sha256(manifest_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit super-router benchmark integrity")
    parser.add_argument("--root", type=Path, default=ROOT / "benchmarks/super_router")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "benchmarks/super_router/manifests/integrity_report.json",
    )
    args = parser.parse_args()
    report = audit(args.root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
