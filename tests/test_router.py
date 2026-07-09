from __future__ import annotations

import json

from tokentriage.config import Settings
from tokentriage.gemma_judge import GemmaDecision
from tokentriage.io_contract import write_results
from tokentriage.providers.fireworks import RemoteUnavailable
from tokentriage.router import TokenEfficientRouter
from tokentriage.schemas import CandidateAnswer, Task


class FakeRemoteProvider:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def solve(self, task: Task) -> CandidateAnswer:
        self.calls.append(task.id)
        return CandidateAnswer(
            answer=f"remote:{task.id}",
            confidence=0.96,
            source="remote_fireworks",
            metadata={"model": "test-model", "usage": {"total_tokens": 3}},
        )


class FailingRemoteProvider:
    def solve(self, task: Task) -> CandidateAnswer:  # pragma: no cover - assertion failure path
        raise AssertionError(f"remote provider should not be called for {task.id}")


class UnavailableRemoteProvider:
    def solve(self, task: Task) -> CandidateAnswer:
        raise RemoteUnavailable("mock Fireworks unavailable")


class FakeLocalSolver:
    def solve(self, task: Task) -> CandidateAnswer:
        return CandidateAnswer(answer="local guess", confidence=0.5, source="local_gguf")


class FakeGemmaJudge:
    def verify(self, task: Task, candidate: CandidateAnswer, validator_reasons: list[str] | None = None) -> GemmaDecision:
        return GemmaDecision(
            decision="accept",
            answer="judge answer",
            confidence=0.9,
            reason="format ok",
            metadata={"model": "accounts/fireworks/models/gemma-test", "usage": {"total_tokens": 5}},
        )

    def arbitrate(self, task: Task, candidates: list[CandidateAnswer]) -> GemmaDecision:
        return self.verify(task, candidates[0])


def test_router_solves_math_without_remote(tmp_path):
    settings = Settings()
    settings.allow_remote = False
    settings.output_path = tmp_path / "results.json"
    router = TokenEfficientRouter(settings)

    result = router.solve_task(Task(id="1", prompt="What is 2 + 2?", task_type="math"))

    assert result.answer == "4"
    assert result.route == "deterministic_math"
    assert result.metadata["risk_level"] == "safe"


def test_router_returns_empty_when_no_local_and_no_remote(tmp_path):
    settings = Settings()
    settings.allow_remote = False
    settings.output_path = tmp_path / "results.json"
    router = TokenEfficientRouter(settings)

    result = router.solve_task(Task(id="qa", prompt="Who wrote Emma?", task_type="factual_qa"))

    assert result.route == "no_answer"


def test_remote_all_routes_every_task_to_remote_provider(tmp_path):
    settings = Settings()
    settings.output_path = tmp_path / "results.json"
    remote = FakeRemoteProvider()
    router = TokenEfficientRouter(settings, remote_provider=remote)
    tasks = [
        Task(id="math", prompt="What is 2 + 2?", task_type="math"),
        Task(id="sentiment", prompt="Classify sentiment: I love this.", task_type="sentiment"),
    ]

    results = [router.solve_task(task, mode="remote_all") for task in tasks]

    assert remote.calls == ["math", "sentiment"]
    assert [result.route for result in results] == ["remote_fireworks", "remote_fireworks"]


def test_accuracy_first_high_risk_logic_routes_to_remote_provider():
    settings = Settings()
    settings.allow_remote = True
    settings.router_strategy = "accuracy_first"
    remote = FakeRemoteProvider()
    router = TokenEfficientRouter(settings, remote_provider=remote)

    result = router.solve_task(
        Task(
            id="logic-risk",
            prompt=(
                "Logic puzzle: Alice, Ben, and Cora sit in different seats. "
                "Exactly one person is left of Ben and Cora is before Alice. Who is in the middle?"
            ),
            task_type="logic",
        ),
        mode="router",
    )

    assert remote.calls == ["logic-risk"]
    assert result.route == "remote_fireworks"
    assert result.metadata["risk_level"] == "high"
    assert result.metadata["remote_fallback_reason"] == "high_risk_prefer_remote"


def test_accuracy_first_unknown_task_prefers_remote():
    settings = Settings()
    settings.allow_remote = True
    settings.router_strategy = "accuracy_first"
    remote = FakeRemoteProvider()
    router = TokenEfficientRouter(settings, remote_provider=remote)

    result = router.solve_task(
        Task(id="unknown-risk", prompt="Resolve this custom benchmark item with an external rubric.", task_type="unknown"),
        mode="router",
    )

    assert remote.calls == ["unknown-risk"]
    assert result.route == "remote_fireworks"
    assert result.metadata["risk_level"] == "high"


