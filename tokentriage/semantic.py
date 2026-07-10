from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class SemanticToolResult:
    """A no-side-effect semantic-tool outcome owned by the router."""

    recognized: bool
    supported: bool
    candidate_answer: object | None
    verified: bool
    confidence: float
    failure_reasons: tuple[str, ...] = ()
    evidence: tuple[dict[str, object], ...] = ()
    route_name: str = ""
    runtime_ms: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

    def diagnostic_metadata(self) -> dict[str, object]:
        """Return provenance without duplicating source text into diagnostics."""

        return {
            "recognized": self.recognized,
            "supported": self.supported,
            "verified": self.verified,
            "confidence": self.confidence,
            "failure_reasons": list(self.failure_reasons),
            "route_name": self.route_name,
            "runtime_ms": self.runtime_ms,
            "evidence_count": len(self.evidence),
            "evidence_spans": [
                {
                    "type": item.get("type", ""),
                    "start": item.get("start"),
                    "end": item.get("end"),
                }
                for item in self.evidence
            ],
            "metadata": self.metadata,
        }
