from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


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


def parse_allowed_models(raw: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in raw.split(",") if item.strip())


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
    input_path: Path = field(default_factory=lambda: Path(os.getenv("INPUT_PATH", "/input/tasks.json")))
    output_path: Path = field(default_factory=lambda: Path(os.getenv("OUTPUT_PATH", "/output/results.json")))
    include_debug_metadata: bool = field(default_factory=lambda: env_bool("INCLUDE_DEBUG_METADATA", False))
    allow_remote: bool = field(default_factory=lambda: env_bool("ALLOW_REMOTE", True))
    fireworks_api_key: str = field(default_factory=lambda: os.getenv("FIREWORKS_API_KEY", ""))
    fireworks_base_url: str = field(
        default_factory=lambda: os.getenv("FIREWORKS_BASE_URL", "https://api.fireworks.ai/inference/v1")
    )
    fireworks_model: str = field(default_factory=lambda: os.getenv("FIREWORKS_MODEL", ""))
    allowed_models: tuple[str, ...] = field(default_factory=lambda: parse_allowed_models(os.getenv("ALLOWED_MODELS", "")))
    local_model_provider: str = field(default_factory=lambda: os.getenv("LOCAL_MODEL_PROVIDER", "heuristic"))
    local_model_path: str = field(default_factory=lambda: os.getenv("LOCAL_MODEL_PATH", ""))
    thresholds: dict[str, float] = field(default_factory=load_thresholds)

    @property
    def remote_model_name(self) -> str:
        if self.fireworks_model:
            return self.fireworks_model
        if self.allowed_models:
            return self.allowed_models[0]
        return ""

    @property
    def remote_enabled(self) -> bool:
        return self.allow_remote and bool(self.fireworks_api_key) and bool(self.remote_model_name)
