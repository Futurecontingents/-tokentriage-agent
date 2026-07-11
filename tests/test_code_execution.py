from __future__ import annotations

import pytest

from tokentriage.answer_contract import infer_answer_contract
from tokentriage.code_execution import solve_python_output_task
from tokentriage.local_solvers.deterministic import solve_safe_deterministic
from tokentriage.schemas import Task


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ('text = "TokenTriage"\nprint(text[0:5] + text[-5:])', "Tokenriage"),
        (
            "values = [3, 1, 4, 1, 5]\n"
            "print(sum(v for v in values if v % 2 == 1))",
            "10",
        ),
        (
            "def f(x, acc=[]):\n"
            "    acc.append(x)\n"
            "    return acc\n"
            "print(f(1))\nprint(f(2))",
            "[1]\n[1, 2]",
        ),
    ],
)
def test_exact_python_output_runs_in_bounded_child(code: str, expected: str) -> None:
    task = Task("code", f"What does this Python code print?\n\n```python\n{code}\n```", "code_debug")

    candidate = solve_python_output_task(task)

    assert candidate is not None
    assert candidate.answer == expected
    assert candidate.metadata["safe_proof"] is True
    assert candidate.metadata["execution_isolated"] is True


@pytest.mark.parametrize(
    "code",
    [
        'import os\nprint(os.listdir("."))',
        'print(open("/etc/passwd").read())',
        'while True:\n    print("x")',
        'print((1).__class__)',
    ],
)
def test_unsafe_python_output_abstains_without_execution(code: str) -> None:
    task = Task("unsafe", f"What does this Python code print?\n```python\n{code}\n```", "code_debug")
    assert solve_python_output_task(task) is None


def test_safe_deterministic_router_path_accepts_executed_output() -> None:
    task = Task(
        "code",
        "What does this Python code print?\n```python\nprint('-'.join(['a', 'b']).upper())\n```",
        "code_debug",
    )
    contract = infer_answer_contract(task)

    candidate = solve_safe_deterministic(task, contract)

    assert candidate is not None
    assert candidate.answer == "A-B"
    assert candidate.source == "deterministic_python_output_v1"