def test_accuracy_first_multistep_math_prefers_remote_when_uncertain():
    settings = Settings()
    settings.allow_remote = True
    settings.router_strategy = "accuracy_first"
    remote = FakeRemoteProvider()
    router = TokenEfficientRouter(settings, remote_provider=remote)

    result = router.solve_task(
        Task(
            id="math-risk",
            prompt="A store has 240 items. It sells 15% on Monday and 60 more on Tuesday. How many items remain?",
            task_type="math",
        ),
        mode="router",
    )

    assert remote.calls == ["math-risk"]
    assert result.route == "remote_fireworks"
    assert result.metadata["risk_level"] == "high"


def test_fireworks_unavailable_does_not_crash_router():
    settings = Settings()
    settings.allow_remote = True
    settings.router_strategy = "accuracy_first"
    router = TokenEfficientRouter(settings, remote_provider=UnavailableRemoteProvider())

    result = router.solve_task(
        Task(id="unknown-risk", prompt="Resolve this custom benchmark item with an external rubric.", task_type="unknown"),
        mode="router",
    )

    assert result.route == "no_answer"
    assert result.answer == ""
    assert result.metadata["remote_unavailable"] == "mock Fireworks unavailable"


def test_gemma_judge_route_does_not_pollute_public_output(tmp_path):
    settings = Settings()
    settings.allow_remote = True
    settings.gemma_judge_enabled = True
    router = TokenEfficientRouter(
        settings,
        local_llm=FakeLocalSolver(),  # type: ignore[arg-type]
        remote_provider=FailingRemoteProvider(),
        gemma_judge=FakeGemmaJudge(),  # type: ignore[arg-type]
    )

    result = router.solve_task(Task(id="judge", prompt="Logic: choose the safer answer.", task_type="logic"), mode="router")
    output = tmp_path / "results.json"
    write_results(output, [result], include_debug=False)

    assert result.route == "gemma_judge"
    assert "gemma_judge" in result.metadata
    assert json.loads(output.read_text(encoding="utf-8")) == [{"task_id": "judge", "answer": "judge answer"}]


def test_token_first_keeps_best_local_fallback_for_medium_risk():
    settings = Settings()
    settings.allow_remote = True
    settings.router_strategy = "token_first"
    router = TokenEfficientRouter(settings, remote_provider=FailingRemoteProvider())

    result = router.solve_task(
        Task(
            id="strict-summary",
            prompt="Summarize: Alpha shipped. Beta waited. Gamma reviewed.",
            task_type="summarization",
        ),
        mode="router",
    )

    assert result.route == "deterministic_summarizer"
    assert result.metadata["risk_level"] == "medium"


def test_remote_all_output_uses_task_id(tmp_path):
    settings = Settings()
    remote = FakeRemoteProvider()
    router = TokenEfficientRouter(settings, remote_provider=remote)
    result = router.solve_task(Task(id="t1", prompt="What is 2 + 2?", task_type="math"), mode="remote_all")
    path = tmp_path / "results.json"

    write_results(path, [result], include_debug=False)

    assert json.loads(path.read_text(encoding="utf-8")) == [{"task_id": "t1", "answer": "remote:t1"}]


def test_remote_all_missing_config_returns_controlled_unavailable_without_network(tmp_path):
    settings = Settings()
    settings.allow_remote = True
    settings.fireworks_api_key = ""
    settings.fireworks_base_url = "https://example.invalid"
    settings.allowed_models = ("model-a",)
    router = TokenEfficientRouter(settings)

    result = router.solve_task(Task(id="qa", prompt="Who wrote Pride and Prejudice?"), mode="remote_all")

    assert result.route == "remote_unavailable"
    assert result.answer == ""
    assert "FIREWORKS_API_KEY" in str(result.metadata["remote_unavailable"])


def test_local_only_never_calls_remote_provider(tmp_path):
    settings = Settings()
    settings.output_path = tmp_path / "results.json"
    router = TokenEfficientRouter(settings, remote_provider=FailingRemoteProvider())

    result = router.solve_task(Task(id="qa", prompt="Who wrote Pride and Prejudice?"), mode="local_only")

    assert result.route == "deterministic_factual"


def test_local_only_uses_improved_deterministic_solvers_without_remote(tmp_path):
    settings = Settings()
    settings.output_path = tmp_path / "results.json"
    router = TokenEfficientRouter(settings, remote_provider=FailingRemoteProvider())
    tasks = [
        Task(id="percent", prompt="What is 15% of 200?", task_type="math"),
        Task(id="case", prompt="Convert to uppercase: audit log", task_type="formatting"),
        Task(id="code", prompt="What is the output of this Python code: print(2 + 3 * 4)", task_type="code_debug"),
        Task(id="codegen", prompt="Write a Python function square(x) that returns x squared.", task_type="code_generation"),
        Task(
            id="logic",
            prompt="Logic: All cats are mammals. All mammals are animals. Are all cats animals?",
            task_type="logic",
        ),
    ]

    results = [router.solve_task(task, mode="local_only") for task in tasks]

    assert [result.answer for result in results] == [
        "30",
        "AUDIT LOG",
        "14",
        "def square(x):\n    return x * x",
        "yes",
    ]
    assert all(result.route.startswith("deterministic_") for result in results)
