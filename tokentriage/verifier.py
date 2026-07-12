from __future__ import annotations

from tokentriage.answer_contract import infer_answer_contract
from tokentriage.schemas import CandidateAnswer, Task, VerificationResult
from tokentriage.validators import validate_answer


def verify_candidate(task: Task, candidate: CandidateAnswer | None) -> VerificationResult:
    """Independently validate objective output structure without semantic claims."""
    if candidate is None:
        return VerificationResult(score=0.0, is_valid=False, reasons=["no_candidate"])
    contract = infer_answer_contract(task)
    result = validate_answer(task, candidate.answer, contract)
    proof_level, semantic_reasons = _proof_assessment(task, candidate, result)
    result.reasons.insert(0, candidate.source)
    result.reasons.extend(semantic_reasons)
    result.proof_level = proof_level
    result.metadata.update(
        {
            "answer_contract": contract.kind,
            "contract_source": contract.source,
            "contract_confidence": contract.confidence,
            "proof_level": proof_level,
        }
    )
    return result


def accepted(task: Task, verification: VerificationResult, thresholds: dict[str, float]) -> bool:
    threshold = thresholds.get(task.task_type, thresholds.get("unknown", 0.90))
    return verification.is_valid and verification.score >= threshold


def _proof_assessment(
    task: Task, candidate: CandidateAnswer, result: VerificationResult
) -> tuple[str, list[str]]:
    """Classify what the local verifier has actually established.

    Structural validity is deliberately not treated as correctness.  The only
    general proof is a deterministic candidate that records complete input
    consumption; a small set of source-grounded checks is useful as a lower
    `checked` tier for experiments but must be gated explicitly by the router.
    """
    if not result.is_valid:
        return "rejected", ["semantic_not_established"]
    if bool(candidate.metadata.get("safe_proof")) and bool(
        candidate.metadata.get("entire_input_consumed")
    ):
        return "proven", ["safe_deterministic_proof"]

    if task.task_type == "ner" and _source_grounded_ner(task, candidate.answer):
        return "checked", ["ner_source_order_checked"]
    if task.task_type == "formatting" and contract_like_json(candidate.answer):
        return "checked", ["json_structure_checked"]
    return "structural", ["semantic_not_proven"]


def _source_grounded_ner(task: Task, answer: object) -> bool:
    if not isinstance(answer, list) or not answer or not all(isinstance(item, str) for item in answer):
        return False
    start = 0
    prompt = task.prompt
    for item in answer:
        index = prompt.find(item, start)
        if index < 0:
            return False
        start = index + len(item)
    return True


def contract_like_json(answer: object) -> bool:
    return isinstance(answer, (dict, list))
