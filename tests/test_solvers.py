from __future__ import annotations

from tokentriage.features import classify_task
from tokentriage.local_solvers.math_solver import extract_expression, try_math
from tokentriage.local_solvers.sentiment_solver import try_sentiment
from tokentriage.schemas import Task


def test_math_expression_extraction():
    assert extract_expression("What is 12 + 30 / 3?") == "12 + 30 / 3"


def test_math_solver():
    answer = try_math(Task(id="m", prompt="What is 12 + 30 / 3?", task_type="math"))
    assert answer is not None
    assert answer.answer == "22"


def test_sentiment_solver_positive():
    answer = try_sentiment(
        Task(id="s", prompt="Classify sentiment: I love this excellent model.", task_type="sentiment")
    )
    assert answer is not None
    assert answer.answer == "positive"


def test_classifier_detects_math():
    task = Task(id="x", prompt="Calculate 7 * 6", task_type="unknown")
    assert classify_task(task) == "math"
