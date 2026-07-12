from scripts.benchmark_local_lab_roles import contains_expected, validate_role_output


def test_tool_call_requires_tool_arguments_and_contract() -> None:
    expected = {"tool": "math_solver", "contract": "numeric"}
    valid = {
        "tool": "math_solver",
        "arguments": {"expression": "1+1"},
        "target_contract": {"kind": "numeric"},
    }
    assert validate_role_output("tool_call", valid, expected) == (True, [])
    assert validate_role_output("tool_call", {"tool": "math_solver"}, expected)[0] is False


def test_contains_expected_allows_extra_keys_but_not_missing_semantics() -> None:
    actual = {"facts": ["one", "two"], "must_include": [], "extra": True}
    assert contains_expected(actual, {"facts": ["one"], "must_include": []})
    assert not contains_expected(actual, {"facts": ["three"]})
