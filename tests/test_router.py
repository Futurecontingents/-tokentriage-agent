from __future__ import annotations

import json

from tokentriage.answer_contract import infer_answer_contract
from tokentriage.cache import ExactAnswerCache
from tokentriage.config import Settings
from tokentriage.io_contract import write_results
from tokentriage.providers import RemoteFailure, RemoteUnavailable
from tokentriage.router import TokenEfficientRouter, _repair_task
from tokentriage.schemas import CandidateAnswer, Task


class ValidRemote:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def solve(self, task: Task) -> CandidateAnswer:
        self.calls.append(task.id)
        answer = (
            4
            if task.task_type == "math"
            else "positive"
            if task.task_type == "sentiment"
            else "remote answer"
        )
        return CandidateAnswer(
            answer,
            1.0,
            "remote_fireworks",
            metadata={"model": "test-model", "usage": {"total_tokens": 3}},
        )


class ValidA2Remote:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def solve_a2(self, task: Task) -> CandidateAnswer:
        self.calls.append(task.id)
        return CandidateAnswer(
            "complete rendered answer",
            1.0,
            "remote_a2",
            metadata={
                "model": "runtime/models/reasoning-pro",
                "usage": {"total_tokens": 11},
                "a2_graph": {"final_answer": "complete rendered answer"},
                "a2_render_mode": "wrapped_final_answer",
                "a2_prompt_version": "test",
                "remote_diagnostics": {"parse_method": "a2_graph", "finish_reason": "stop"},
            },
        )


class FailingA2Remote:
    def solve_a2(self, task: Task) -> CandidateAnswer:
        raise RemoteFailure("timeout", "forced timeout", True)


class SequenceA2Remote:
    def __init__(self, outcomes: list[CandidateAnswer | Exception]) -> None:
        self.outcomes = outcomes
        self.calls = 0
        self.task_metadata: list[dict[str, object]] = []

    def solve_a2(self, task: Task) -> CandidateAnswer:
        self.task_metadata.append(dict(task.metadata))
        outcome = self.outcomes[self.calls]
        self.calls += 1
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class RaisingLocal:
    def solve(self, task: Task) -> CandidateAnswer:  # pragma: no cover - assertion path
        raise AssertionError("accuracy mode must not invoke a local model")


class SequenceRemote:
    def __init__(self, outcomes: list[CandidateAnswer | Exception]) -> None:
        self.outcomes = outcomes
        self.calls = 0

    def solve(self, task: Task) -> CandidateAnswer:
        outcome = self.outcomes[self.calls]
        self.calls += 1
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def accuracy_settings() -> Settings:
    settings = Settings()
    settings.accuracy_mode = True
    settings.allow_remote = True
    settings.max_remote_attempts = 2
    settings.local_model_role = "disabled"
    return settings


def test_a2_is_the_default_production_path_and_preserves_rendered_answer():
    settings = Settings()
    remote = ValidA2Remote()
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(Task("a2", "Complete every requested part."))

    assert remote.calls == ["a2"]
    assert result.route == "remote_a2"
    assert result.answer == "complete rendered answer"
    assert result.metadata["production_architecture"] == "a2"
    assert result.metadata["selected_model"] == "runtime/models/reasoning-pro"
    assert result.metadata["remote_usage"] == {"total_tokens": 11}


def test_a2_provider_failure_still_returns_a_nonempty_contract_answer():
    settings = Settings()
    router = TokenEfficientRouter(settings, remote_provider=FailingA2Remote())  # type: ignore[arg-type]

    result = router.solve_task(Task("a2-fail", "Resolve this request."))

    assert result.route == "safe_failure"
    assert result.answer == "Unable to produce a valid answer."
    assert result.metadata["a2_failure_fallback"] == "nonempty_contract_default"


