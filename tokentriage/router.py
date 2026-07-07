from __future__ import annotations

from tokentriage.cache import ExactAnswerCache, TokenUsageTracker
from tokentriage.config import Settings
from tokentriage.features import classify_task
from tokentriage.local_solvers import solve_deterministic
from tokentriage.models import LocalLLMSolver
from tokentriage.providers import FireworksProvider, RemoteUnavailable
from tokentriage.schemas import CandidateAnswer, Result, Task
from tokentriage.verifier import accepted, verify_candidate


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

    def solve_task(self, task: Task) -> Result:
        task.task_type = classify_task(task)
        route_metadata: dict[str, object] = {"task_type": task.task_type, "attempts": []}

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
            result = self._maybe_accept(task, deterministic, route_metadata)
            if result:
                return result

        local = self.local_llm.solve(task)
        if local:
            candidates.append(local)
            result = self._maybe_accept(task, local, route_metadata)
            if result:
                return result

        try:
            remote = self.remote_provider.solve(task)
            self.usage.record_remote_call(task.prompt, remote.answer)
            candidates.append(remote)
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
                },
            )
        except RemoteUnavailable as exc:
            route_metadata["remote_unavailable"] = str(exc)
        except Exception as exc:  # noqa: BLE001 - one failed remote call should not kill entire batch
            route_metadata["remote_error"] = type(exc).__name__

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

    def _maybe_accept(
        self,
        task: Task,
        candidate: CandidateAnswer,
        route_metadata: dict[str, object],
    ) -> Result | None:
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
        if accepted(task, verification, self.settings.thresholds):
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
    def _best_candidate(candidates: list[CandidateAnswer]) -> CandidateAnswer | None:
        valid = [candidate for candidate in candidates if candidate.has_answer]
        if not valid:
            return None
        return max(valid, key=lambda candidate: candidate.confidence)
