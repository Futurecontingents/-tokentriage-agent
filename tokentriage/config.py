from __future__ import annotations

import json
import os
import re
from ast import literal_eval
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from tokentriage.route_policy import RoutePolicy, route_policy_from_thresholds

RunMode = Literal["router", "local_only", "remote_all"]
RUN_MODES: tuple[RunMode, ...] = ("router", "local_only", "remote_all")
RouterStrategy = Literal["accuracy_first", "token_first"]
ROUTER_STRATEGIES: tuple[RouterStrategy, ...] = ("accuracy_first", "token_first")
LocalModelPolicy = Literal["disabled", "qwen15_fast", "qwen3_balanced", "phi_strong", "auto"]
LOCAL_MODEL_POLICIES: tuple[LocalModelPolicy, ...] = (
    "disabled",
    "qwen15_fast",
    "qwen3_balanced",
    "phi_strong",
    "auto",
)

DEFAULT_LOCAL_GGUF_STOP_SEQUENCES: tuple[str, ...] = (
    "\n\nTask type:",
    "\nTask:",
    "\nAnswer:",
    "<|end|>",
    "<|endoftext|>",
    "<|im_end|>",
)


def env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on"}


def env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def parse_allowed_models(raw: str) -> tuple[str, ...]:
    """Normalize runner-provided model lists without expanding the allowlist.

    The evaluator/runner owns the allowlist representation.  This adapter only
    accepts documented scalar and list syntax; registry intersection still
    removes every unknown or non-production model before a provider call.
    """
    text = raw.strip()
    if not text or text.lower() in {"null", "none", "[]", "\"\"", "''"}:
        return ()

    values: object = text
    try:
        values = json.loads(text)
    except json.JSONDecodeError:
        if text[:1] in {"[", "(", "\"", "'"}:
            try:
                values = literal_eval(text)
            except (SyntaxError, ValueError):
                values = text

    if isinstance(values, str):
        raw_values = re.split(r"[\s,]+", values.strip())
    elif isinstance(values, (list, tuple)):
        raw_values = [item for item in values if isinstance(item, str)]
    else:
        return ()

    normalized: list[str] = []
    seen: set[str] = set()
    for value in raw_values:
        model = value.strip()
        if not model or model.lower() in {"null", "none"} or model in seen:
            continue
        seen.add(model)
        normalized.append(model)
    return tuple(normalized)


def select_ranked_model(
    allowed_models: tuple[str, ...],
    ranking: tuple[str, ...],
    explicit_model: str = "",
    strict_allowed_models: bool = False,
) -> tuple[str, str]:
    """Return a model that is allowlisted, plus a sanitized configuration error."""
    explicit = explicit_model.strip()
    if explicit:
        if strict_allowed_models and explicit not in allowed_models:
            return "", "FIREWORKS_MODEL is not in ALLOWED_MODELS"
        if allowed_models and explicit not in allowed_models:
            return "", "FIREWORKS_MODEL is not in ALLOWED_MODELS"
        return explicit, ""
    for model in ranking:
        if model in allowed_models:
            return model, ""
    if allowed_models:
        return allowed_models[0], ""
    return "", "missing ALLOWED_MODELS or FIREWORKS_MODEL"


def parse_stop_sequences(
    raw: str, default: tuple[str, ...] = DEFAULT_LOCAL_GGUF_STOP_SEQUENCES
) -> tuple[str, ...]:
    text = raw.strip()
    if not text:
        return default
    if text.startswith("["):
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            payload = None
        if isinstance(payload, list):
            values = tuple(str(item) for item in payload if str(item).strip())
            if values:
                return values
    parts = [item.strip() for item in re.split(r"(?:\|\||\n|,)", text) if item.strip()]
    return tuple(parts) if parts else default


def parse_run_mode(raw: str) -> RunMode:
    value = raw.strip().lower()
    if value in RUN_MODES:
        return value  # type: ignore[return-value]
    return "router"


def parse_router_strategy(raw: str) -> RouterStrategy:
    value = raw.strip().lower()
    if value in ROUTER_STRATEGIES:
        return value  # type: ignore[return-value]
    return "accuracy_first"


def load_thresholds() -> dict[str, float]:
    return {
        "math": env_float("THRESHOLD_MATH", 0.92),
        "code_debug": env_float("THRESHOLD_CODE", 0.92),
        "code_generation": env_float("THRESHOLD_CODE", 0.92),
        "factual_qa": env_float("THRESHOLD_FACTUAL_QA", 0.88),
        "logic": env_float("THRESHOLD_LOGIC", 0.88),
        "sentiment": env_float("THRESHOLD_SENTIMENT", 0.70),
        "ner": env_float("THRESHOLD_NER", 0.76),
        "summarization": env_float("THRESHOLD_SUMMARIZATION", 0.80),
        "formatting": env_float("THRESHOLD_FORMATTING", 0.78),
        "unknown": env_float("THRESHOLD_UNKNOWN", 0.90),
    }