def test_a2_retries_one_retryable_failure_with_the_same_architecture():
    settings = Settings()
    settings.max_remote_attempts = 2
    remote = SequenceA2Remote(
        [
            RemoteFailure("timeout", "transient", True),
            CandidateAnswer(
                "recovered",
                1.0,
                "remote_a2",
                metadata={"model": "runtime/models/reasoning-pro", "usage": {"total_tokens": 7}},
            ),
        ]
    )
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    remote.outcomes[0].model_id = "runtime/models/reasoning-pro"  # type: ignore[attr-defined]

    result = router.solve_task(Task("retry", "Resolve this request."))

    assert remote.calls == 2
    assert result.answer == "recovered"
    assert result.route == "remote_a2"
    assert [row["attempt"] for row in result.metadata["remote_attempts"]] == [1, 2]
    assert result.metadata["remote_attempts"][0]["error_category"] == "timeout"
    assert remote.task_metadata[1]["_a2_exclude_models"] == (
        "runtime/models/reasoning-pro",
    )


def test_a2_normalizes_explicit_exact_enum_to_one_allowed_label():
    settings = Settings()
    remote = ValidA2Remote()
    remote.solve_a2 = lambda task: CandidateAnswer(  # type: ignore[method-assign]
        '{"label":"positive","reason":"quoted evidence"}',
        1.0,
        "remote_a2",
        metadata={"model": "runtime/models/reasoning-pro", "usage": {}},
    )
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(
        Task("enum", "Choose exactly one label: positive, negative, or neutral. Text: Great.")
    )

    assert result.answer == "positive"
    assert result.metadata["a2_contract_normalization"] == {
        "kind": "exact_enum",
        "changed": True,
    }


def test_a2_preserves_sentiment_reason_when_task_requests_one():
    settings = Settings()
    remote = ValidA2Remote()
    remote.solve_a2 = lambda task: CandidateAnswer(  # type: ignore[method-assign]
        "Positive — exact evidence.",
        1.0,
        "remote_a2",
        metadata={"model": "runtime/models/reasoning-pro", "usage": {}},
    )
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(
        Task(
            "enum-reason",
            "Classify as Positive, Negative, or Neutral and give a one-sentence reason.",
            "sentiment",
        )
    )

    assert result.answer == "Positive — exact evidence."
    assert result.metadata["a2_contract_normalization"] is None


def test_a2_sentiment_reason_preserves_quoted_source_evidence():
    settings = Settings()
    remote = ValidA2Remote()
    remote.solve_a2 = lambda task: CandidateAnswer(  # type: ignore[method-assign]
        "Positive — the main outcome was favorable.",
        1.0,
        "remote_a2",
        metadata={"model": "runtime/models/reasoning-pro", "usage": {}},
    )
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(
        Task(
            "enum-evidence",
            "Classify as Positive, Negative, or Neutral and give a reason:\n"
            "'Box was dented, but the device is flawless.'",
            "sentiment",
        )
    )

    assert result.answer == (
        "Positive — the source says “Box was dented, but the device is flawless.”, "
        "supporting this classification."
    )
    assert result.metadata["a2_contract_normalization"] == {
        "kind": "sentiment_exact_evidence",
        "changed": True,
    }


def test_accuracy_mode_uses_safe_pure_arithmetic_without_remote():
    settings = accuracy_settings()
    remote = ValidRemote()
    router = TokenEfficientRouter(settings, remote_provider=remote)

    result = router.solve_task(Task(id="m", prompt="What is 2 + 2?", task_type="arithmetic"))

    assert result.answer == "4"
    assert result.route == "deterministic_safe_arithmetic"
    assert remote.calls == []


def test_rejected_deterministic_candidate_never_becomes_final(monkeypatch):
    settings = accuracy_settings()
    settings.allow_remote = False
    candidate = CandidateAnswer(
        "not-a-number",
        1.0,
        "deterministic_bad",
        metadata={"safe_proof": True, "entire_input_consumed": True},
    )
    monkeypatch.setattr(
        "tokentriage.router.solve_safe_deterministic", lambda task, contract: candidate
    )
    router = TokenEfficientRouter(settings)

    result = router.solve_task(Task(id="m", prompt="What is 2 + 2?", task_type="math"))

    assert result.route == "safe_failure"
    assert result.answer == "Unable to produce a valid answer."


