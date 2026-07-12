from __future__ import annotations

import pytest

from tokentriage.local_engines.candidate import Candidate, ProofLevel


def test_candidate_requires_bounded_confidence() -> None:
    with pytest.raises(ValueError, match="confidence"):
        Candidate("x", "test", "math", "integer", 1.1, ProofLevel.EXACT)


def test_abstention_is_explicit_and_immutable() -> None:
    candidate = Candidate.abstain(
        source="test", domain="unknown", contract="short string", reason="unsupported"
    )
    assert candidate.is_abstention
    assert candidate.answer is None
    assert candidate.confidence == 0.0
    assert candidate.abstain_reason == "unsupported"
