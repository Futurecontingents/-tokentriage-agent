from __future__ import annotations

import sys
import time
from time import perf_counter

from tokentriage.answer_contract import AnswerContract, infer_answer_contract
from tokentriage.cache import ExactAnswerCache, TokenUsageTracker
from tokentriage.config import RunMode, Settings
from tokentriage.diagnostics import write_diagnostic
from tokentriage.features import classify_task
from tokentriage.local_engines.candidate import ProofLevel
from tokentriage.local_engines.super_router import SuperRouterLocalEngine
from tokentriage.local_solvers import solve_deterministic
from tokentriage.local_solvers.deterministic import solve_safe_deterministic
from tokentriage.models.local_llm import LocalLLMSolver
from tokentriage.prompts.specialists import (
    N0_SPECIALIST_PROMPT_VERSION,
    apply_specialist_contract,
    classify_specialist_category,
)
from tokentriage.providers import FireworksProvider, RemoteFailure
from tokentriage.risk import RiskAssessment, assess_task_risk
from tokentriage.route_policy import accepts_candidate
from tokentriage.schemas import CandidateAnswer, Result, Task, VerificationResult
from tokentriage.semantic import SemanticToolResult
from tokentriage.semantic_ner import (
    SEMANTIC_NER_VERIFIER_VERSION,
    SEMANTIC_NER_VERSION,
    analyze_ner_task,
    verify_ner_answer,
)
from tokentriage.verifier import verify_candidate


