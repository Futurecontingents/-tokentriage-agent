from __future__ import annotations

from tokentriage.answer_contract import AnswerContract, infer_answer_contract
from tokentriage.schemas import CandidateAnswer, Task, VerificationResult
from tokentriage.validators import validate_answer


def verify_candidate(
    task: Task,
    candidate: CandidateAnswer | None,
    contract: AnswerContract | None = None,
) -> VerificationResult:
    """Independently validate objective output structure without semantic claims."""
    if candidate is None:
        return VerificationResult(score=0.0, is_valid=False, reasons=["no_candidate"])
    active_contract = contract or infer_answer_contract(task)
    result = validate_answer(task, candidate.answer, active_contract)
    result.reasons.insert(0, candidate.source)
    result.metadata.update(
        {
            "answer_contract": active_contract.kind,
            "contract_source": active_contract.source,
            "contract_confidence": active_contract.confidence,
        }
    )
    return result


def accepted(task: Task, verification: VerificationResult, thresholds: dict[str, float]) -> bool:
    threshold = thresholds.get(task.task_type, thresholds.get("unknown", 0.90))
    return verification.is_valid and verification.score >= threshold
