from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from tokentriage.model_registry import (
    CRITIC,
    DIRECT_ANSWER,
    FALLBACK,
    REPAIR,
    SEMANTIC_PARSER,
    VERIFIER,
    RuntimeModelRegistry,
)

RUNTIME_ROLES = (
    DIRECT_ANSWER,
    SEMANTIC_PARSER,
    CRITIC,
    VERIFIER,
    REPAIR,
    FALLBACK,
)


@dataclass(frozen=True, slots=True)
class RoleMeasurement:
    model_id: str
    role: str
    correct: int
    total: int
    provider_tokens: int
    latency_ms: float
    failures: int = 0

    @property
    def accuracy(self) -> float:
        return self.correct / self.total if self.total else 0.0

    @property
    def accuracy_per_1k_tokens(self) -> float:
        if self.provider_tokens <= 0:
            return 0.0
        return self.accuracy * 1000.0 / self.provider_tokens


class RuntimeArchitectureSelector:
    """Role selector driven by runtime IDs and optional tournament measurements."""

    def __init__(
        self,
        registry: RuntimeModelRegistry,
        measurements: Iterable[RoleMeasurement] = (),
    ) -> None:
        self.registry = registry
        self.measurements = tuple(measurements)

    def choose(self, role: str, *, exclude: Iterable[str] = ()) -> str:
        excluded = set(exclude)
        eligible = set(self.registry.model_ids) - excluded
        measured = [
            row
            for row in self.measurements
            if row.role == role and row.model_id in eligible and row.total > 0
        ]
        if measured:
            return min(
                measured,
                key=lambda row: (
                    -row.accuracy,
                    row.failures,
                    row.provider_tokens,
                    row.latency_ms,
                    row.model_id.casefold(),
                ),
            ).model_id
        return self.registry.select_for_role(role, exclude=excluded)

    def assignment(self) -> dict[str, str]:
        direct = self.choose(DIRECT_ANSWER)
        parser = self.choose(SEMANTIC_PARSER)
        critic = self.choose(CRITIC, exclude=(parser,)) or self.choose(CRITIC)
        fallback = self.choose(FALLBACK, exclude=(direct,)) or self.choose(FALLBACK)
        return {
            DIRECT_ANSWER: direct,
            SEMANTIC_PARSER: parser,
            CRITIC: critic,
            VERIFIER: self.choose(VERIFIER),
            REPAIR: self.choose(REPAIR),
            FALLBACK: fallback,
        }
