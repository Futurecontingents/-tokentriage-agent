from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

KNOWN_TASK_TYPES = {
    "math",
    "logic",
    "code_debug",
    "code_generation",
    "factual_qa",
    "sentiment",
    "ner",
    "summarization",
    "formatting",
    "unknown",
}


@dataclass(slots=True)
class Task:
    id: str
    prompt: str
    task_type: str = "unknown"
    metadata: dict[str, Any] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class CandidateAnswer:
    answer: Any
    confidence: float
    source: str
    rationale: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def has_answer(self) -> bool:
        return self.answer is not None and str(self.answer).strip() != ""


@dataclass(slots=True)
class VerificationResult:
    score: float
    is_valid: bool
    reasons: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    proof_level: str = "unknown"


@dataclass(slots=True)
class Result:
    id: str
    answer: Any
    route: str
    confidence: float
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_public_dict(self, include_debug: bool = False) -> dict[str, Any]:
        payload: dict[str, Any] = {"task_id": self.id, "answer": self.answer}
        if include_debug:
            payload.update(
                {
                    "route": self.route,
                    "confidence": round(float(self.confidence), 4),
                    "metadata": self.metadata,
                }
            )
        return payload
