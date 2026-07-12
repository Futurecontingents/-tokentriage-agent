from __future__ import annotations

from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Any


class ProofLevel(StrEnum):
    EXACT = "EXACT"
    CHECKED = "CHECKED"
    STRUCTURAL = "STRUCTURAL"
    HEURISTIC = "HEURISTIC"
    MODEL_ONLY = "MODEL_ONLY"
    ABSTAIN = "ABSTAIN"


@dataclass(frozen=True, slots=True)
class Candidate:
    """A proof-carrying answer proposal; engines never decide escalation."""

    answer: Any
    source: str
    domain: str
    contract: str
    confidence: float
    proof_level: ProofLevel
    evidence: tuple[str, ...] = ()
    consumed_input: bool = False
    verifier_status: str = "not_run"
    abstain_reason: str | None = None
    metadata: tuple[tuple[str, str], ...] = ()

    def __post_init__(self) -> None:
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("candidate confidence must be between 0.0 and 1.0")
        if self.proof_level is ProofLevel.ABSTAIN:
            if self.abstain_reason is None:
                raise ValueError("abstaining candidates require an abstain_reason")
        elif self.abstain_reason is not None:
            raise ValueError("non-abstaining candidates cannot have an abstain_reason")

    @property
    def is_abstention(self) -> bool:
        return self.proof_level is ProofLevel.ABSTAIN

    def with_verifier_status(self, status: str) -> Candidate:
        return replace(self, verifier_status=status)

    @classmethod
    def abstain(
        cls,
        *,
        source: str,
        domain: str,
        contract: str,
        reason: str,
        evidence: tuple[str, ...] = (),
    ) -> Candidate:
        return cls(
            answer=None,
            source=source,
            domain=domain,
            contract=contract,
            confidence=0.0,
            proof_level=ProofLevel.ABSTAIN,
            evidence=evidence,
            consumed_input=False,
            verifier_status="abstain",
            abstain_reason=reason,
        )
