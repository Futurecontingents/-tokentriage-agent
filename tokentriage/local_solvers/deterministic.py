from __future__ import annotations

from tokentriage.local_solvers.code_solver import try_code
from tokentriage.local_solvers.factual_solver import try_factual
from tokentriage.local_solvers.formatting import try_formatting
from tokentriage.local_solvers.logic_solver import try_logic
from tokentriage.local_solvers.math_solver import try_math
from tokentriage.local_solvers.ner_solver import try_ner
from tokentriage.local_solvers.sentiment_solver import try_sentiment
from tokentriage.local_solvers.summarizer import try_summarize
from tokentriage.schemas import CandidateAnswer, Task

SOLVER_BY_TYPE = {
    "math": try_math,
    "logic": try_logic,
    "code_debug": try_code,
    "code_generation": try_code,
    "sentiment": try_sentiment,
    "ner": try_ner,
    "summarization": try_summarize,
    "formatting": try_formatting,
    "factual_qa": try_factual,
}

GENERIC_SOLVERS = (
    try_math,
    try_formatting,
    try_sentiment,
    try_ner,
    try_summarize,
    try_code,
    try_factual,
    try_logic,
)


def solve_deterministic(task: Task) -> CandidateAnswer | None:
    preferred = SOLVER_BY_TYPE.get(task.task_type)
    if preferred:
        answer = preferred(task)
        if answer and answer.has_answer:
            return answer

    for solver in GENERIC_SOLVERS:
        if solver is preferred:
            continue
        answer = solver(task)
        if answer and answer.has_answer and answer.confidence >= 0.85:
            return answer
    return None
