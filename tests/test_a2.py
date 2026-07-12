from __future__ import annotations

from tokentriage.a2 import A2_PROMPT_VERSION, build_a2_messages, render_a2_response
from tokentriage.schemas import Task


def test_a2_renders_wrapped_final_answer() -> None:
    rendered = render_a2_response(
        '{"task_type":"math","obligations":["answer"],"output_contract":"number",'
        '"final_answer":"42"}'
    )

    assert rendered.answer == "42"
    assert rendered.render_mode == "wrapped_final_answer"


def test_a2_renders_direct_json_object_instead_of_empty_answer() -> None:
    rendered = render_a2_response('{"label":"north","value":12,"tags":["sealed","v2"]}')

    assert rendered.answer == '{"label":"north","value":12,"tags":["sealed","v2"]}'
    assert rendered.render_mode == "direct_json_object"


def test_a2_renders_structured_final_answer_compactly() -> None:
    rendered = render_a2_response('{"final_answer":{"status":"ok","value":7}}')

    assert rendered.answer == '{"status":"ok","value":7}'


def test_a2_empty_provider_content_is_never_empty() -> None:
    assert render_a2_response("").answer == "Unable to produce a valid answer."
    assert render_a2_response("{}").answer == "{}"


def test_a2_prompt_requires_complete_string_final_answer() -> None:
    messages = build_a2_messages(Task("x", "Return a JSON object"))

    assert A2_PROMPT_VERSION == "a2-production-v9"
    assert "calculation_steps" in messages[0]["content"]
    assert "Keep the graph compact" in messages[0]["content"]
    assert "at most 120 words" in messages[0]["content"]
    assert "compact" in messages[0]["content"]


def test_a2_deterministic_executor_corrects_mismatched_arithmetic() -> None:
    rendered = render_a2_response(
        '{"task_type":"math","obligations":["calculate remaining stock"],'
        '"output_contract":"number with units",'
        '"calculation_steps":[{"label":"remaining stock",'
        '"expression":"2400*(1-0.37)+800-640","unit":"units"}],'
        '"final_answer":"2,112 units remain."}'
    )

    assert rendered.answer == "remaining stock: 1,672 units"
    assert rendered.render_mode == "calculation_corrected"
    assert rendered.execution is not None
    assert rendered.execution["status"] == "corrected_mismatch"


def test_a2_deterministic_executor_preserves_verified_answer() -> None:
    rendered = render_a2_response(
        '{"task_type":"math","obligations":["calculate total"],'
        '"output_contract":"currency",'
        '"calculation_steps":[{"label":"cost","expression":"1.875*2.4","unit":"$"}],'
        '"final_answer":"The total cost is $4.50."}'
    )

    assert rendered.answer == "The total cost is $4.50."
    assert rendered.render_mode == "wrapped_final_answer"
    assert rendered.execution is not None
    assert rendered.execution["status"] == "verified"


def test_a2_deterministic_executor_rejects_unsafe_expression() -> None:
    rendered = render_a2_response(
        '{"task_type":"math","obligations":[],"output_contract":"number",'
        '"calculation_steps":[{"label":"bad","expression":"__import__(\\"os\\")",'
        '"unit":""}],"final_answer":"safe original"}'
    )

    assert rendered.answer == "safe original"
    assert rendered.execution == {"status": "invalid_calculation_steps", "corrected": False}


def test_a2_deterministic_executor_formats_currency() -> None:
    rendered = render_a2_response(
        '{"task_type":"math","obligations":[],"output_contract":"currency",'
        '"calculation_steps":[{"label":"total cost","expression":"1.875*2.4",'
        '"unit":"dollars"}],"final_answer":"$5.00"}'
    )

    assert rendered.answer == "total cost: $4.50"


def test_a2_deterministic_executor_uses_only_final_result_from_working_chain() -> None:
    rendered = render_a2_response(
        '{"task_type":"mixed","obligations":["return only integer"],'
        '"output_contract":"integer", "calculation_steps":['
        '{"label":"percent","expression":"25/100*80","unit":"number"},'
        '{"label":"letters","expression":"3","unit":"letters"},'
        '{"label":"final","expression":"25/100*80+3","unit":"integer"}],'
        '"final_answer":"23"}',
        Task("mixed", "Return only the integer."),
    )

    assert rendered.answer == "23"
    assert rendered.execution is not None
    assert rendered.execution["status"] == "verified"


def test_a2_deterministic_executor_preserves_final_only_two_step_answer() -> None:
    rendered = render_a2_response(
        '{"task_type":"math","obligations":["print just result"],'
        '"output_contract":"integer", "calculation_steps":['
        '{"label":"product","expression":"315*3","unit":"number"},'
        '{"label":"final","expression":"315*3-28","unit":"number"}],'
        '"final_answer":"917"}',
        Task("math", "Multiply, subtract, and print just the result."),
    )

    assert rendered.answer == "917"
    assert rendered.execution is not None
    assert rendered.execution["status"] == "verified"


def test_a2_deterministic_executor_keeps_all_requested_numeric_results() -> None:
    rendered = render_a2_response(
        '{"task_type":"math","obligations":["sugar amount","total cost"],'
        '"output_contract":"two results", "calculation_steps":['
        '{"label":"sugar","expression":"3/4*30/12","unit":"cups"},'
        '{"label":"cost","expression":"(3/4*30/12)*2.4","unit":"dollars"}],'
        '"final_answer":"The cost is $4.50."}',
        Task("recipe", "How much sugar is needed and what is its total cost?"),
    )

    assert rendered.answer == "sugar: 1.875 cups; cost: $4.50"
    assert rendered.execution is not None
    assert rendered.execution["status"] == "corrected_mismatch"
