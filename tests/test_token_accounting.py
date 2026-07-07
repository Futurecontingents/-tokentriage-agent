from __future__ import annotations

from tokentriage.token_accounting import estimate_tokens, parse_remote_usage


def test_token_estimator_is_deterministic_and_handles_empty_values():
    assert estimate_tokens("") == 0
    assert estimate_tokens(None) == 0
    assert estimate_tokens("abcd") == 1
    assert estimate_tokens("a" * 20) == 5
    assert estimate_tokens({"answer": 42}) == estimate_tokens({"answer": 42})


def test_parse_remote_usage_supports_openai_compatible_fields():
    usage = parse_remote_usage({"prompt_tokens": 11, "completion_tokens": 4, "total_tokens": 15})

    assert usage == {"input": 11, "output": 4, "total": 15}


def test_parse_remote_usage_sums_total_when_missing():
    usage = parse_remote_usage({"input_tokens": 5, "output_tokens": 7})

    assert usage == {"input": 5, "output": 7, "total": 12}
