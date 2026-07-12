from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

GENERAL_ROLES: tuple[str, ...] = (
    "factual_qa",
    "math",
    "logic",
    "sentiment",
    "summarization",
    "ner",
    "unknown",
)
CODE_ROLES: tuple[str, ...] = ("code_debug", "code_generation")
GEMMA_ROLES: tuple[str, ...] = (
    "factual_qa",
    "sentiment",
    "summarization",
    "ner",
    "formatting",
    "unknown",
)
_CLEARLY_NON_CHAT_MARKERS: tuple[str, ...] = (
    "embedding",
    "reranker",
    "rerank",
    "moderation",
    "diffusion",
    "text-to-image",
    "image-generation",
    "vision-only",
    "speech-to-text",
    "text-to-speech",
    "audio-generation",
    "flux-",
)
_PROVEN_COMPATIBILITY_PAIRS: tuple[tuple[str, str], ...] = (
    ("minimax-m3", "accounts/fireworks/models/minimax-m3"),
    ("kimi-k2p7-code", "accounts/fireworks/models/kimi-k2p7-code"),
)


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


@dataclass(frozen=True, slots=True)
class RuntimeModelCapabilities:
    model_id: str
    family: str
    chat_eligible: bool
    suggested_roles: tuple[str, ...]


def classify_runtime_model(model_id: str) -> RuntimeModelCapabilities:
    """Infer soft capabilities without rewriting or authorizing the supplied ID."""
    lowered = model_id.casefold()
    chat_eligible = not any(marker in lowered for marker in _CLEARLY_NON_CHAT_MARKERS)
    if "minimax" in lowered or "mini-max" in lowered or lowered.endswith("/m3"):
        family = "minimax"
        roles = GENERAL_ROLES
    elif "kimi" in lowered or "k2p7" in lowered or "k2-p7" in lowered:
        family = "kimi"
        roles = CODE_ROLES + ("math", "logic", "unknown")
    elif "gemma" in lowered:
        family = "gemma"
        roles = GEMMA_ROLES
    else:
        family = "unknown"
        roles = ()
    return RuntimeModelCapabilities(model_id, family, chat_eligible, roles)


def filter_chat_models(runtime_allowed: tuple[str, ...]) -> tuple[str, ...]:
    """Remove only IDs that are clearly for a non-chat modality."""
    return tuple(
        model for model in runtime_allowed if classify_runtime_model(model).chat_eligible
    )


def compatibility_partner(model_id: str) -> str:
    """Return the exact paired short/full ID proven against the competition proxy."""
    for short_id, full_id in _PROVEN_COMPATIBILITY_PAIRS:
        if model_id == short_id:
            return full_id
        if model_id == full_id:
            return short_id
    return ""


def provider_request_model(model_id: str) -> str:
    """Resolve only a demonstrated short-ID incompatibility; preserve all other IDs."""
    partner = compatibility_partner(model_id)
    return partner if partner.startswith("accounts/fireworks/models/") else model_id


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
    """Return the authoritative runtime allowlist after conservative chat filtering.

    The historical endpoint registry is capability evidence only. It must never
    narrow evaluator authorization or replace short IDs with full paths.
    """
    del records
    return filter_chat_models(runtime_allowed)


def select_registry_model(
    task_type: str,
    allowed: tuple[str, ...],
    records: tuple[FireworksModelRecord, ...],
) -> str:
    eligible = [record for record in records if record.model_id in allowed]
    if not eligible:
        return ""
    exact_role_matches = [record for record in eligible if task_type in record.roles]
    generic_matches = [record for record in eligible if "all" in record.roles]
    candidates = exact_role_matches or generic_matches or eligible
    return min(candidates, key=lambda record: (record.fallback_priority, record.model_id)).model_id


def select_capability_model(task_type: str, allowed: tuple[str, ...]) -> str:
    """Choose among exact runtime IDs using only soft family capability hints."""
    capabilities = tuple(classify_runtime_model(model) for model in allowed)
    matches = [item for item in capabilities if task_type in item.suggested_roles]
    if matches:
        family_order = (
            ("kimi", "gemma", "minimax")
            if task_type in CODE_ROLES or task_type == "logic"
            else ("minimax", "gemma", "kimi")
        )
        for family in family_order:
            for item in matches:
                if item.family == family:
                    return item.model_id
        return matches[0].model_id
    return allowed[0] if allowed else ""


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
