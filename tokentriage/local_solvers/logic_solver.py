from __future__ import annotations

import re

from tokentriage.schemas import CandidateAnswer, Task


def try_logic(task: Task) -> CandidateAnswer | None:
    lower = " ".join(task.prompt.lower().split())
    if not any(word in lower for word in ("logic", "logical", "deduce", "implies", "therefore", "if ")):
        return None

    syllogism = re.search(
        r"all (?P<a>[a-z]+) are (?P<b>[a-z]+).*all (?P=b) are (?P<c>[a-z]+).*are all (?P=a) (?P=c)",
        lower,
    )
    if syllogism:
        return logic_candidate("yes", "transitive all-are syllogism")

    modus_ponens = re.search(r"if (?P<a>[a-z ]+) then (?P<b>[a-z ]+)\.?\s*(?P=a) is true", lower)
    if modus_ponens:
        return logic_candidate("yes", "modus ponens pattern")

    cannot_conclude = re.search(r"if (?P<a>[a-z ]+) then (?P<b>[a-z ]+).*not (?P=a).*conclude (?P=b)", lower)
    if cannot_conclude:
        return logic_candidate("no", "antecedent is not established")

    either_or = re.search(r"either (?P<a>[a-z ]+) or (?P<b>[a-z ]+).*not (?P=a).*is (?P=b) true", lower)
    if either_or:
        return logic_candidate("yes", "exclusive simple either-or pattern")

    return None


def logic_candidate(answer: str, rationale: str) -> CandidateAnswer:
    return CandidateAnswer(
        answer=answer,
        confidence=0.90,
        source="deterministic_logic",
        rationale=rationale,
        metadata={"logic_kind": rationale},
    )
