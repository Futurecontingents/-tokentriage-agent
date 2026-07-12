from __future__ import annotations

from tokentriage.risk import assess_task_risk
from tokentriage.schemas import Task


def test_risk_classifier_marks_simple_arithmetic_safe():
    assessment = assess_task_risk(Task(id="m", prompt="What is 2 + 2?", task_type="math"), "math")

    assert assessment.level == "safe"
    assert assessment.prefer_remote is False
    assert assessment.allow_deterministic is True


def test_risk_classifier_marks_constraint_logic_high():
    assessment = assess_task_risk(
        Task(
            id="l",
            prompt="Logic: Each person sits in a different seat, exactly one is left of Mira, and Jo is between two people.",
            task_type="logic",
        ),
        "logic",
    )

    assert assessment.level == "high"
    assert assessment.prefer_remote is True
    assert "constraint_logic_keywords" in assessment.reasons


def test_risk_classifier_marks_ungrounded_factual_qa_high():
    assessment = assess_task_risk(
        Task(id="q", prompt="Who composed the Moonlight Sonata?", task_type="factual_qa"),
        "factual_qa",
    )

    assert assessment.level == "high"
    assert assessment.allow_local_llm is False
    assert "factual_answer_not_grounded_locally" in assessment.reasons


def test_risk_classifier_keeps_template_code_generation_medium():
    assessment = assess_task_risk(
        Task(
            id="c",
            prompt="Write a Python function square(x) that returns x squared.",
            task_type="code_generation",
        ),
        "code_generation",
    )

    assert assessment.level == "medium"
    assert assessment.prefer_remote is False
