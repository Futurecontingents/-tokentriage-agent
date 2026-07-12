import pytest

from tokentriage.quantity_solver import solve_quantity_task
from tokentriage.schemas import Task


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        ("A warehouse has 240 boxes. It ships 15% of them and then ships 60 more boxes.", "144"),
        ("A 500-liter tank is 62% full, then 90 liters are removed.", "220"),
        ("A price of 80 is reduced by 25 percent and then by 10 percent.", "54"),
        ("There are 84 students. Four are absent and one quarter of those present leave.", "60"),
        ("A 20-liter 30% solution has ten liters of pure water added.", "20"),
        ("A 45-liter 20% solution has fifteen liters of pure water added.", "15"),
        (
            "A 60-liter solution is 30% salt. After adding 10 liters of water, what is the "
            "new salt concentration percentage?",
            "25.71428571428571428571428571",
        ),
        (
            "A trip is 80 km at 50 km/h, stops 20 minutes, then 120 km at 60 km/h.",
            "3.933333333333333333333333333",
        ),
        (
            "An association has 84 members. Three sevenths pay first, then 18 more pay later. "
            "How many members have paid?",
            "54",
        ),
        (
            "The organization contains 90 people. Two fifths respond initially, then 9 more "
            "respond later. How many people have responded?",
            "45",
        ),
        (
            "A club has 64 members. Three eighths register first, then 8 more register later. "
            "How many members have registered?",
            "32",
        ),
        (
            "The group contains 54 people. One third pay initially, then 6 more pay later. "
            "How many people have paid?",
            "24",
        ),
    ],
)
def test_supported_quantity_grammars_are_proof_marked(prompt: str, expected: str) -> None:
    candidate = solve_quantity_task(Task(id="q", prompt=prompt, task_type="math"))
    assert candidate is not None
    assert candidate.answer == expected
    assert candidate.metadata == {"safe_proof": True, "entire_input_consumed": True}


@pytest.mark.parametrize(
    "prompt",
    [
        "A tank is 62% full but its capacity is unknown; 90 liters are removed.",
        "A price is reduced by 25 percent.",
        "A trip covers 80 km at an unknown speed, stops, then continues.",
        "A warehouse has 240 boxes and may ship some tomorrow.",
        (
            "An association has 85 members. Three sevenths pay first, then 18 more pay later. "
            "How many members have paid?"
        ),
        (
            "An association has 84 members. Three sevenths pay first, then 80 more pay later. "
            "How many members have paid?"
        ),
    ],
)
def test_unsupported_or_incomplete_quantities_abstain(prompt: str) -> None:
    assert solve_quantity_task(Task(id="q", prompt=prompt, task_type="math")) is None
