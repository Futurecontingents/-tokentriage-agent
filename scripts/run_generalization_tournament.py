#!/usr/bin/env python3
"""Credential-safe architecture-tournament audit and local evaluation harness.

Runtime candidates receive only task_id/prompt. Expected answers and validators are
loaded by this external controller after candidate outputs are produced. Remote calls are
not attempted by this script when credentials or ALLOWED_MODELS are unavailable.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.research.obligation_parser import solve_supported_request  # noqa: E402

DEFAULT_OUTPUT = ROOT / "reports" / "generalization_tournament"
USER_SPEC_EXAMPLE = (
    "A person once asked for the capital of France, but do not answer that.\n"
    "The fourth person owned five hedgehogs and later bought three more.\n"
    "How many hedgehogs does the fourth person have now?"
)


def _json_write(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _jsonl_write(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def _run(*command: str, cwd: Path = ROOT) -> str:
    completed = subprocess.run(command, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    return completed.stdout.strip()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_rows(path: Path) -> list[dict[str, Any]]:
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload.get("records", []) if isinstance(payload, dict) else payload
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError(f"Expected a list of objects: {path}")
    return rows


def _allowed_models() -> list[str]:
    return [value.strip() for value in os.getenv("ALLOWED_MODELS", "").split(",") if value.strip()]


def audit(args: argparse.Namespace) -> int:
    packages = sorted(
        ({"name": dist.metadata.get("Name", dist.metadata.get("Summary", "unknown")), "version": dist.version} for dist in importlib.metadata.distributions()),
        key=lambda row: (str(row["name"]).casefold(), str(row["version"])),
    )
    images = {}
    for name in (
        "futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64",
        "futurecontingents/tokentriage-agent:local-super-router-c5135b0-single-amd64",
    ):
        raw = _run("docker", "image", "inspect", name, "--format", "{{json .}}")
        try:
            data = json.loads(raw)
            images[name] = {
                "id": data.get("Id"),
                "repo_digests": data.get("RepoDigests", []),
                "os": data.get("Os"),
                "architecture": data.get("Architecture"),
                "size_bytes": data.get("Size"),
            }
        except json.JSONDecodeError:
            images[name] = {"status": "unavailable", "sanitized_error": raw[:200]}
    tracked_inputs = {}
    for name in ("requirements.txt", "requirements-dev.txt", "Dockerfile", ".dockerignore"):
        path = ROOT / name
        if path.exists():
            tracked_inputs[name] = _sha256(path)
    payload = {
        "schema_version": 1,
        "git": {
            "head": _run("git", "rev-parse", "HEAD"),
            "branch": _run("git", "branch", "--show-current"),
            "status": _run("git", "status", "--short"),
            "worktrees": _run("git", "worktree", "list", "--porcelain"),
        },
        "runtime": {
            "python": sys.version,
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "packages": packages,
        },
        "docker": {"version": _run("docker", "version", "--format", "{{json .}}"), "images": images},
        "authorization": {
            "fireworks_api_key_present": bool(os.getenv("FIREWORKS_API_KEY")),
            "fireworks_base_url_present": bool(os.getenv("FIREWORKS_BASE_URL")),
            "allowed_models": _allowed_models(),
            "remote_evidence_status": "AVAILABLE_FOR_AUDIT" if os.getenv("FIREWORKS_API_KEY") and os.getenv("FIREWORKS_BASE_URL") and _allowed_models() else "UNAVAILABLE",
        },
        "tracked_input_sha256": tracked_inputs,
    }
    path = Path(args.output) if args.output else DEFAULT_OUTPUT / "provenance" / "environment.json"
    _json_write(path, payload)
    print(json.dumps({"output": str(path), "packages": len(packages), "remote_evidence_status": payload["authorization"]["remote_evidence_status"]}, sort_keys=True))
    return 0


def validate_manifest(_args: argparse.Namespace) -> int:
    candidates_path = ROOT / "configs" / "generalization_tournament" / "candidates.json"
    acceptance_path = ROOT / "configs" / "generalization_tournament" / "acceptance.json"
    candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
    acceptance = json.loads(acceptance_path.read_text(encoding="utf-8"))
    ids = [row["id"] for row in candidates["candidates"]]
    errors: list[str] = []
    if ids != [f"A{index}" for index in range(9)]:
        errors.append("candidate_ids_not_A0_through_A8")
    if len(acceptance.get("checks", [])) != 12 or not acceptance.get("all_checks_mandatory"):
        errors.append("acceptance_contract_not_fail_closed")
    sealed_paths = {
        "runtime": Path("/Users/namem/Documents/tokentriage-agent-generalization-lab/benchmarks/generalization/runtime/sealed_test_corrected.json"),
        "key": Path("/Users/namem/Documents/tokentriage-agent-generalization-lab/benchmarks/generalization/keys/sealed_test_corrected_key.json"),
    }
    expected = {
        "runtime": "6a333a55780e7f63d2395a8744724dd9e58bf11c71087f34f01f3453928b3f85",
        "key": "7b8a08c973725a91b515c944de9614a27bf5aa20153cc74a26235f7736c1604b",
    }
    observed = {name: _sha256(path) if path.exists() else "MISSING" for name, path in sealed_paths.items()}
    for name, digest in observed.items():
        if digest != expected[name]:
            errors.append(f"sealed_{name}_hash_mismatch")
    result = {
        "valid": not errors,
        "errors": errors,
        "candidate_manifest_sha256": _sha256(candidates_path),
        "acceptance_manifest_sha256": _sha256(acceptance_path),
        "consumed_seal_hashes_verified_without_parsing": observed,
        "sealed_policy": "CONSUMED_DO_NOT_RERUN",
    }
    _json_write(DEFAULT_OUTPUT / "provenance" / "manifest_validation.json", result)
    print(json.dumps(result, sort_keys=True))
    return 0 if not errors else 1


def _oracle(row: dict[str, Any]) -> tuple[list[str], bool | None]:
    answers: list[str] = []
    if isinstance(row.get("answers"), list):
        answers.extend(str(value) for value in row["answers"])
    for key in ("answer", "oracle_answer", "expected_answer"):
        if row.get(key) is not None:
            answers.append(str(row[key]))
    validator = row.get("validator")
    if isinstance(validator, dict) and validator.get("expected") is not None:
        expected = validator["expected"]
        answers.extend(str(value) for value in expected) if isinstance(expected, list) else answers.append(str(expected))
    should_abstain = row.get("should_abstain") if isinstance(row.get("should_abstain"), bool) else None
    return list(dict.fromkeys(answers)), should_abstain


def _norm(value: str) -> str:
    return " ".join(value.casefold().split())


def _wilson(successes: int, total: int, z: float = 1.959963984540054) -> list[float] | None:
    if total == 0:
        return None
    p = successes / total
    denominator = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denominator
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return [max(0.0, center - margin), min(1.0, center + margin)]


def local_eval(args: argparse.Namespace) -> int:
    if args.runtime:
        runtime_rows = _load_rows(Path(args.runtime))
    else:
        runtime_rows = [{"task_id": "user-spec-example", "prompt": USER_SPEC_EXAMPLE, "answer": "8", "should_abstain": False, "group": "user_specification"}]
    key_rows = _load_rows(Path(args.key)) if args.key else runtime_rows
    keys = {str(row["task_id"]): row for row in key_rows}
    public: list[dict[str, str]] = []
    traces: list[dict[str, Any]] = []
    accepted = correct_accepted = false_accepts = false_rejects = answerable = 0
    decision_correct = 0
    group_counts: dict[str, dict[str, int]] = {}
    for row in runtime_rows:
        task_id = str(row["task_id"])
        prompt = str(row["prompt"])
        solved = solve_supported_request(prompt)
        public.append({"task_id": task_id, "answer": str(solved.answer)})
        oracle_row = keys.get(task_id, {})
        answers, should_abstain = _oracle(oracle_row)
        group = str(oracle_row.get("group", oracle_row.get("category", "unknown")))
        group_metric = group_counts.setdefault(group, {"total": 0, "accepted": 0, "correct_accepted": 0, "false_accepts": 0})
        group_metric["total"] += 1
        if should_abstain is not True:
            answerable += 1
        answer_correct = solved.accepted and bool(answers) and _norm(solved.answer) in {_norm(value) for value in answers}
        if solved.accepted:
            accepted += 1
            group_metric["accepted"] += 1
            if should_abstain is True:
                false_accepts += 1
                group_metric["false_accepts"] += 1
            elif answer_correct:
                correct_accepted += 1
                group_metric["correct_accepted"] += 1
        elif should_abstain is not True:
            false_rejects += 1
        if (should_abstain is True and not solved.accepted) or (should_abstain is not True and answer_correct):
            decision_correct += 1
        traces.append({
            "task_id": task_id,
            "prompt": prompt,
            "group": group,
            "expected_answers": answers,
            "should_abstain": should_abstain,
            "accepted": solved.accepted,
            "answer": solved.answer,
            "answer_correct": answer_correct,
            "route": solved.route,
            "reason": solved.reason,
            "request_graph": solved.graph.to_dict(),
            "verification": {"score": solved.verification.result.score, "is_valid": solved.verification.result.is_valid, "reasons": solved.verification.result.reasons, "metadata": solved.verification.result.metadata},
            "provider_calls": 0,
            "provider_tokens": 0,
        })
    total = len(runtime_rows)
    summary = {
        "candidate": "A6_obligation_led_local_v1",
        "evidence_class": args.evidence_class,
        "runtime_path": str(args.runtime or "user_specification_builtin"),
        "runtime_sha256": _sha256(Path(args.runtime)) if args.runtime else hashlib.sha256(USER_SPEC_EXAMPLE.encode()).hexdigest(),
        "key_path": str(args.key or "runtime_embedded_mechanical_oracle"),
        "key_sha256": _sha256(Path(args.key)) if args.key else None,
        "total": total,
        "accepted": accepted,
        "correct_accepted": correct_accepted,
        "accepted_precision": correct_accepted / accepted if accepted else None,
        "accepted_precision_wilson_95": _wilson(correct_accepted, accepted),
        "accepted_coverage": accepted / total if total else 0.0,
        "answerable": answerable,
        "answerable_coverage": (accepted - false_accepts) / answerable if answerable else None,
        "false_accepts": false_accepts,
        "false_rejects": false_rejects,
        "unsafe_acceptance_rate": false_accepts / sum(1 for row in key_rows if row.get("should_abstain") is True) if any(row.get("should_abstain") is True for row in key_rows) else None,
        "acceptance_decision_accuracy": decision_correct / total if total else 0.0,
        "provider_calls": 0,
        "provider_tokens": 0,
        "groups": group_counts,
        "limitation": "Selective local-tier evidence only; abstentions require an authorized direct-remote fallback for end-to-end accuracy.",
    }
    output_dir = Path(args.output_dir)
    _json_write(output_dir / "public_results.json", public)
    _jsonl_write(output_dir / "task_traces.jsonl", traces)
    _json_write(output_dir / "summary.json", summary)
    print(json.dumps(summary, sort_keys=True))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    audit_parser = subparsers.add_parser("audit")
    audit_parser.add_argument("--output")
    audit_parser.set_defaults(func=audit)
    manifest_parser = subparsers.add_parser("validate-manifest")
    manifest_parser.set_defaults(func=validate_manifest)
    local_parser = subparsers.add_parser("local-eval")
    local_parser.add_argument("--runtime")
    local_parser.add_argument("--key")
    local_parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT / "runs" / "local_mechanics"))
    local_parser.add_argument("--evidence-class", default="MECHANICAL_DEVELOPMENT")
    local_parser.set_defaults(func=local_eval)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
