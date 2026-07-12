from scripts.generate_local_lab_classification import build


def test_classification_splits_are_disjoint_and_balanced() -> None:
    development = build("development")
    validation = build("validation")
    assert len(development) == len(validation) == 30
    assert {row["input"] for row in development}.isdisjoint(row["input"] for row in validation)
    assert {row["mode"] for row in development} == {
        "category_classifier",
        "contract_classifier",
        "tool_selector",
        "sentiment_classifier",
    }
