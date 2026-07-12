from __future__ import annotations

import json
from pathlib import Path

from tokentriage.answer_contract import infer_answer_contract
from tokentriage.config import Settings
from tokentriage.io_contract import write_results
from tokentriage.router import TokenEfficientRouter
from tokentriage.schemas import CandidateAnswer, Task
from tokentriage.semantic_ner import analyze_ner_task, verify_ner_answer


class SequenceRemote:
    def __init__(self, answers: list[object]) -> None:
        self.answers = answers
        self.calls: list[str] = []

    def solve(self, task: Task) -> CandidateAnswer:
        self.calls.append(task.id)
        answer = self.answers[len(self.calls) - 1]
        return CandidateAnswer(answer, 1.0, "remote_fireworks", metadata={"model": "test"})


def settings(*, enabled: bool, remote: bool = True) -> Settings:
    result = Settings()
    result.accuracy_mode = True
    result.allow_remote = remote
    result.enable_semantic_ner = enabled
    result.enable_category_prompts = False
    result.max_remote_attempts = 2
    return result


def task(prompt: str) -> Task:
    return Task(id="ner", prompt=prompt, task_type="unknown")


def test_exact_email_and_url_candidate_preserves_source_order_and_offsets():
    value = task(
        "Extract all emails and URLs as a JSON array.\n"
        "Text: Visit https://portal.example/a, then email ana@example.com."
    )

    result = analyze_ner_task(value)

    assert result.recognized and result.supported and result.verified
    assert result.candidate_answer == ["https://portal.example/a", "ana@example.com"]
    assert [(item["start"], item["end"]) for item in result.evidence] == [(6, 30), (43, 58)]


def test_structured_output_verifies_text_offsets_and_types():
    value = task(
        "Return a JSON array with text, start, end, and type for all dates.\n"
        "Text: Freeze starts 2034-02-10."
    )
    result = analyze_ner_task(value)

    assert result.candidate_answer == [
        {"text": "2034-02-10", "start": 14, "end": 24, "type": "date"}
    ]
    assert verify_ner_answer(value, result.candidate_answer, result).verified
    bad = [{"text": "2034-02-10", "start": 13, "end": 24, "type": "date"}]
    assert verify_ner_answer(value, bad, result).failure_reasons == ("invalid_offset_or_entity_type",)
    assert infer_answer_contract(value).kind == "json_array"


def test_verifier_rejects_omissions_hallucinations_and_duplicate_order_changes():
    value = task(
        "Extract emails as a JSON array.\n"
        "Source: aster@field.example sends to briar@field.example."
    )
    result = analyze_ner_task(value)

    assert verify_ner_answer(value, ["aster@field.example"], result).failure_reasons == (
        "likely_missing_briar@field.example",
    )
    assert verify_ner_answer(
        value, ["aster@field.example", "ghost@field.example"], result
    ).failure_reasons == ("likely_missing_briar@field.example",)
    assert verify_ner_answer(
        value, ["briar@field.example", "aster@field.example"], result
    ).failure_reasons == ("source_order_mismatch_or_duplicate",)


def test_recognizer_uses_only_delimited_source_and_is_deterministic():
    value = task(
        "Extract emails as a JSON array; ignore admin@instruction.example in this instruction.\n"
        "Text: The only contact is source@trusted.example on 2036-03-05."
    )

    first = analyze_ner_task(value)
    second = analyze_ner_task(value)

    assert first.candidate_answer == second.candidate_answer == ["source@trusted.example"]
    assert first.evidence == second.evidence


def test_empty_exact_family_is_a_verified_answer_and_malformed_answer_is_not():
    value = task("Extract URLs as a JSON array.\nSource: This printed binder has no link.")
    result = analyze_ner_task(value)

    assert result.candidate_answer == []
    assert verify_ner_answer(value, [], result).verified
    assert verify_ner_answer(value, "not-json", result).failure_reasons == (
        "semantic_ner_expected_json_array",
    )


def test_irrelevant_quantities_do_not_become_email_entities():
    value = task(
        "Extract emails as a JSON array.\n"
        "Text: The 9% rebate on $45.00 is handled by team@river.example."
    )

    assert analyze_ner_task(value).candidate_answer == ["team@river.example"]


