from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tokentriage.schemas import Result, Task
from tokentriage.token_accounting import parse_remote_usage


def write_diagnostic(path: Path | None, task: Task, result: Result) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    metadata = result.metadata
    record: dict[str, Any] = {
        "task_id": task.id,
        "raw_task_type": task.raw.get("type", task.task_type),
        "canonical_category": metadata.get("task_type", task.task_type),
        "answer_contract": metadata.get("answer_contract"),
        "specialist_category": metadata.get("specialist_category", "unknown"),
        "specialist_confidence": metadata.get("specialist_confidence", 0.0),
        "specialist_reason": metadata.get("specialist_reason", ""),
        "specialist_prompt_applied": metadata.get("specialist_prompt_applied", False),
        "specialist_prompt_version": metadata.get("specialist_prompt_version", "generic"),
        "semantic_ner": metadata.get("semantic_ner", {}),
        "semantic_ner_verification": metadata.get("semantic_ner_verification", {}),
        "deterministic_solver_attempted": metadata.get("deterministic_solver_attempted", False),
        "deterministic_reason": metadata.get("deterministic_reason", ""),
        "remote_configured": metadata.get("remote_configured", False),
        "selected_model": metadata.get("model", ""),
        "attempts": metadata.get("remote_attempts", metadata.get("attempts", [])),
        "remote_usage": parse_remote_usage(metadata.get("remote_usage", {})),
        "parse_method": metadata.get("parse_method", ""),
        "parse_error": metadata.get("parse_error", ""),
        "validation_result": metadata.get("verification_reasons", []),
        "repair_attempted": metadata.get("repair_attempted", False),
        "fallback_reason": metadata.get("fallback_reason", ""),
        "candidate_preserved_after_validation": metadata.get(
            "candidate_preserved_after_validation", False
        ),
        "final_route": result.route,
        "final_answer_json_type": type(result.answer).__name__,
        "latency_ms": metadata.get("latency_ms"),
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
