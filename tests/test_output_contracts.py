from tokentriage.output_contracts import cap_for, infer_output_contract_class


def test_contract_classes_cover_track1_shapes():
    cases = {
        "Classify sentiment as Positive, Negative, or Neutral.": "C0",
        "Calculate 17 + 8.": "C1",
        "Classify sentiment and give a one-sentence reason.": "C3",
        "Compare HTTP and HTTPS and explain a use for each.": "C5",
        "How many remain, and how many were spent? Show a calculation.": "C6",
        "Summarize in exactly two sentences.": "C7",
        "Summarize in exactly three bullet points, each at most 15 words.": "C8",
        "Extract every named entity and label each.": "C9",
        "Fix this defect in the code: ```python\npass\n```": "C10",
        "Return Python code only defining function add_one(x).": "C11",
    }
    assert {prompt: infer_output_contract_class(prompt).code for prompt in cases} == {
        prompt: expected for prompt, expected in cases.items()
    }


def test_dynamic_sentence_and_bullet_caps_scale_but_stay_bounded():
    assert cap_for("Summarize in exactly two sentences.") == 108
    assert cap_for("Exactly three bullets, each no longer than 15 words.") == 142
    assert cap_for("Exactly 20 sentences.", "expanded") == 320