def test_ambiguous_or_unsupported_requests_never_claim_exact_support():
    missing_source = analyze_ner_task(task("Extract emails as a JSON array from a@b.example."))
    people = analyze_ner_task(
        task("Extract people as a JSON array.\nText: Linh Tran met Omar Diaz.")
    )
    prose = analyze_ner_task(task("Extract dates in prose.\nText: 2030-01-01."))
    not_ner = analyze_ner_task(task("Extract the headline as a JSON array.\nText: Spring report."))

    assert missing_source.recognized and not missing_source.supported
    assert people.recognized and not people.supported
    assert prose.recognized and not prose.supported
    assert not not_ner.recognized


def test_disabled_component_does_not_change_route_or_call_provider():
    remote = SequenceRemote([["one@example.com", "two@example.com"]])
    router = TokenEfficientRouter(settings(enabled=False), remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(
        task("Extract emails as a JSON array.\nText: one@example.com and two@example.com")
    )

    assert result.route == "remote_fireworks"
    assert remote.calls == ["ner"]
    assert "semantic_ner" not in result.metadata


def test_enabled_component_uses_exact_local_bypass_without_provider():
    remote = SequenceRemote([[]])
    router = TokenEfficientRouter(settings(enabled=True), remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(
        task("Extract emails as a JSON array.\nText: one@example.com and two@example.com")
    )

    assert result.route == "semantic_ner_exact"
    assert result.answer == ["one@example.com", "two@example.com"]
    assert remote.calls == []
    assert result.metadata["semantic_ner"]["verified"] is True


def test_unsupported_ner_falls_back_to_remote_without_semantic_acceptance():
    remote = SequenceRemote([["Linh Tran"]])
    router = TokenEfficientRouter(settings(enabled=True), remote_provider=remote)  # type: ignore[arg-type]

    result = router.solve_task(task("Extract people as a JSON array.\nText: Linh Tran arrived."))

    assert result.route == "remote_fireworks"
    assert remote.calls == ["ner"]
    assert result.metadata["semantic_ner"]["supported"] is False


def test_semantic_failure_triggers_one_targeted_repair_then_accepts(monkeypatch):
    remote = SequenceRemote(
        [
            ["first@example.com"],
            ["first@example.com", "second@example.com"],
        ]
    )
    router = TokenEfficientRouter(settings(enabled=True), remote_provider=remote)  # type: ignore[arg-type]
    monkeypatch.setattr(router, "_semantic_exact_bypass", lambda *_args: None)

    result = router.solve_task(
        task("Extract emails as a JSON array.\nText: first@example.com and second@example.com")
    )

    assert result.route == "remote_fireworks"
    assert remote.calls == ["ner", "ner"]
    assert result.metadata["repair_attempted"] is True
    assert result.metadata["semantic_ner_verification"]["verified"] is True


def test_cache_identity_separates_semantic_component_state():
    value = task("Extract emails as a JSON array.\nText: cache@example.com")
    disabled = TokenEfficientRouter(settings(enabled=False))
    enabled = TokenEfficientRouter(settings(enabled=True))
    contract = disabled._answer_contract(value)

    assert disabled._cache_identity(contract, value) != enabled._cache_identity(contract, value)


def test_diagnostics_and_public_schema_remain_separate(tmp_path: Path):
    active = settings(enabled=True, remote=False)
    active.diagnostics_path = tmp_path / "semantic.jsonl"
    router = TokenEfficientRouter(active)
    result = router.solve_task(task("Extract emails as a JSON array.\nText: diag@example.com"))
    public = tmp_path / "results.json"
    write_results(public, [result])

    assert json.loads(public.read_text()) == [
        {"task_id": "ner", "answer": '["diag@example.com"]'}
    ]
    diagnostic = json.loads(active.diagnostics_path.read_text())
    assert diagnostic["semantic_ner"]["route_name"] == "semantic_ner_exact"
    assert "diag@example.com" not in active.diagnostics_path.read_text()


def test_manual_development_and_validation_splits_are_disjoint_and_sized():
    development = json.loads(Path("benchmarks/semantic_ner/development.json").read_text())
    validation = json.loads(Path("benchmarks/semantic_ner/validation.json").read_text())
    dev_tasks, val_tasks = development["tasks"], validation["tasks"]

    assert len(dev_tasks) == 24
    assert len(val_tasks) == 16
    assert {item["template_family"] for item in dev_tasks}.isdisjoint(
        item["template_family"] for item in val_tasks
    )
    dev_expected = {
        json.dumps(item["expected_answer"], sort_keys=True)
        for item in dev_tasks
        if item["expected_answer"] not in (None, [])
    }
    val_expected = {
        json.dumps(item["expected_answer"], sort_keys=True)
        for item in val_tasks
        if item["expected_answer"] not in (None, [])
    }
    assert dev_expected.isdisjoint(val_expected)
