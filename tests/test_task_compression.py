from __future__ import annotations

from tokentriage.schemas import Task
from tokentriage.task_compression import compress_task, preserves_critical_information


def test_whitespace_compression_preserves_numbers_negations_and_options():
    task = Task(
        id="x",
        prompt="Return only one label from [yes, no].  Do not  use explanation.  Is 2 + 2 = 4?",
    )

    result = compress_task(task)

    assert result.applied
    assert "[yes, no]" in result.text
    assert "not" in result.text.lower()
    assert "2" in result.text and "4" in result.text


def test_code_is_never_whitespace_compressed():
    task = Task(id="code", prompt="Return code:\n```python\ndef f():\n    return 4\n```")

    result = compress_task(task)

    assert result.applied is False
    assert result.text == task.prompt


def test_preservation_rejects_dropped_negation():
    assert preserves_critical_information("Do not return 4.", "Return 4.") is False


def test_compression_rejects_whitespace_reformatting_without_a_size_gain():
    task = Task(id="x", prompt="Return JSON.\nReturn it only.")

    result = compress_task(task)

    assert result.applied is False