@dataclass(slots=True)
class Settings:
    input_path: Path = field(
        default_factory=lambda: Path(os.getenv("INPUT_PATH", "/input/tasks.json"))
    )
    output_path: Path = field(
        default_factory=lambda: Path(os.getenv("OUTPUT_PATH", "/output/results.json"))
    )
    include_debug_metadata: bool = field(
        default_factory=lambda: env_bool("INCLUDE_DEBUG_METADATA", False)
    )
    run_mode: RunMode = field(
        default_factory=lambda: parse_run_mode(os.getenv("RUN_MODE", "router"))
    )
    router_strategy: RouterStrategy = field(
        default_factory=lambda: parse_router_strategy(
            os.getenv("ROUTER_STRATEGY", "accuracy_first")
        )
    )
    accuracy_mode: bool = field(default_factory=lambda: env_bool("ACCURACY_MODE", False))
    allow_remote: bool = field(default_factory=lambda: env_bool("ALLOW_REMOTE", True))
    fireworks_api_key: str = field(default_factory=lambda: os.getenv("FIREWORKS_API_KEY", ""))
    fireworks_base_url: str = field(default_factory=lambda: os.getenv("FIREWORKS_BASE_URL", ""))
    fireworks_model: str = field(default_factory=lambda: os.getenv("FIREWORKS_MODEL", ""))
    allowed_models: tuple[str, ...] = field(
        default_factory=lambda: parse_allowed_models(os.getenv("ALLOWED_MODELS", ""))
    )
    model_registry_path: Path | None = field(
        default_factory=lambda: Path(os.environ["MODEL_REGISTRY_PATH"])
        if os.getenv("MODEL_REGISTRY_PATH", "").strip()
        else None
    )
    fireworks_model_ranking: tuple[str, ...] = field(
        default_factory=lambda: parse_allowed_models(os.getenv("FIREWORKS_MODEL_RANKING", ""))
    )
    fireworks_secondary_model: str = field(
        default_factory=lambda: os.getenv("FIREWORKS_SECONDARY_MODEL", "")
    )
    fireworks_max_tokens_simple: int = field(
        default_factory=lambda: env_int("FIREWORKS_MAX_TOKENS_SIMPLE", 256)
    )
    fireworks_max_tokens_default: int = field(
        default_factory=lambda: env_int("FIREWORKS_MAX_TOKENS_DEFAULT", 1024)
    )
    fireworks_max_tokens_reasoning: int = field(
        default_factory=lambda: env_int("FIREWORKS_MAX_TOKENS_REASONING", 1024)
    )
    fireworks_max_tokens_code: int = field(
        default_factory=lambda: env_int("FIREWORKS_MAX_TOKENS_CODE", 1536)
    )
    fireworks_max_tokens_structured: int = field(
        default_factory=lambda: env_int("FIREWORKS_MAX_TOKENS_STRUCTURED", 512)
    )
    fireworks_max_tokens_summarization: int = field(
        default_factory=lambda: env_int("FIREWORKS_MAX_TOKENS_SUMMARIZATION", 512)
    )
    fireworks_response_mode: str = field(
        default_factory=lambda: os.getenv("FIREWORKS_RESPONSE_MODE", "contract_native").strip().lower()
    )
    fireworks_prompt_style: str = field(
        default_factory=lambda: os.getenv("FIREWORKS_PROMPT_STYLE", "baseline").strip().lower()
    )
    fireworks_reasoning_mode: str = field(
        default_factory=lambda: os.getenv("FIREWORKS_REASONING_MODE", "default").strip().lower()
    )
    strict_allowed_models: bool = field(
        default_factory=lambda: env_bool("STRICT_ALLOWED_MODELS", False)
    )
    max_remote_attempts: int = field(
        default_factory=lambda: min(2, max(1, env_int("MAX_REMOTE_ATTEMPTS", 2)))
    )
    remote_connect_timeout_s: float = field(
        default_factory=lambda: max(0.1, env_float("REMOTE_CONNECT_TIMEOUT_S", 5.0))
    )
    remote_read_timeout_s: float = field(
        default_factory=lambda: max(0.1, env_float("REMOTE_READ_TIMEOUT_S", 45.0))
    )
    task_deadline_s: float = field(
        default_factory=lambda: max(1.0, env_float("TASK_DEADLINE_S", 110.0))
    )
    global_deadline_s: float = field(
        default_factory=lambda: max(60.0, env_float("GLOBAL_DEADLINE_S", 570.0))
    )
    finalization_reserve_s: float = field(
        default_factory=lambda: max(30.0, env_float("FINALIZATION_RESERVE_S", 30.0))
    )
    enable_category_prompts: bool = field(
        default_factory=lambda: env_bool("ENABLE_CATEGORY_PROMPTS", False)
    )
    enable_semantic_ner: bool = field(
        default_factory=lambda: env_bool("ENABLE_SEMANTIC_NER", False)
    )
    enable_format_repair: bool = field(
        default_factory=lambda: env_bool("ENABLE_FORMAT_REPAIR", True)
    )
    enable_adaptive_resampling: bool = field(
        default_factory=lambda: env_bool("ENABLE_ADAPTIVE_RESAMPLING", False)
    )
    enable_adjudication: bool = field(
        default_factory=lambda: env_bool("ENABLE_ADJUDICATION", False)
    )
    enable_alternate_model_repair: bool = field(
        default_factory=lambda: env_bool("ENABLE_ALTERNATE_MODEL_REPAIR", False)
    )
    preserve_remote_candidate: bool = field(
        default_factory=lambda: env_bool("PRESERVE_REMOTE_CANDIDATE", False)
    )
    disable_cache: bool = field(default_factory=lambda: env_bool("DISABLE_CACHE", False))
    super_router_enabled: bool = field(
        default_factory=lambda: env_bool("SUPER_ROUTER_ENABLED", False)
    )
    super_router_exact_enabled: bool = field(
        default_factory=lambda: env_bool("SUPER_ROUTER_EXACT_ENABLED", True)
    )
    super_router_knowledge_enabled: bool = field(
        default_factory=lambda: env_bool("SUPER_ROUTER_KNOWLEDGE_ENABLED", True)
    )
    super_router_knowledge_path: Path = field(
        default_factory=lambda: Path(
            os.getenv(
                "SUPER_ROUTER_KNOWLEDGE_PATH",
                "knowledge/normalized/super_router.sqlite",
            )
        )
    )
    diagnostics_path: Path | None = field(
        default_factory=lambda: (
            Path(os.environ["DIAGNOSTICS_PATH"]) if os.getenv("DIAGNOSTICS_PATH") else None
        )
    )
    local_model_provider: str = field(
        default_factory=lambda: os.getenv("LOCAL_MODEL_PROVIDER", "heuristic")
    )
    local_model_role: str = field(default_factory=lambda: os.getenv("LOCAL_MODEL_ROLE", "disabled"))
    local_model_path: str = field(default_factory=lambda: os.getenv("LOCAL_MODEL_PATH", ""))
    local_model_policy: str = field(
        default_factory=lambda: os.getenv("LOCAL_MODEL_POLICY", "disabled")
    )
    local_policy_config: str = field(
        default_factory=lambda: os.getenv(
            "LOCAL_POLICY_CONFIG", "configs/local_model_policy.example.json"
        )
    )
    enable_local_gguf: bool = field(default_factory=lambda: env_bool("ENABLE_LOCAL_GGUF", False))
    local_gguf_n_ctx: int = field(default_factory=lambda: env_int("LOCAL_GGUF_N_CTX", 1024))
    local_gguf_threads: int = field(default_factory=lambda: env_int("LOCAL_GGUF_THREADS", 2))
    local_gguf_max_tokens: int = field(default_factory=lambda: env_int("LOCAL_GGUF_MAX_TOKENS", 64))
    local_gguf_timeout_s: float = field(
        default_factory=lambda: env_float("LOCAL_GGUF_TIMEOUT_S", 20.0)
    )
    local_gguf_temperature: float = field(
        default_factory=lambda: env_float("LOCAL_GGUF_TEMPERATURE", 0.0)
    )
    local_gguf_stop_sequences: tuple[str, ...] = field(
        default_factory=lambda: parse_stop_sequences(os.getenv("LOCAL_GGUF_STOP_SEQUENCES", ""))
    )
    gemma_judge_enabled: bool = field(default_factory=lambda: env_bool("GEMMA_JUDGE_ENABLED", True))
    thresholds: dict[str, float] = field(default_factory=load_thresholds)
    route_policy: RoutePolicy = field(
        default_factory=lambda: route_policy_from_thresholds(load_thresholds())
    )

    @property
    def remote_model_name(self) -> str:
        model, _ = select_ranked_model(
            self.allowed_models,
            self.fireworks_model_ranking,
            self.fireworks_model,
            self.strict_allowed_models,
        )
        return model

    @property
    def remote_configuration_error(self) -> str:
        _, error = select_ranked_model(
            self.allowed_models,
            self.fireworks_model_ranking,
            self.fireworks_model,
            self.strict_allowed_models,
        )
        return error

    @property
    def remote_enabled(self) -> bool:
        return (
            self.allow_remote
            and bool(self.fireworks_api_key)
            and bool(self.fireworks_base_url)
            and bool(self.remote_model_name)
        )
