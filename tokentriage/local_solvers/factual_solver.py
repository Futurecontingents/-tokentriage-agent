from __future__ import annotations

import re

from tokentriage.schemas import CandidateAnswer, Task

KNOWN_FACTS = {
    "capital of france": "Paris",
    "largest planet": "Jupiter",
    "red planet": "Mars",
    "wrote pride and prejudice": "Jane Austen",
    "author of pride and prejudice": "Jane Austen",
    "chemical symbol for water": "H2O",
}


def try_factual(task: Task) -> CandidateAnswer | None:
    lower = task.prompt.lower()
    if "?" not in task.prompt and not any(word in lower for word in ("question", "answer", "according to")):
        return None

    explicit = explicit_answer(task.prompt)
    if explicit:
        return CandidateAnswer(
            answer=explicit,
            confidence=0.92,
            source="deterministic_factual",
            rationale="answer explicitly stated in prompt",
            metadata={"factual_kind": "explicit_prompt_answer"},
        )

    for key, answer in KNOWN_FACTS.items():
        if key in lower:
            return CandidateAnswer(
                answer=answer,
                confidence=0.90,
                source="deterministic_factual",
                rationale="tiny local known-facts fixture",
                metadata={"factual_kind": "known_fact", "fact": key},
            )
    return None


def explicit_answer(prompt: str) -> str:
    patterns = (
        r"\banswer\s+is\s+([^.;\n]+)",
        r"\banswer:\s*([^.;\n]+)",
        r"\bcalled\s+([^.;\n]+)",
        r"\bnamed\s+([^.;\n]+)",
    )
    for pattern in patterns:
        match = re.search(pattern, prompt, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip(" .\"'")
    return ""
