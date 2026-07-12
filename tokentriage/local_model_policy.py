from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from tokentriage.config import DEFAULT_LOCAL_GGUF_STOP_SEQUENCES, LOCAL_MODEL_POLICIES

if TYPE_CHECKING:
    from tokentriage.config import Settings
    from tokentriage.models.local_gguf import LocalGGUFConfig


CANONICAL_TASK_TYPES: dict[str, str] = {
    "code_debugging": "code_debug",
    "formatting_json": "formatting",
    "logic_puzzle": "logic",
    "multi_step_word_problem": "math",
    "structured_ner": "ner",
    "summarization_constraints": "summarization",
    "unknown_mixed": "unknown",
}

DEFAULT_ALLOWED_TASK_TYPES: dict[str, tuple[str, ...]] = {
    "phi_strong": ("logic", "summarization", "formatting", "code_debug", "code_generation", "unknown"),
    "qwen3_balanced": ("logic", "summarization", "formatting", "code_debug", "code_generation", "unknown"),
    "qwen15_fast": ("summarization", "formatting", "code_debug"),
    "auto": ("logic", "summarization", "formatting", "code_debug", "code_generation", "unknown"),
}

DEFAULT_MODEL_PATHS: dict[str, str] = {
    "phi_strong": "models/Phi-3.5-mini-instruct-Q4_K_M.gguf",
    "qwen3_balanced": "models/Qwen2.5-3B-Instruct-Q4_K_M.gguf",
    "qwen15_fast": "models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf",
    "auto": "models/Phi-3.5-mini-instruct-Q4_K_M.gguf",
}

DEFAULT_STRATEGIES: dict[str, str] = {
    "phi_strong": "phi_one_shot",
    "qwen3_balanced": "qwen3_one_shot",
    "qwen15_fast": "qwen15_one_shot",
    "auto": "phi_one_shot",
}


@dataclass(frozen=True, slots=True)
class LocalModelPolicySelection:
    name: str
    enabled: bool
    model_path: str = ""
    benchmark_strategy: str = ""
    allowed_task_types: tuple[str, ...] = ()
    n_ctx: int = 1024
    threads: int = 2
    max_tokens: int = 64
    timeout_s: float = 20.0
    temperature: float = 0.0
    stop_sequences: tuple[str, ...] = DEFAULT_LOCAL_GGUF_STOP_SEQUENCES
    reason: str = ""

    def allows_task(self, task_type: str, risk_level: str) -> tuple[bool, str]:
        if not self.enabled:
            return False, self.reason or "local_model_policy_disabled"
        if risk_level == "high":
            return False, f"local_gguf_disallows_high_risk:{risk_level}"
        if risk_level not in {"safe", "medium"}:
            return False, f"local_gguf_unknown_risk:{risk_level}"
        canonical = canonical_task_type(task_type)
        if canonical not in self.allowed_task_types:
            return False, f"local_gguf_task_type_disallowed:{canonical}"
        return True, "local_gguf_policy_allowed"

    def to_gguf_config(self) -> LocalGGUFConfig:
        from tokentriage.models.local_gguf import LocalGGUFConfig

        return LocalGGUFConfig(
            enabled=self.enabled,
            model_path=self.model_path,
            n_ctx=self.n_ctx,
            threads=self.threads,
            max_tokens=self.max_tokens,
            timeout_s=self.timeout_s,
            temperature=self.temperature,
            stop_sequences=self.stop_sequences,
        )


def resolve_local_model_policy(settings: Settings) -> LocalModelPolicySelection:
    requested = normalize_policy_name(settings.local_model_policy)
    if not settings.enable_local_gguf:
        return disabled_selection(requested, "ENABLE_LOCAL_GGUF_not_enabled")
    if requested == "disabled":
        return disabled_selection(requested, "LOCAL_MODEL_POLICY_disabled")

    config = load_policy_payload(Path(settings.local_policy_config))
    policy_payload = policy_payload_for(config, requested)
    model_path = settings.local_model_path or string_value(policy_payload.get("preferred_model_path"))
    if not model_path:
        model_path = DEFAULT_MODEL_PATHS.get(requested, "")

    allowed = allowed_task_types_for(config, policy_payload, requested)
    strategy = string_value(policy_payload.get("benchmark_strategy")) or DEFAULT_STRATEGIES.get(requested, "")
    return LocalModelPolicySelection(
        name=requested,
        enabled=bool(policy_payload.get("enabled", True)),
        model_path=model_path,
        benchmark_strategy=strategy,
        allowed_task_types=allowed,
        n_ctx=int_value(policy_payload.get("n_ctx"), settings.local_gguf_n_ctx),
        threads=int_value(policy_payload.get("threads"), settings.local_gguf_threads),
        max_tokens=int_value(policy_payload.get("max_tokens"), settings.local_gguf_max_tokens),
        timeout_s=float_value(policy_payload.get("timeout_s"), settings.local_gguf_timeout_s),
        temperature=settings.local_gguf_temperature,
        stop_sequences=settings.local_gguf_stop_sequences,
        reason="local_model_policy_enabled",
    )


def disabled_selection(name: str, reason: str) -> LocalModelPolicySelection:
    return LocalModelPolicySelection(name=name, enabled=False, reason=reason)


def normalize_policy_name(raw: str) -> str:
    value = (raw or "disabled").strip().lower()
    return value if value in LOCAL_MODEL_POLICIES else "disabled"


def load_policy_payload(path: Path) -> dict[str, Any]:
    if not str(path) or not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}


def policy_payload_for(config: dict[str, Any], policy_name: str) -> dict[str, Any]:
    policies = config.get("policies")
    if isinstance(policies, dict):
        payload = policies.get(policy_name)
        if isinstance(payload, dict):
            return payload
    return {}


def allowed_task_types_for(
    config: dict[str, Any],
    policy_payload: dict[str, Any],
    policy_name: str,
) -> tuple[str, ...]:
    explicit = policy_payload.get("allowed_task_types")
    if isinstance(explicit, list):
        values = tuple(sorted({canonical_task_type(str(item)) for item in explicit if str(item).strip()}))
        if values:
            return values

    if policy_name == "auto":
        routes = config.get("preliminary_routes")
        values: set[str] = set()
        if isinstance(routes, dict):
            for category, route in routes.items():
                if not isinstance(route, dict):
                    continue
                if str(route.get("local_policy", "disabled")).strip().lower() == "disabled":
                    continue
                values.add(canonical_task_type(str(category)))
        if values:
            return tuple(sorted(values))

    return DEFAULT_ALLOWED_TASK_TYPES.get(policy_name, ())


def canonical_task_type(value: str) -> str:
    normalized = value.strip().lower()
    return CANONICAL_TASK_TYPES.get(normalized, normalized)


def string_value(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def int_value(value: Any, default: int) -> int:
    if isinstance(value, bool):
        return default
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, str) and value.strip().isdigit():
        return int(value.strip())
    return default


def float_value(value: Any, default: float) -> float:
    if isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip())
        except ValueError:
            return default
    return default
