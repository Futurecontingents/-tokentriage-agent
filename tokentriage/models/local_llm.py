from __future__ import annotations

from tokentriage.local_solvers.summarizer import try_summarize
from tokentriage.schemas import CandidateAnswer, Task


class LocalLLMSolver:
    """Extension point for an actual local model backend.

    The scaffold intentionally avoids bundling a heavy model runtime. Replace this
    class or add a provider implementation once the target AMD/ROCm constraints
    and allowed model list are confirmed.
    """

    def __init__(self, provider: str = "heuristic", model_path: str = "") -> None:
        self.provider = provider
        self.model_path = model_path

    def solve(self, task: Task) -> CandidateAnswer | None:
        if self.provider == "disabled":
            return None

        # Heuristic fallback: only handle tasks where a simple compact local answer is safer than nothing.
        if task.task_type == "summarization":
            return try_summarize(task)
        if task.task_type == "factual_qa":
            return CandidateAnswer(
                answer=None,
                confidence=0.0,
                source="local_llm_placeholder",
                rationale="factual QA requires real local model or remote fallback",
            )
        return None
