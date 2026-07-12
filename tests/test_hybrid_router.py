from __future__ import annotations

from tokentriage.config import Settings
from tokentriage.router import (
    TokenEfficientRouter,
    _concrete_revision_request,
    _select_local_candidate,
)
from tokentriage.schemas import CandidateAnswer, Task
from tokentriage.verifier import verify_candidate


class LocalJson:
    def solve(self, task: Task) -> CandidateAnswer:
        return CandidateAnswer({"result": "ok"}, 0.7, "local_gguf")


class RemoteTrap:
    def __init__(self) -> None:
        self.calls = 0

    def solve(self, task: Task) -> CandidateAnswer:
        self.calls += 1
        return CandidateAnswer({"result": "remote"}, 1.0, "remote_fireworks")


class KeepCritic:
    def solve(self, task: Task) -> CandidateAnswer:
        return CandidateAnswer("KEEP", 0.7, "local_gguf")


def hybrid_settings() -> Settings:
    settings = Settings()
    settings.accuracy_mode = True
    settings.hybrid_mode = "local_first"
    settings.enable_local_gguf = True
    settings.local_model_policy = "qwen15_fast"
    settings.allow_remote = True
    return settings


def formatting_task() -> Task:
    return Task(
        id="json",
        prompt="Return only a valid JSON object mapping result to ok.",
        task_type="formatting",
    )


def test_hybrid_checked_local_candidate_can_bypass_remote_when_explicitly_enabled():
    settings = hybrid_settings()
    settings.hybrid_accept_checked_local = True
    remote = RemoteTrap()
    router = TokenEfficientRouter(settings, local_llm=LocalJson(), remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(formatting_task())

    assert result.route == "local_gguf_verified"
    assert result.answer == {"result": "ok"}
    assert result.metadata["proof_level"] == "checked"
    assert remote.calls == 0


def test_hybrid_checked_local_candidate_falls_back_to_remote_by_default():
    settings = hybrid_settings()
    remote = RemoteTrap()
    router = TokenEfficientRouter(settings, local_llm=LocalJson(), remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(formatting_task())

    assert result.route == "remote_fireworks"
    assert result.answer == {"result": "remote"}
    assert remote.calls == 1


def test_ner_source_order_is_checked_but_not_proven():
    task = Task(
        id="ner",
        prompt="Return only a JSON array of entities: Mira visited Osaka.",
        task_type="ner",
    )
    verification = verify_candidate(task, CandidateAnswer(["Mira", "Osaka"], 0.7, "local_gguf"))

    assert verification.is_valid
    assert verification.proof_level == "checked"


def test_local_selector_prefers_majority_equivalence_before_structural_tie_break():
    task = formatting_task()
    first = CandidateAnswer({"result": "a"}, 0.7, "local_gguf")
    second = CandidateAnswer({"result": "b"}, 0.7, "local_gguf")
    third = CandidateAnswer({"result": "a"}, 0.7, "local_gguf")
    selected, verification = _select_local_candidate(
        [(first, verify_candidate(task, first)), (second, verify_candidate(task, second)), (third, verify_candidate(task, third))]
    )

    assert selected.answer == {"result": "a"}
    assert verification.proof_level == "checked"


def test_multi_role_critic_must_request_a_concrete_revision():
    assert _concrete_revision_request("KEEP") == (False, "")
    assert _concrete_revision_request("REVISE: missing required JSON key") == (
        True,
        "missing required JSON key",
    )


def test_h7_remote_review_never_rewrites_an_accepted_remote_answer():
    settings = hybrid_settings()
    settings.hybrid_enable_remote_review = True
    remote = RemoteTrap()
    router = TokenEfficientRouter(settings, local_llm=KeepCritic(), remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(formatting_task())

    assert result.answer == {"result": "remote"}
    assert result.route == "remote_fireworks"
    assert result.metadata["remote_review"] == "KEEP"