class TokenEfficientRouter:
    def __init__(
        self,
        settings: Settings,
        cache: ExactAnswerCache | None = None,
        usage: TokenUsageTracker | None = None,
        local_llm: LocalLLMSolver | None = None,
        remote_provider: FireworksProvider | None = None,
        gemma_judge: object
        | None = None,  # Kept only for constructor compatibility with old experiments.
        super_router_local: SuperRouterLocalEngine | None = None,
    ) -> None:
        self.settings = settings
        self.cache = cache or ExactAnswerCache()
        self.usage = usage or TokenUsageTracker()
        self.local_llm = local_llm or LocalLLMSolver(
            provider="disabled" if settings.accuracy_mode else settings.local_model_provider
        )
        self.remote_provider = remote_provider or FireworksProvider(settings)
        self.super_router_local = super_router_local
        if self.super_router_local is None and settings.super_router_enabled:
            knowledge_path = (
                settings.super_router_knowledge_path
                if settings.super_router_knowledge_enabled
                and settings.super_router_knowledge_path.is_file()
                else None
            )
            self.super_router_local = SuperRouterLocalEngine(knowledge_path)
        self.deadline: float | None = None

    def set_deadline(self, deadline: float | None) -> None:
        self.deadline = deadline
        setter = getattr(self.remote_provider, "set_deadline", None)
        if callable(setter):
            setter(deadline)

    def solve_task(self, task: Task, mode: RunMode | None = None) -> Result:
        started = perf_counter()
        active_mode = mode or self.settings.run_mode
        task.task_type = classify_task(task)
        semantic = analyze_ner_task(task) if self.settings.enable_semantic_ner else None
        semantic_bypass = self._semantic_exact_bypass(task, active_mode, semantic)
        if semantic_bypass is not None:
            semantic_bypass.metadata["latency_ms"] = round((perf_counter() - started) * 1000, 3)
            self._write_diagnostic(task, semantic_bypass)
            return semantic_bypass
        if self.settings.accuracy_mode:
            result = self._solve_accuracy(task, active_mode, semantic)
        elif active_mode == "remote_all":
            result = self._remote_with_validation(
                task, active_mode, self._answer_contract(task), self._metadata(task, active_mode), semantic
            )
        else:
            result = self._solve_legacy_without_rejected_fallback(task, active_mode, semantic)
        if semantic is not None:
            result.metadata.setdefault("semantic_ner", semantic.diagnostic_metadata())
        result.metadata["latency_ms"] = round((perf_counter() - started) * 1000, 3)
        self._write_diagnostic(task, result)
        return result

    def _solve_accuracy(
        self, task: Task, mode: RunMode, semantic: SemanticToolResult | None = None
    ) -> Result:
        contract = self._answer_contract(task)
        metadata = self._metadata(task, mode, contract)
        if mode == "remote_all":
            return self._remote_with_validation(task, mode, contract, metadata, semantic)

        cached = self._accepted_cache_get(task, contract)
        if cached:
            verification = verify_candidate(task, cached, contract)
            return self._result(task, cached, "cache", verification, metadata)

        if (
            self.settings.super_router_enabled
            and self.settings.super_router_exact_enabled
            and self.super_router_local is not None
        ):
            local_result = self.super_router_local.solve(task.prompt)
            candidate = local_result.candidate
            metadata["super_router"] = {
                "domains": local_result.classification.domains,
                "classifier_confidence": local_result.classification.confidence,
                "contract": local_result.contract.kind,
                "candidate_source": candidate.source,
                "proof_level": candidate.proof_level.value,
                "evidence": candidate.evidence,
                "verifier_reasons": local_result.verification.reasons,
            }
            accepted_proof = candidate.proof_level in {
                ProofLevel.EXACT,
                ProofLevel.CHECKED,
                ProofLevel.STRUCTURAL,
            }
            if (
                not candidate.is_abstention
                and candidate.consumed_input
                and accepted_proof
                and local_result.verification.is_valid
            ):
                routed = CandidateAnswer(
                    answer=candidate.answer,
                    confidence=candidate.confidence,
                    source=f"super_router_{candidate.source}",
                    rationale="proof-carrying super-router local candidate",
                    metadata={
                        "safe_proof": candidate.proof_level is ProofLevel.EXACT,
                        "entire_input_consumed": candidate.consumed_input,
                        "proof_level": candidate.proof_level.value,
                    },
                )
                verification = VerificationResult(
                    score=local_result.verification.score,
                    is_valid=local_result.verification.is_valid,
                    reasons=list(local_result.verification.reasons),
                    metadata={"super_router_domain": candidate.domain},
                )
                return self._result(task, routed, routed.source, verification, metadata)
            metadata["super_router_reason"] = candidate.abstain_reason or "verification_rejected"

        deterministic = solve_safe_deterministic(task, contract)
        metadata["deterministic_solver_attempted"] = deterministic is not None
        if deterministic:
            verification = self._record_attempt(task, deterministic, metadata, contract)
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
        return self._remote_with_validation(task, mode, contract, metadata, semantic)

    def _solve_legacy_without_rejected_fallback(
        self, task: Task, mode: RunMode, semantic: SemanticToolResult | None = None
    ) -> Result:
        risk = assess_task_risk(task, task.task_type)
        contract = self._answer_contract(task)
        metadata = self._metadata(task, mode, contract, risk)
        cached = self._accepted_cache_get(task, contract)
        if cached:
            return self._result(
                task, cached, "cache", verify_candidate(task, cached, contract), metadata
            )

        candidate = solve_deterministic(task)
        if candidate:
            verification = self._record_attempt(task, candidate, metadata, contract)
            if risk.allow_deterministic and accepts_candidate(
                task.task_type, candidate, verification, self.settings.route_policy
            ):
                self._cache_accepted(task, candidate, contract)
                return self._result(task, candidate, candidate.source, verification, metadata)
            metadata["deterministic_reason"] = "rejected_by_policy_or_verifier"

        if mode == "local_only":
            return self._empty_result(task, metadata, "local_candidate_rejected")
        return self._remote_with_validation(task, mode, contract, metadata, semantic)

    def _remote_with_validation(
        self,
        task: Task,
        mode: RunMode,
        contract: AnswerContract,
        metadata: dict[str, object],
        semantic: SemanticToolResult | None = None,
    ) -> Result:
        if not self.settings.allow_remote:
            metadata["fallback_reason"] = "remote_disabled"
            return self._empty_result(task, metadata, "remote_disabled")
        attempts: list[dict[str, object]] = []
        retry_task = task
        preserved_remote: tuple[CandidateAnswer, VerificationResult] | None = None
        for attempt in range(1, self.settings.max_remote_attempts + 1):
            remaining = self._remaining_time()
            required_call_budget = float(
                task.metadata.get(
                    "_deadline_primary_budget_s",
                    self.settings.remote_connect_timeout_s + self.settings.remote_read_timeout_s,
                )
            )
            if remaining is not None and remaining < required_call_budget:
                attempts.append(
                    {
                        "attempt": attempt,
                        "error_category": "deadline",
                        "error": "insufficient time for bounded remote call",
                        "remaining_s": round(max(0.0, remaining), 3),
                        "required_call_budget_s": round(required_call_budget, 3),
                    }
                )
                metadata["remote_attempts"] = attempts
                metadata["fallback_reason"] = "deadline_before_remote_call"
                return self._empty_result(task, metadata, "deadline_before_remote_call")
            try:
                remote = self.remote_provider.solve(retry_task)
                self.usage.record_remote_call(task.prompt, remote.answer)
                verification = verify_candidate(task, remote, contract)
                semantic_feedback = ""
                if semantic is not None and semantic.recognized and semantic.supported:
                    semantic_verification = verify_ner_answer(task, remote.answer, semantic)
                    metadata["semantic_ner_verification"] = semantic_verification.diagnostic_metadata()
                    if not semantic_verification.verified:
                        semantic_feedback = "; ".join(semantic_verification.failure_reasons)
                        verification = VerificationResult(
                            0.0,
                            False,
                            [f"semantic_ner:{reason}" for reason in semantic_verification.failure_reasons],
                        )
                raw_diagnostics = remote.metadata.get("remote_diagnostics", {})
                provider_diagnostics = raw_diagnostics if isinstance(raw_diagnostics, dict) else {}
                finish_reason = str(provider_diagnostics.get("finish_reason", "")).lower()
                if finish_reason in {"length", "max_tokens"}:
                    verification = VerificationResult(0.0, False, ["truncated_response"])
                record: dict[str, object] = {
                    "attempt": attempt,
                    "model": remote.metadata.get("model", ""),
                    "usage": remote.metadata.get("usage", {}),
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
                        "specialist_category": remote.metadata.get(
                            "specialist_category", metadata.get("specialist_category", "unknown")
                        ),
                        "specialist_confidence": remote.metadata.get(
                            "specialist_confidence", metadata.get("specialist_confidence", 0.0)
                        ),
                        "specialist_reason": remote.metadata.get(
                            "specialist_reason", metadata.get("specialist_reason", "")
                        ),
                        "specialist_prompt_applied": remote.metadata.get(
                            "specialist_prompt_applied",
                            metadata.get("specialist_prompt_applied", False),
                        ),
                        "specialist_prompt_version": remote.metadata.get(
                            "specialist_prompt_version",
                            metadata.get("specialist_prompt_version", "generic"),
                        ),
                    }
                )
                if verification.is_valid:
                    self._cache_accepted(task, remote, contract)
                    metadata["remote_attempts"] = attempts
                    return self._result(task, remote, remote.source, verification, metadata)
                can_use_alternate_summary_repair = (
                    self.settings.enable_alternate_model_repair
                    and contract.kind == "constrained_prose"
                    and bool(self.settings.fireworks_secondary_model)
                    and (
                        getattr(self.remote_provider, "production_allowed_models", None) is None
                        or self.settings.fireworks_secondary_model
                        in self.remote_provider.production_allowed_models
                    )
                    and self.settings.fireworks_secondary_model
                    != str(remote.metadata.get("model", ""))
                )
                can_attempt_objective_repair = (
                    attempt < self.settings.max_remote_attempts
                    and bool(task.metadata.get("_deadline_optional_allowed", True))
                    and (
                        self.settings.enable_format_repair
                        or can_use_alternate_summary_repair
                    )
                )
                if (
                    self.settings.preserve_remote_candidate
                    and remote.answer not in ("", None)
                    and preserved_remote is None
                ):
                    preserved_remote = (remote, verification)
                if (
                    self.settings.preserve_remote_candidate
                    and remote.answer not in ("", None)
                    and not can_attempt_objective_repair
                ):
                    selected_remote, selected_verification = preserved_remote or (
                        remote,
                        verification,
                    )
                    metadata["remote_attempts"] = attempts
                    metadata["candidate_preserved_after_validation"] = True
                    return self._result(
                        task,
                        selected_remote,
                        "remote_fireworks_preserved",
                        selected_verification,
                        metadata,
                    )
                if not can_attempt_objective_repair:
                    break
                metadata["repair_attempted"] = True
                retry_task = _repair_task(
                    task,
                    contract,
                    str(provider_diagnostics.get("raw_response", "")),
                    "; ".join(verification.reasons),
                    semantic_feedback=semantic_feedback,
                )
                if can_use_alternate_summary_repair:
                    retry_task = _task_with_model_override(
                        retry_task,
                        self.settings.fireworks_secondary_model,
                    )
                    metadata["alternate_model_repair"] = self.settings.fireworks_secondary_model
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
                if (
                    attempt >= self.settings.max_remote_attempts
                    or not bool(task.metadata.get("_deadline_optional_allowed", True))
                    or (
                    not exc.retryable and not can_failover_model
                    )
                ):
                    break
                if can_failover_model:
                    retry_task = _task_with_model_override(
                        task, self.settings.fireworks_secondary_model
                    )
                if exc.retry_after_s:
                    remaining = self._remaining_time()
                    sleep_budget = min(60.0, exc.retry_after_s)
                    if remaining is not None:
                        sleep_budget = min(
                            sleep_budget,
                            max(0.0, remaining - required_call_budget),
                        )
                    if sleep_budget > 0:
                        time.sleep(sleep_budget)
            except Exception as exc:  # noqa: BLE001 - a provider must never break a task batch
                attempts.append(
                    {
                        "attempt": attempt,
                        "error_category": "unexpected",
                        "error": type(exc).__name__,
                    }
                )
                break
        if preserved_remote is not None:
            selected_remote, selected_verification = preserved_remote
            metadata["remote_attempts"] = attempts
            metadata["candidate_preserved_after_validation"] = True
            return self._result(
                task,
                selected_remote,
                "remote_fireworks_preserved",
                selected_verification,
                metadata,
            )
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
        candidate = self.cache.get(task, identity=self._cache_identity(contract, task))
        if candidate is None:
            return None
        return candidate if verify_candidate(task, candidate, contract).is_valid else None

    def _cache_accepted(
        self, task: Task, candidate: CandidateAnswer, contract: AnswerContract
    ) -> None:
        if self.settings.disable_cache:
            return
        if verify_candidate(task, candidate, contract).is_valid:
            self.cache.set(task, candidate, identity=self._cache_identity(contract, task))

    def _cache_identity(self, contract: AnswerContract, task: Task | None = None) -> str:
        specialist = classify_specialist_category(task) if task is not None else None
        specialist_applied = bool(
            self.settings.enable_category_prompts and specialist and specialist.specialized
        )
        specialist_category = specialist.category if specialist_applied and specialist else "generic"
        prompt_version = N0_SPECIALIST_PROMPT_VERSION if specialist_applied else "generic"
        return (
            f"accuracy={self.settings.accuracy_mode}"
            f"|model={self.settings.remote_model_name}"
            f"|contract={contract.kind}"
            f"|prompt_style={self.settings.fireworks_prompt_style}"
            f"|response_mode={self.settings.fireworks_response_mode}"
            f"|reasoning_mode={self.settings.fireworks_reasoning_mode}"
            f"|run_mode={self.settings.run_mode}"
            f"|max_remote_attempts={self.settings.max_remote_attempts}"
            f"|preserve_remote_candidate={self.settings.preserve_remote_candidate}"
            f"|format_repair={self.settings.enable_format_repair}"
            f"|adaptive_resampling={self.settings.enable_adaptive_resampling}"
            f"|adjudication={self.settings.enable_adjudication}"
            f"|local_role={self.settings.local_model_role}"
            f"|local_provider={self.settings.local_model_provider}"
            f"|local_gguf={self.settings.enable_local_gguf}"
            f"|specialist={specialist_category}"
            f"|prompt_version={prompt_version}"
            f"|semantic_ner={self.settings.enable_semantic_ner}"
            f"|semantic_ner_version={SEMANTIC_NER_VERSION}"
            f"|semantic_ner_verifier={SEMANTIC_NER_VERIFIER_VERSION}"
        )

    def _semantic_exact_bypass(
        self, task: Task, mode: RunMode, semantic: SemanticToolResult | None
    ) -> Result | None:
        if (
            semantic is None
            or not semantic.recognized
            or not semantic.supported
            or not semantic.verified
            or semantic.candidate_answer is None
        ):
            return None
        contract = self._answer_contract(task)
        candidate = CandidateAnswer(
            answer=semantic.candidate_answer,
            confidence=semantic.confidence,
            source=semantic.route_name,
            rationale="exact source-span semantic proof",
            metadata={
                "safe_proof": True,
                "entire_input_consumed": True,
                "semantic_ner_version": SEMANTIC_NER_VERSION,
            },
        )
        verification = verify_candidate(task, candidate, contract)
        if not verification.is_valid:
            return None
        metadata = self._metadata(task, mode, contract)
        metadata["semantic_ner"] = semantic.diagnostic_metadata()
        self._cache_accepted(task, candidate, contract)
        return self._result(task, candidate, semantic.route_name, verification, metadata)

    def _metadata(
        self,
        task: Task,
        mode: RunMode,
        contract: AnswerContract | None = None,
        risk: RiskAssessment | None = None,
    ) -> dict[str, object]:
        active_contract = contract or self._answer_contract(task)
        specialist = classify_specialist_category(task)
        specialist_applied = self.settings.enable_category_prompts and specialist.specialized
        return {
            "task_type": task.task_type,
            "mode": mode,
            "accuracy_mode": self.settings.accuracy_mode,
            "answer_contract": active_contract.kind,
            "answer_contract_source": active_contract.source,
            "specialist_category": specialist.category,
            "specialist_confidence": specialist.confidence,
            "specialist_reason": specialist.reason,
            "specialist_prompt_applied": specialist_applied,
            "specialist_prompt_version": N0_SPECIALIST_PROMPT_VERSION
            if specialist_applied
            else "generic",
            "remote_configured": self.settings.remote_enabled,
            "local_model_role": self.settings.local_model_role,
            "super_router_enabled": self.settings.super_router_enabled,
            "local_llm_skipped": "accuracy_mode_disabled" if self.settings.accuracy_mode else "",
            "risk_level": risk.level if risk else "",
            "risk_reasons": risk.reasons if risk else [],
            "attempts": [],
        }

    def _record_attempt(
        self,
        task: Task,
        candidate: CandidateAnswer,
        metadata: dict[str, object],
        contract: AnswerContract,
    ) -> VerificationResult:
        verification = verify_candidate(task, candidate, contract)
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
        metadata["runtime_state"] = "REMOTE_FINAL" if route.startswith("remote_") else "LOCAL_FINAL"
        return Result(task.id, candidate.answer, route, verification.score, metadata)

    def _empty_result(
        self, task: Task, metadata: dict[str, object], reason: str, route: str = "no_answer"
    ) -> Result:
        metadata["verification_reasons"] = [reason]
        metadata["runtime_state"] = "SAFE_FAILURE"
        return Result(task.id, _empty_answer(self._answer_contract(task)), route, 0.0, metadata)

    def _answer_contract(self, task: Task) -> AnswerContract:
        contract = infer_answer_contract(task)
        if not self.settings.enable_category_prompts:
            return contract
        specialist = classify_specialist_category(task)
        return apply_specialist_contract(specialist, contract) if specialist.specialized else contract

    def _remaining_time(self) -> float | None:
        return None if self.deadline is None else self.deadline - perf_counter()

    def _write_diagnostic(self, task: Task, result: Result) -> None:
        try:
            write_diagnostic(self.settings.diagnostics_path, task, result)
        except OSError as exc:
            print(
                f"Diagnostics write failed for task {task.id!r} ({type(exc).__name__})",
                file=sys.stderr,
                flush=True,
            )


def _repair_task(
    task: Task, contract: AnswerContract, response: str, error: str, *, semantic_feedback: str = ""
) -> Task:
    semantic_line = (
        f"Semantic NER verification failures: {semantic_feedback}\n" if semantic_feedback else ""
    )
    prose_margin = ""
    if contract.kind == "constrained_prose" and contract.max_words is not None:
        conservative_target = max(1, contract.max_words - 1)
        prose_margin = (
            f"Use at most {conservative_target} whitespace-delimited words so the "
            f"hard limit of {contract.max_words} is not exceeded. Count before returning.\n"
        )
    prompt = (
        "The previous response did not satisfy the required output contract.\n"
        f"Original task:\n{task.prompt}\n"
        f"Required output contract:\n{contract.describe()}\n"
        f"Previous response:\n{response}\n"
        f"Validation error:\n{error}\n"
        f"{semantic_line}"
        f"{prose_margin}"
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
