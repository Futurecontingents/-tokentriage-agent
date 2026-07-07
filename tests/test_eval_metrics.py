from __future__ import annotations

from tokentriage.eval.metrics import summarize_results
from tokentriage.schemas import Result, Task


def test_remote_unavailable_does_not_count_as_remote_call():
    tasks = [Task(id="qa", prompt="Question?", task_type="factual_qa", raw={"expected": "Answer"})]
    results = [Result(id="qa", answer="", route="remote_unavailable", confidence=0.0)]

    summary = summarize_results(tasks, results)

    assert summary["remote_calls"] == 0
    assert summary["remote_call_rate"] == 0.0
    assert summary["by_type"]["factual_qa"]["remote"] == 0
    assert summary["controlled_unavailable_count"] == 1


def test_expected_answer_key_is_scored():
    tasks = [Task(id="m", prompt="What is 2 + 2?", task_type="math", raw={"expected_answer": "4"})]
    results = [Result(id="m", answer="4", route="deterministic_math", confidence=0.98)]

    summary = summarize_results(tasks, results)

    assert summary["scored"] == 1
    assert summary["correct"] == 1
