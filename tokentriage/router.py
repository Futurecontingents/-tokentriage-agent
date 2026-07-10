from __future__ import annotations

import time
from time import perf_counter

from tokentriage.answer_contract import AnswerContract, infer_answer_contract
from tokentriage.cache import ExactAnswerCache, TokenUsageTracker
from tokentriage.config import RunMode, Settings
from tokentriage.diagnostics import write_diagnostic
from tokentriage.features import classify_task
from tokentriage.local_solvers import solve_deterministic
from tokentriage.local_solvers.deterministic import solve_safe_deterministic
from tokentriage.models import LocalGGUFSolver, LocalLLMSolver
from tokentriage.providers import FireworksProvider, RemoteFailure
from tokentriage.risk import RiskAssessment, assess_task_risk
from tokentriage.route_policy import accepts_candidate
from tokentriage.schemas import CandidateAnswer, Result, Task, VerificationResult
from tokentriage.verifier import verify_candidate


class TokenEfficientRouter:
    def __init__(
        self,
        settings: Settings,
        cache: ExactAnswerCache | None = None,
        usage: TokenUsageTracker | None = None,
        local_llm: LocalGGUFSolver | LocalLLMSolver | None = None,
        remote_provider: FireworksProvider | None = None,
        gemma_judge: object
        | None = None,  # Kept only for constructor compatibility with old experiments.
    ) -> None:
        self.settings = settings
        self.cache = cache or ExactAnswerCache()
        self.usage = usage or TokenUsageTracker()
        self.local_llm = local_llm or LocalLLMSolver(
            provider="disabled" if settings.accuracy_mode else settings.local_model_provider
        )
        self.remote_provider = remote_provider or FireworksProvider(settings)

    def solve_task(self, task: Task, mode: RunMode | None = None) -> Result:
        started = perf_counter()
        active_mode = mode or self.settings.run_mode
        task.task_type = classify_task(task)
        if self.settings.accuracy_mode:
            result = self._solve_accuracy(task, active_mode)
        elif active_mode == "remote_all":
            result = self._remote_with_validation(
                task, active_mode, infer_answer_contract(task), self._metadata(task, active_mode)
            )
        else:
            result = self._solve_legacy_without_rejected_fallback(task, active_mode)
        result.metadata["latency_ms"] = round((perf_counter() - started) * 1000, 3)
        write_diagnostic(self.settings.diagnostics_path, task, result)
        return result

    def _solve_accuracy(self, task: Task, mode: RunMode) -> Result:
        contract = infer_answer_contract(task)
        metadata = self._metadata(task, mode, contract)
        if mode == "remote_all":
            return self._remote_with_validation(task, mode, contract, metadata)

        cached = self._accepted_cache_get(task, contract)
        if cached:
            verification = verify_candidate(task, cached)
            return self._result(task, cached, "cache", verification, metadata)

        deterministic = solve_safe_deterministic(task, contract)
        metadata["deterministic_solver_attempted"] = deterministic is not None
        if deterministic:
            verification = self._record_attempt(task, deterministic, metadata)
            proof = bool(deterministic.metadata.get("safe_proof")) and bool(
                deterministic.metadata.get("entire_input_consumed")
            )
            if proof and contract.known and verification.is_valid:
                self._cache_accepted(task, deterministic, contract)
                return self._result(
                    task, deterministic, deterministic.source, verification, metadata
                )
            metadata["deterministic_reason"] = "safe_proof_or_contract_validation_failed"
        else:
            metadata["deterministic_reason"] = "not_in_formal_whitelist"

        if mode == "local_only":
            return self._empty_result(task, metadata, "no_valid_safe_deterministic_answer")
        return self._remote_with_validation(task, mode, contract, metadata)

    def _solve_legacy_without_rejected_fallback(self, task: Task, mode: RunMode) -> Result:
        risk = assess_task_risk(task, task.task_type)
        contract = infer_answer_contract(task)
        metadata = self._metadata(task, mode, contract, risk)
        cached = self._accepted_cache_get(task, contract)
        if cached:
            return self._result(task, cached, "cache", verify_candidate(task, cached), metadata)

        candidate = solve_deterministic(task)
        if candidate:
            verification = self._record_attempt(task, candidate, metadata)
            if risk.allow_deterministic and accepts_candidate(
                task.task_type, candidate, verification, self.settings.route_policy
            ):
                self._cache_accepted(task, candidate, contract)
                return self._result(task, candidate, candidate.source, verification, metadata)
            metadata["deterministic_reason"] = "rejected_by_policy_or_verifier"

        if mode == "local_only":
            return self._empty_result(task, metadata, "local_candidate_rejected")
        return self._remote_with_validation(task, mode, contract, metadata)

    def _remote_with_validation(
        self,
        task: Task,
        mode: RunMode,
        contract: AnswerContract,
        metadata: dict[str, object],
    ) -> Result:
        if not self.settings.allow_remote:
            metadata["fallback_reason"] = "remote_disabled"
            return self._empty_result(task, metadata, "remote_disabled")
        attempts: list[dict[str, object]] = []
        retry_task = task
        for attempt in range(1, self.settings.max_remote_attempts + 1):
            try:
                remote = self.remote_provider.solve(retry_task)
                self.usage.record_remote_call(task.prompt, remote.answer)
                verification = verify_candidate(task, remote)
                raw_diagnostics = remote.metadata.get("remote_diagnostics", {})
                provider_diagnostics = raw_diagnostics if isinstance(raw_diagnostics, dict) else {}
                finish_reason = str(provider_diagnostics.get("finish_reason", "")).lower()
                if finish_reason in {"length", "max_tokens"}:
                    verification = VerificationResult(0.0, False, ["truncated_response"])
                record: dict[str, object] = {
                    "attempt": attempt,
                    "model": remote.metadata.get("model", ""),
                    "validation_valid": verification.is_valid,
                    "validation_reasons": verification.reasons,
                    "parse_method": provider_diagnostics.get("parse_method", "")
                    if isinstance(provider_diagnostics, dict)
                    else "",
                    "parse_error": provider_diagnostics.get("parse_error", "")
                    if isinstance(provider_diagnostics, dict)
                    else "",
                    "finish_reason": finish_reason,
                }
                attempts.append(record)
                metadata.update(
                    {
                        "model": remote.metadata.get("model", ""),
                        "remote_usage": remote.metadata.get("usage", {}),
                        "parse_method": record["parse_method"],
                        "parse_error": record["parse_error"],
                    }
                )
                if verification.is_valid:
                    self._cache_accepted(task, remote, contract)
                    metadata["remote_attempts"] = attempts
                    return self._result(task, remote, remote.source, verification, metadata)
                if (
                    attempt >= self.settings.max_remote_attempts
                    or not self.settings.enable_format_repair
                ):
                    break
                metadata["repair_attempted"] = True
                retry_task = _repair_task(
                    task,
                    contract,
                    str(provider_diagnostics.get("raw_response", "")),
                    "; ".join(verification.reasons),
                )
            except RemoteFailure as exc:
                attempts.append(
                    {
                        "attempt": attempt,
                        "error_category": exc.category,
                        "error": str(exc),
                        "http_status": exc.status_code,
                        "retry_after_s": exc.retry_after_s,
                    }
                )
                can_failover_model = exc.model_specific and bool(
                    self.settings.fireworks_secondary_model
                )
                if attempt >= self.settings.max_remote_attempts or (
                    not exc.retryable and not can_failover_model
                ):
                    break
                if can_failover_model:
                    retry_task = _task_with_model_override(
                        task, self.settings.fireworks_secondary_model
                    )
                if exc.retry_after_s:
                    time.sleep(min(60.0, exc.retry_after_s))
            except Exception as exc:  # noqa: BLE001 - a provider must never break a task batch
                attempts.append(
                    {
                        "attempt": attempt,
                        "error_category": "unexpected",
                        "error": type(exc).__name__,
                    }
                )
                break
        metadata["remote_attempts"] = attempts
        metadata["fallback_reason"] = "remote_attempts_exhausted"
        if attempts and attempts[-1].get("error_category") in {
            "configuration",
            "invalid_model",
            "authentication",
        }:
            metadata["remote_unavailable"] = str(attempts[-1].get("error", "remote unavailable"))
            return self._empty_result(
                task, metadata, "remote_unavailable", route="remote_unavailable"
            )
        return self._empty_result(task, metadata, "remote_attempts_exhausted")

    def _accepted_cache_get(self, task: Task, contract: AnswerContract) -> CandidateAnswer | None:
        if self.settings.disable_cache:
            return None
        candidate = self.cache.get(task, identity=self._cache_identity(contract))
        if candidate is None:
            return None
        return candidate if verify_candidate(task, candidate).is_valid else None

    def _cache_accepted(
        self, task: Task, candidate: CandidateAnswer, contract: AnswerContract
    ) -> None:
        if self.settings.disable_cache:
            return
        if verify_candidate(task, candidate).is_valid:
            self.cache.set(task, candidate, identity=self._cache_identity(contract))

    def _cache_identity(self, contract: AnswerContract) -> str:
        return f"accuracy={self.settings.accuracy_mode}|model={self.settings.remote_model_name}|contract={contract.kind}"

    def _metadata(
        self,
        task: Task,
        mode: RunMode,
        contract: AnswerContract | None = None,
        risk: RiskAssessment | None = None,
    ) -> dict[str, object]:
        active_contract = contract or infer_answer_contract(task)
        return {
            "task_type": task.task_type,
            "mode": mode,
            "accuracy_mode": self.settings.accuracy_mode,
            "answer_contract": active_contract.kind,
            "answer_contract_source": active_contract.source,
            "remote_configured": self.settings.remote_enabled,
            "local_model_role": self.settings.local_model_role,
            "local_llm_skipped": "accuracy_mode_disabled" if self.settings.accuracy_mode else "",
            "risk_level": risk.level if risk else "",
            "risk_reasons": risk.reasons if risk else [],
            "attempts": [],
        }

    @staticmethod
    def _record_attempt(
        task: Task, candidate: CandidateAnswer, metadata: dict[str, object]
    ) -> VerificationResult:
        verification = verify_candidate(task, candidate)
        attempts = metadata.setdefault("attempts", [])
        if isinstance(attempts, list):
            attempts.append(
                {
                    "source": candidate.source,
                    "score": round(verification.score, 4),
                    "valid": verification.is_valid,
                    "reasons": verification.reasons,
                }
            )
        return verification

    def _result(
        self,
        task: Task,
        candidate: CandidateAnswer,
        route: str,
        verification: VerificationResult,
        metadata: dict[str, object],
    ) -> Result:
        metadata["verification_reasons"] = verification.reasons
        return Result(task.id, candidate.answer, route, verification.score, metadata)

    def _empty_result(
        self, task: Task, metadata: dict[str, object], reason: str, route: str = "no_answer"
    ) -> Result:
        metadata["verification_reasons"] = [reason]
        return Result(task.id, _empty_answer(infer_answer_contract(task)), route, 0.0, metadata)


def _repair_task(task: Task, contract: AnswerContract, response: str, error: str) -> Task:
    prompt = (
        "The previous response did not satisfy the required output contract.\n"
        f"Original task:\n{task.prompt}\n"
        f"Required output contract:\n{contract.describe()}\n"
        f"Previous response:\n{response}\n"
        f"Validation error:\n{error}\n"
        "Return only a corrected final answer in the required format. Do not include explanation or Markdown."
    )
    return Task(
        id=task.id,
        prompt=prompt,
        task_type=task.task_type,
        metadata=dict(task.metadata),
        raw=task.raw,
    )


def _task_with_model_override(task: Task, model: str) -> Task:
    metadata = {**task.metadata, "_fireworks_model_override": model}
    return Task(
        id=task.id, prompt=task.prompt, task_type=task.task_type, metadata=metadata, raw=task.raw
    )


def _empty_answer(contract: AnswerContract) -> object:
    if contract.kind in {"ordered_list", "list_of_strings", "json_array"}:
        return []
    if contract.kind == "json_object":
        return {}
    return ""
