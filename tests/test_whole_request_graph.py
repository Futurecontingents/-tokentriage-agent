from __future__ import annotations

from dataclasses import replace

from tokentriage.research.obligation_parser import (
    parse_supported_request,
    solve_supported_request,
)
from tokentriage.research.request_graph import EvidenceSpan
from tokentriage.research.whole_request import verify_whole_request

EXAMPLE = (
    "A person once asked for the capital of France, but do not answer that.\n"
    "The fourth person owned five hedgehogs and later bought three more.\n"
    "How many hedgehogs does the fourth person have now?"
)


def test_user_specification_example_requires_complete_obligation_graph() -> None:
    solved = solve_supported_request(EXAMPLE)
    assert solved.accepted is True
    assert solved.answer == "8"
    assert solved.verification.result.is_valid is True
    assert [clause.role for clause in solved.graph.clauses] == [
        "distractor_question",
        "prohibition",
        "given",
        "state_change",
        "primary_goal",
    ]
    assert solved.graph.prohibitions[0].target_ids[0] == "clause-distractor"


def test_safe_direct_sum_is_accepted() -> None:
    solved = solve_supported_request("What is the sum of 69 and 23?")
    assert solved.accepted is True
    assert solved.answer == "92"


def test_numeric_passage_fragment_is_rejected() -> None:
    solved = solve_supported_request(
        "Passage: The archived score was 42-9, and the report lists 4 editors.\n"
        "Question: Which team name appears first?"
    )
    assert solved.accepted is False
    assert solved.answer == ""
    assert "residual_meaning" in " ".join(solved.verification.result.reasons)


def test_multiple_requests_are_rejected_instead_of_partially_solved() -> None:
    solved = solve_supported_request("What is 2 + 3? Also name the capital of France.")
    assert solved.accepted is False


def test_goal_entity_mismatch_rejects_state_change() -> None:
    prompt = EXAMPLE.replace("fourth person have now", "third person have now")
    solved = solve_supported_request(prompt)
    assert solved.accepted is False
    assert solved.graph.residual_meaning == ("goal_entity_does_not_match_state_entity",)


def test_tampered_evidence_span_is_critical() -> None:
    graph = parse_supported_request("What is the sum of 2 and 3?")
    node = graph.numbers[0]
    bad_span = EvidenceSpan(node.evidence_spans[0].start, node.evidence_spans[0].end, "9", "bad")
    graph = replace(graph, numbers=(replace(node, evidence_spans=(bad_span,)), graph.numbers[1]))
    report = verify_whole_request(graph, "5")
    assert report.result.is_valid is False
    assert "schema_evidence_integrity:invalid_evidence_span" in report.result.reasons


def test_unexplained_number_is_critical() -> None:
    graph = parse_supported_request("What is the sum of 2 and 3?")
    graph = replace(graph, numbers=(graph.numbers[0],))
    report = verify_whole_request(graph, "5")
    assert report.result.is_valid is False
    assert "number_conservation:unexplained_number" in report.result.reasons


def test_public_answer_contract_rejects_non_integer() -> None:
    graph = parse_supported_request("What is 2 + 3?")
    report = verify_whole_request(graph, "five")
    assert report.result.is_valid is False
    assert "output_contract_completeness:not_integer:output-1" in report.result.reasons
