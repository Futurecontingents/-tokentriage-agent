from __future__ import annotations

from time import perf_counter

from tokentriage.cache import ExactAnswerCache, TokenUsageTracker
from tokentriage.config import RunMode, Settings
from tokentriage.features import classify_task
from tokentriage.local_solvers import solve_deterministic
from tokentriage.models import LocalLLMSolver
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
        local_llm: LocalLLMSolver | None = None,
        remote_provider: FireworksProvider | None = None,
    ) -> None:
        self.settings = settings
        self.cache = cache or ExactAnswerCache()
        self.usage = usage or TokenUsageTracker()
        self.local_llm = local_llm or LocalLLMSolver(
            provider=settings.local_model_provider,
            model_path=settings.local_model_path,
        )
        self.remote_provider = remote_provider or FireworksProvider(settings)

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

        if risk.allow_local_llm:
            local = self.local_llm.solve(task)
            if local:
                candidates.append(local)
                result = self._maybe_accept(task, local, route_metadata)
                if result:
                    return result
        else:
            route_metadata["local_llm_skipped"] = "risk_disallowed"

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

        if risk.allow_local_llm:
            local = self.local_llm.solve(task)
            if local:
                candidates.append(local)
                result = self._maybe_accept(task, local, route_metadata)
                if result:
                    return result
        else:
            route_metadata["local_llm_skipped"] = "risk_disallowed"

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
            "risk_level": risk.level,
            "risk_reasons": risk.reasons,
            "risk_prefer_remote": risk.prefer_remote,
        }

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
