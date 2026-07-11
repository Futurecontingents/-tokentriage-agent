from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class FireworksModelRecord:
    model_id: str
    endpoint_confirmed: bool
    allowed_for_research: bool
    allowed_for_production: bool
    roles: tuple[str, ...]
    reasoning_support: str
    structured_output_support: bool
    prompt_profile: str
    token_caps: dict[str, int]
    fallback_priority: int


def load_model_registry(path: Path | None) -> tuple[FireworksModelRecord, ...]:
    if path is None:
        return ()
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload.get("models", []) if isinstance(payload, dict) else []
    if not isinstance(rows, list):
        raise ValueError("model registry models must be a list")
    records: list[FireworksModelRecord] = []
    seen: set[str] = set()
    for raw in rows:
        if not isinstance(raw, dict):
            raise ValueError("model registry record must be an object")
        model_id = str(raw.get("model_id", "")).strip()
        if not model_id or model_id in seen:
            raise ValueError("model registry IDs must be nonempty and unique")
        seen.add(model_id)
        reasoning = str(raw.get("reasoning_support", "unknown"))
        if reasoning not in {"unknown", "none", "optional", "required"}:
            raise ValueError(f"invalid reasoning support for {model_id}")
        caps_raw = raw.get("token_caps", {})
        if not isinstance(caps_raw, dict):
            raise ValueError(f"token caps must be an object for {model_id}")
        records.append(
            FireworksModelRecord(
                model_id=model_id,
                endpoint_confirmed=bool(raw.get("endpoint_confirmed", False)),
                allowed_for_research=bool(raw.get("allowed_for_research", False)),
                allowed_for_production=bool(raw.get("allowed_for_production", False)),
                roles=tuple(str(item) for item in raw.get("roles", [])),
                reasoning_support=reasoning,
                structured_output_support=bool(raw.get("structured_output_support", False)),
                prompt_profile=str(raw.get("prompt_profile", "strict_final")),
                token_caps={str(key): int(value) for key, value in caps_raw.items()},
                fallback_priority=int(raw.get("fallback_priority", 100)),
            )
        )
    return tuple(records)


def production_intersection(
    runtime_allowed: tuple[str, ...], records: tuple[FireworksModelRecord, ...]
) -> tuple[str, ...]:
    if not records:
        return runtime_allowed
    verified = {
        record.model_id
        for record in records
        if record.endpoint_confirmed and record.allowed_for_production
    }
    return tuple(model for model in runtime_allowed if model in verified)


def select_registry_model(
    task_type: str,
    allowed: tuple[str, ...],
    records: tuple[FireworksModelRecord, ...],
) -> str:
    eligible = [record for record in records if record.model_id in allowed]
    if not eligible:
        return ""
    role_matches = [record for record in eligible if task_type in record.roles or "all" in record.roles]
    candidates = role_matches or eligible
    return min(candidates, key=lambda record: (record.fallback_priority, record.model_id)).model_id


def registry_payload(records: tuple[FireworksModelRecord, ...]) -> list[dict[str, Any]]:
    return [
        {
            "model_id": record.model_id,
            "endpoint_confirmed": record.endpoint_confirmed,
            "allowed_for_production": record.allowed_for_production,
            "roles": list(record.roles),
            "fallback_priority": record.fallback_priority,
        }
        for record in records
    ]