def test_accuracy_mode_never_instantiates_or_calls_local_solver():
    settings = accuracy_settings()
    remote = ValidRemote()
    router = TokenEfficientRouter(settings, local_llm=RaisingLocal(), remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(
        Task(id="u", prompt="Resolve this benchmark item.", task_type="unknown")
    )

    assert result.route == "remote_fireworks"
    assert remote.calls == ["u"]
    assert result.metadata["local_llm_skipped"] == "accuracy_mode_disabled"


def test_invalid_remote_answer_is_not_returned_or_cached():
    settings = accuracy_settings()
    cache = ExactAnswerCache()
    invalid = CandidateAnswer("explanation: 4", 1.0, "remote_fireworks", metadata={"model": "test"})
    remote = SequenceRemote([invalid, invalid])
    router = TokenEfficientRouter(settings, cache=cache, remote_provider=remote)  # type: ignore[arg-type]
    task = Task(
        id="m",
        prompt="A store has 2 items and receives 2 more. How many items are there?",
        task_type="math",
    )

    result = router.solve_task(task)

    assert remote.calls == 2
    assert result.route == "no_answer"
    assert result.answer == "Unable to produce a valid answer."
    assert (
        cache.get(task, identity=router._cache_identity(infer_answer_contract(task), task)) is None
    )


def test_c0_preserves_single_nonempty_remote_candidate_without_caching():
    settings = Settings()
    settings.run_mode = "remote_all"
    settings.accuracy_mode = False
    settings.max_remote_attempts = 1
    settings.preserve_remote_candidate = True
    cache = ExactAnswerCache()
    remote = SequenceRemote([CandidateAnswer("not-json", 1.0, "remote_fireworks")])
    task = Task("c0", "Return a JSON object", raw={"answer_contract": "json_object"})
    router = TokenEfficientRouter(settings, cache=cache, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(task)

    assert result.answer == "not-json"
    assert result.route == "remote_fireworks_preserved"
    assert result.metadata["candidate_preserved_after_validation"] is True
    assert len(result.metadata["remote_attempts"]) == 1
    assert (
        cache.get(task, identity=router._cache_identity(infer_answer_contract(task), task)) is None
    )


def test_preserve_mode_allows_objective_repair_before_final_preservation():
    settings = Settings()
    settings.run_mode = "router"
    settings.accuracy_mode = True
    settings.max_remote_attempts = 2
    settings.enable_format_repair = True
    settings.preserve_remote_candidate = True
    remote = SequenceRemote(
        [
            CandidateAnswer("too many words for cap", 1.0, "remote_fireworks"),
            CandidateAnswer("short answer", 1.0, "remote_fireworks"),
        ]
    )
    task = Task("summary", "Summarize in at most 2 words: a long source", "summarization")
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(task)

    assert remote.calls == 2
    assert result.answer == "short answer"
    assert result.route == "remote_fireworks"
    assert result.metadata["repair_attempted"] is True


def test_failed_objective_repair_preserves_original_candidate():
    settings = Settings()
    settings.accuracy_mode = True
    settings.max_remote_attempts = 2
    settings.enable_format_repair = True
    settings.preserve_remote_candidate = True
    remote = SequenceRemote(
        [
            CandidateAnswer("original has too many words", 1.0, "remote_fireworks"),
            CandidateAnswer("repair still has far too many words", 1.0, "remote_fireworks"),
        ]
    )
    task = Task("summary", "Summarize in at most 2 words: a long source", "summarization")
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(task)

    assert remote.calls == 2
    assert result.answer == "original has too many words"
    assert result.route == "remote_fireworks_preserved"


def test_summary_repair_prompt_uses_one_word_safety_margin():
    task = Task("summary", "Summarize in at most 8 words: source", "summarization")
    contract = infer_answer_contract(task)

    repaired = _repair_task(task, contract, "nine words in the prior answer here now", "too_many")

    assert "Use at most 7 whitespace-delimited words" in repaired.prompt
    assert "hard limit of 8" in repaired.prompt


class CapturingSequenceRemote(SequenceRemote):
    def __init__(self, outcomes: list[CandidateAnswer | Exception]) -> None:
        super().__init__(outcomes)
        self.tasks: list[Task] = []

    def solve(self, task: Task) -> CandidateAnswer:
        self.tasks.append(task)
        return super().solve(task)

    @staticmethod
    def select_alternate_model_for(task_type: str, current_model: str) -> str:
        assert task_type == "summarization"
        assert current_model == "runtime/models/primary-strong"
        return "runtime/models/repair-cheap"


def test_constrained_summary_repair_uses_runtime_selected_alternate_model():
    settings = Settings()
    settings.accuracy_mode = True
    settings.max_remote_attempts = 2
    settings.enable_format_repair = False
    settings.enable_alternate_model_repair = True
    settings.preserve_remote_candidate = True
    remote = CapturingSequenceRemote(
        [
            CandidateAnswer(
                "original summary has too many words",
                1.0,
                "remote_fireworks",
                metadata={"model": "runtime/models/primary-strong"},
            ),
            CandidateAnswer(
                "short summary",
                1.0,
                "remote_fireworks",
                metadata={"model": "runtime/models/repair-cheap"},
            ),
        ]
    )
    task = Task("summary", "Summarize in at most 2 words: source", "summarization")
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(task)

    assert result.answer == "short summary"
    assert remote.tasks[1].metadata["_fireworks_model_override"] == "runtime/models/repair-cheap"
    assert result.metadata["alternate_model_repair"] == "runtime/models/repair-cheap"


def test_cache_identity_includes_c0_behavior_settings():
    task = Task("cache", "Return one label")
    contract = infer_answer_contract(task)
    baseline = Settings()
    c0 = Settings()
    c0.run_mode = "remote_all"
    c0.max_remote_attempts = 1
    c0.preserve_remote_candidate = True
    c0.enable_format_repair = False
    c0.local_model_provider = "disabled"

    assert TokenEfficientRouter(baseline)._cache_identity(contract, task) != TokenEfficientRouter(
        c0
    )._cache_identity(contract, task)


def test_transient_failure_retries_once_then_accepts_valid_remote():
    settings = accuracy_settings()
    remote = SequenceRemote(
        [
            RemoteFailure("server_error", "Fireworks HTTP 503", retryable=True, status_code=503),
            CandidateAnswer(4, 1.0, "remote_fireworks", metadata={"model": "test"}),
        ]
    )
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(
        Task(
            id="m",
            prompt="A store has 2 items and receives 2 more. How many items are there?",
            task_type="math",
        )
    )

    assert remote.calls == 2
    assert result.answer == 4
    assert result.route == "remote_fireworks"


def test_permanent_failure_does_not_loop():
    settings = accuracy_settings()
    remote = SequenceRemote(
        [RemoteFailure("authentication", "Fireworks HTTP 401", status_code=401)]
    )
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(
        Task(id="u", prompt="Resolve this benchmark item.", task_type="unknown")
    )

    assert remote.calls == 1
    assert result.route == "remote_unavailable"
    assert "401" in str(result.metadata["remote_unavailable"])


def test_remote_all_validates_and_preserves_public_output(tmp_path):
    settings = accuracy_settings()
    remote = ValidRemote()
    router = TokenEfficientRouter(settings, remote_provider=remote)
    result = router.solve_task(
        Task(id="m", prompt="What is 2 + 2?", task_type="math"), mode="remote_all"
    )
    path = tmp_path / "results.json"

    write_results(path, [result])

    assert json.loads(path.read_text(encoding="utf-8")) == [{"task_id": "m", "answer": "4"}]


def test_remote_unavailable_does_not_crash():
    settings = accuracy_settings()
    remote = SequenceRemote([RemoteUnavailable("missing FIREWORKS_API_KEY")])
    router = TokenEfficientRouter(settings, remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(
        Task(id="u", prompt="Resolve this benchmark item.", task_type="unknown")
    )

    assert result.route == "remote_unavailable"
    assert result.answer == "Unable to produce a valid answer."


def test_diagnostics_are_separate_from_public_output(tmp_path):
    settings = accuracy_settings()
    settings.diagnostics_path = tmp_path / "diagnostics.jsonl"
    remote = ValidRemote()
    router = TokenEfficientRouter(settings, remote_provider=remote)
    result = router.solve_task(
        Task(id="u", prompt="Resolve this benchmark item.", task_type="unknown")
    )
    public = tmp_path / "results.json"

    write_results(public, [result])

    assert set(json.loads(public.read_text(encoding="utf-8"))[0]) == {"task_id", "answer"}
    diagnostic = json.loads(settings.diagnostics_path.read_text(encoding="utf-8"))
    assert diagnostic["final_route"] == "remote_fireworks"
    assert "FIREWORKS_API_KEY" not in settings.diagnostics_path.read_text(encoding="utf-8")
