from __future__ import annotations

from time import perf_counter

from tokentriage.cache import ExactAnswerCache, TokenUsageTracker
from tokentriage.config import RunMode, Settings
from tokentriage.features import classify_task
from tokentriage.gemma_judge import GemmaDecision, GemmaJudge
from tokentriage.local_model_policy import LocalModelPolicySelection, resolve_local_model_policy
from tokentriage.local_solvers import solve_deterministic
from tokentriage.models import LocalGGUFSolver, LocalLLMSolver
from tokentriage.providers import FireworksProvider, RemoteUnavailable
from tokentriage.risk import RiskAssessment, assess_task_risk
from tokentriage.route_policy import accepts_candidate, policy_for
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
        gemma_judge: GemmaJudge | None = None,
    ) -> None:
        self.settings = settings
        self.cache = cache or ExactAnswerCache()
        self.usage = usage or TokenUsageTracker()
        self.local_model_policy = resolve_local_model_policy(settings)
        self.local_llm = local_llm or self._build_local_solver(settings, self.local_model_policy)
        self.remote_provider = remote_provider or FireworksProvider(settings)
        self.gemma_judge = gemma_judge or GemmaJudge(settings, provider=self.remote_provider)

    @staticmethod
    def _build_local_solver(
        settings: Settings,
        local_model_policy: LocalModelPolicySelection,
    ) -> LocalGGUFSolver | LocalLLMSolver:
        if local_model_policy.enabled:
            return LocalGGUFSolver(local_model_policy.to_gguf_config())
        return LocalLLMSolver(
            provider=settings.local_model_provider,
            model_path=settings.local_model_path,
        )

    def solve_task(self, task: Task, mode: RunMode | None = None) -> Result:
        started = perf_counter()
        active_mode = mode or self.settings.run_mode
        if active_mode == "local_only":
            result = self.solve_task_local_only(task)
        elif active_mode == "remote_all":
            result = self.solve_task_remote_all(task)
        else:
            result = self.solve_task_router(task)
        result.metadata["latency_ms"] = round((perf_counter() - started) * 1000, 3)
        return result

    def solve_task_router(self, task: Task) -> Result:
        task.task_type = classify_task(task)
        risk = assess_task_risk(task, task.task_type)
        route_metadata = self._route_metadata(task, "router", risk)

        cached = self.cache.get(task)
        if cached:
            verification = verify_candidate(task, cached)
            return Result(
                id=task.id,
                answer=cached.answer,
                route="cache",
                confidence=verification.score,
                metadata={**route_metadata, "verification_reasons": verification.reasons},
            )

        candidates: list[CandidateAnswer] = []

        deterministic = solve_deterministic(task)
        if deterministic:
            candidates.append(deterministic)
            if risk.allow_deterministic:
                result = self._maybe_accept(task, deterministic, route_metadata)
                if result:
                    return result
            else:
                route_metadata["deterministic_acceptance_deferred"] = "high_risk_prefer_remote"
                self._record_attempt(task, deterministic, route_metadata)

        if risk.allow_local_llm and self._local_solver_allowed(task, risk, route_metadata):
            local = self.local_llm.solve(task)
            if local:
                candidates.append(local)
                result = self._maybe_accept(task, local, route_metadata)
                if result:
                    return result
            self._record_local_solver_failure(route_metadata)
        else:
            route_metadata.setdefault("local_llm_skipped", "risk_disallowed")

        gemma_result = self._try_gemma_judge(task, risk, candidates, route_metadata)
        if gemma_result:
            return gemma_result

        remote_reason = self._remote_fallback_reason(task, risk, candidates, route_metadata)
        if remote_reason:
            route_metadata["remote_fallback_reason"] = remote_reason
            remote_result = self._try_remote(task, route_metadata)
            if remote_result:
                return remote_result

        best = self._best_candidate(candidates)
        if best:
            verification = verify_candidate(task, best)
            return Result(
                id=task.id,
                answer=best.answer,
                route=f"fallback_best_local:{best.source}",
                confidence=verification.score,
                metadata={**route_metadata, "verification_reasons": verification.reasons},
            )

        return Result(
            id=task.id,
            answer="",
            route="no_answer",
            confidence=0.0,
            metadata={**route_metadata, "verification_reasons": ["no_candidate_and_remote_failed"]},
        )

    def solve_task_local_only(self, task: Task) -> Result:
        task.task_type = classify_task(task)
        risk = assess_task_risk(task, task.task_type)
        route_metadata = self._route_metadata(task, "local_only", risk)

        cached = self.cache.get(task)
        if cached:
            verification = verify_candidate(task, cached)
            return Result(
                id=task.id,
                answer=cached.answer,
                route="cache",
                confidence=verification.score,
                metadata={**route_metadata, "verification_reasons": verification.reasons},
            )

        candidates: list[CandidateAnswer] = []
        deterministic = solve_deterministic(task)
        if deterministic:
            candidates.append(deterministic)
            if risk.allow_deterministic:
                result = self._maybe_accept(task, deterministic, route_metadata)
                if result:
                    return result
            else:
                route_metadata["deterministic_acceptance_deferred"] = "high_risk_local_only"
                self._record_attempt(task, deterministic, route_metadata)

        if risk.allow_local_llm and self._local_solver_allowed(task, risk, route_metadata):
            local = self.local_llm.solve(task)
            if local:
                candidates.append(local)
                result = self._maybe_accept(task, local, route_metadata)
                if result:
                    return result
            self._record_local_solver_failure(route_metadata)
        else:
            route_metadata.setdefault("local_llm_skipped", "risk_disallowed")

        best = self._best_candidate(candidates)
        if best:
            verification = verify_candidate(task, best)
            return Result(
                id=task.id,
                answer=best.answer,
                route=f"fallback_best_local:{best.source}",
                confidence=verification.score,
                metadata={**route_metadata, "verification_reasons": verification.reasons},
            )

        return Result(
            id=task.id,
            answer="",
            route="no_answer",
            confidence=0.0,
            metadata={**route_metadata, "verification_reasons": ["no_local_candidate"]},
        )

    def solve_task_remote_all(self, task: Task) -> Result:
        task.task_type = classify_task(task)
        risk = assess_task_risk(task, task.task_type)
        route_metadata = self._route_metadata(task, "remote_all", risk)

        try:
            remote = self.remote_provider.solve(task)
        except RemoteUnavailable as exc:
            return Result(
                id=task.id,
                answer="",
                route="remote_unavailable",
                confidence=0.0,
                metadata={**route_metadata, "remote_unavailable": str(exc)},
            )
        except Exception as exc:  # noqa: BLE001 - keep batch eval alive on one remote failure
            return Result(
                id=task.id,
                answer="",
                route="remote_error",
                confidence=0.0,
                metadata={**route_metadata, "remote_error": type(exc).__name__},
            )

        self.usage.record_remote_call(task.prompt, remote.answer)
        verification = verify_candidate(task, remote)
        self.cache.set(
            task,
            CandidateAnswer(
                answer=remote.answer,
                confidence=verification.score,
                source=remote.source,
                rationale=remote.rationale,
                metadata=remote.metadata,
            ),
        )
        return Result(
            id=task.id,
            answer=remote.answer,
            route=remote.source,
            confidence=verification.score,
            metadata={
                **route_metadata,
                "verification_reasons": verification.reasons,
                "remote_usage": remote.metadata.get("usage", {}),
                "model": remote.metadata.get("model", ""),
            },
        )

    def _route_metadata(self, task: Task, mode: RunMode, risk: RiskAssessment) -> dict[str, object]:
        return {
            "task_type": task.task_type,
            "attempts": [],
            "mode": mode,
            "router_strategy": self.settings.router_strategy,
            "local_model_policy": self.settings.local_model_policy,
            "local_model_policy_enabled": self.local_model_policy.enabled,
            "risk_level": risk.level,
            "risk_reasons": risk.reasons,
            "risk_prefer_remote": risk.prefer_remote,
        }

    def _local_solver_allowed(
        self,
        task: Task,
        risk: RiskAssessment,
        route_metadata: dict[str, object],
    ) -> bool:
        if not isinstance(self.local_llm, LocalGGUFSolver):
            return True
        allowed, reason = self.local_model_policy.allows_task(task.task_type, risk.level)
        if not allowed:
            route_metadata["local_llm_skipped"] = reason
        return allowed

    def _record_local_solver_failure(self, route_metadata: dict[str, object]) -> None:
        if isinstance(self.local_llm, LocalGGUFSolver) and self.local_llm.last_error:
            route_metadata["local_gguf_error"] = self.local_llm.last_error

    def _remote_fallback_reason(
        self,
        task: Task,
        risk: RiskAssessment,
        candidates: list[CandidateAnswer],
        route_metadata: dict[str, object],
    ) -> str:
        if not policy_for(self.settings.route_policy, task.task_type).allow_remote_fallback:
            route_metadata["remote_skipped"] = "route_policy_disallowed"
            return ""
        if not self.settings.allow_remote:
            route_metadata["remote_skipped"] = "remote_disabled"
            return ""

        if self.settings.router_strategy == "token_first":
            if risk.prefer_remote and not candidates:
                return "token_first_high_risk_no_local_candidate"
            route_metadata["remote_skipped"] = "token_first_kept_local_fallback"
            return ""

        if risk.prefer_remote:
            return "high_risk_prefer_remote"
        if risk.level == "medium":
            return "medium_risk_local_verification_failed"
        if not candidates:
            return "no_local_candidate"
        return "local_verification_failed"

    def _try_remote(self, task: Task, route_metadata: dict[str, object]) -> Result | None:
        try:
            remote = self.remote_provider.solve(task)
            self.usage.record_remote_call(task.prompt, remote.answer)
            verification = verify_candidate(task, remote)
            accepted_answer = CandidateAnswer(
                answer=remote.answer,
                confidence=verification.score,
                source=remote.source,
                rationale=remote.rationale,
                metadata=remote.metadata,
            )
            self.cache.set(task, accepted_answer)
            return Result(
                id=task.id,
                answer=remote.answer,
                route=remote.source,
                confidence=verification.score,
                metadata={
                    **route_metadata,
                    "verification_reasons": verification.reasons,
                    "remote_usage": remote.metadata.get("usage", {}),
                    "model": remote.metadata.get("model", ""),
                },
            )
        except RemoteUnavailable as exc:
            route_metadata["remote_unavailable"] = str(exc)
        except Exception as exc:  # noqa: BLE001 - one failed remote call should not kill entire batch
            route_metadata["remote_error"] = type(exc).__name__
        return None

    def _try_gemma_judge(
        self,
        task: Task,
        risk: RiskAssessment,
        candidates: list[CandidateAnswer],
        route_metadata: dict[str, object],
    ) -> Result | None:
        if self.settings.router_strategy != "accuracy_first":
            return None
        if not self.settings.allow_remote or not self.settings.gemma_judge_enabled:
            return None
        if risk.level != "medium" or not candidates:
            return None
        if not policy_for(self.settings.route_policy, task.task_type).allow_remote_fallback:
            return None

        best = self._best_candidate(candidates)
        if best is None:
            return None
        verification = verify_candidate(task, best)
        if verification.score >= 0.88 and verification.is_valid:
            return None

        decision: GemmaDecision | None
        if len(candidates) >= 2:
            decision = self.gemma_judge.arbitrate(task, candidates[:3])
        else:
            decision = self.gemma_judge.verify(task, best, verification.reasons)

        if decision is None:
            route_metadata["gemma_judge_skipped"] = "gemma_unavailable"
            return None

        route_metadata["gemma_judge"] = {
            "decision": decision.decision,
            "confidence": round(decision.confidence, 4),
            "reason": decision.reason,
            "chosen_index": decision.chosen_index,
            "model": decision.metadata.get("model", ""),
        }
        if not decision.accepts and decision.decision != "repair":
            return None

        answer = decision.answer
        candidate = CandidateAnswer(
            answer=answer,
            confidence=max(0.70, decision.confidence),
            source="gemma_judge",
            rationale=decision.reason or "Gemma judge accepted candidate",
            metadata={"model": decision.metadata.get("model", ""), "usage": decision.metadata.get("usage", {})},
        )
        final_verification = verify_candidate(task, candidate)
        if not final_verification.is_valid:
            return None

        self.cache.set(task, candidate)
        return Result(
            id=task.id,
            answer=answer,
            route="gemma_judge",
            confidence=min(0.90, max(decision.confidence, final_verification.score)),
            metadata={
                **route_metadata,
                "verification_reasons": final_verification.reasons,
                "remote_usage": decision.metadata.get("usage", {}),
                "model": decision.metadata.get("model", ""),
            },
        )

    def _maybe_accept(
        self,
        task: Task,
        candidate: CandidateAnswer,
        route_metadata: dict[str, object],
    ) -> Result | None:
        verification = self._record_attempt(task, candidate, route_metadata)
        if accepts_candidate(task.task_type, candidate, verification, self.settings.route_policy):
            self.cache.set(task, candidate)
            return Result(
                id=task.id,
                answer=candidate.answer,
                route=candidate.source,
                confidence=verification.score,
                metadata={**route_metadata, "verification_reasons": verification.reasons},
            )
        return None

    @staticmethod
    def _record_attempt(
        task: Task,
        candidate: CandidateAnswer,
        route_metadata: dict[str, object],
    ) -> VerificationResult:
        verification = verify_candidate(task, candidate)
        attempts = route_metadata.setdefault("attempts", [])
        if isinstance(attempts, list):
            attempts.append(
                {
                    "source": candidate.source,
                    "score": round(verification.score, 4),
                    "reasons": verification.reasons,
                }
            )
        return verification

    @staticmethod
    def _best_candidate(candidates: list[CandidateAnswer]) -> CandidateAnswer | None:
        valid = [candidate for candidate in candidates if candidate.has_answer]
        if not valid:
            return None
        return max(valid, key=lambda candidate: candidate.confidence)
