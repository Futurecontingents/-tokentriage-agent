from __future__ import annotations

import json
from pathlib import Path

from tokentriage.local_engines.candidate import ProofLevel
from tokentriage.local_engines.classifier import classify_domains
from tokentriage.local_engines.contracts import infer_contract
from tokentriage.local_engines.safe_execution import execute_bounded_python
from tokentriage.local_engines.super_router import SuperRouterLocalEngine

ROOT = Path(__file__).resolve().parents[1]


def test_classifier_distinguishes_code_roles_and_json() -> None:
    assert classify_domains("What does this Python code print? ```python\nprint(2)\n```").primary == "code_output"
    assert classify_domains("Fix the comparison bug in `def f(n): return n % 2 == 1`").primary == "code_debugging"
    assert classify_domains("Implement a Python function `def square(n):`").primary == "code_generation"
    assert classify_domains("Return only a JSON object with keys label, count, active").primary == "formatting_JSON"


def test_contract_extracts_keys_labels_limits_and_signature() -> None:
    contract = infer_contract(
        "Choose one of [\"yes\", \"no\"]. Then implement `def decide(n):` in Python, "
        "using at most 8 words and no explanation."
    )
    assert contract.allowed_labels == ("yes", "no")
    assert contract.function_signature == "def decide(n):"
    assert contract.max_words == 8
    assert contract.explanation_forbidden


def test_bounded_execution_accepts_arithmetic_and_rejects_imports() -> None:
    accepted = execute_bounded_python("x = 4\ny = 7\nprint(x + y)")
    assert accepted.accepted and accepted.output == "11"
    rejected = execute_bounded_python("import os\nprint(os.environ)")
    assert not rejected.accepted


def test_exact_engines_return_verified_candidates() -> None:
    engine = SuperRouterLocalEngine()
    prompts = {
        "math": "Compute the integer product 12 * 7. Return an integer. No explanation.",
        "logic": "item-1 is before item-2; item-2 is before item-3; item-3 is before item-4. Which item is first?",
        "sentiment": "Classify sentiment as one of [\"positive\", \"negative\", \"neutral\"]. Text: The result was excellent and reliable.",
        "ner": "Extract the email and URL in source order as a JSON array. Source: a@b.org https://b.org/x",
        "format": "Return only a JSON object with keys label, count, active using literal values: label=\"x\", count=2, active=true.",
        "choice": "Choose one exact label from [\"a\", \"b\"]. The required label is explicitly stated to be b.",
    }
    for prompt in prompts.values():
        result = engine.solve(prompt)
        assert result.candidate.proof_level is ProofLevel.EXACT
        assert result.verification.is_valid


def test_validation_suite_classifier_targets_are_exact() -> None:
    runtime = json.loads(
        (ROOT / "benchmarks/super_router/runtime/validation.json").read_text(encoding="utf-8")
    )
    keys = json.loads(
        (ROOT / "benchmarks/super_router/validation/key.json").read_text(encoding="utf-8")
    )
    key_by_id = {row["task_id"]: row for row in keys}
    for row in runtime[::37]:
        key = key_by_id[row["task_id"]]
        target = key.get("subdomain") if key["domain"] == "code" else key["domain"]
        if target == "mixed_unknown":
            target = "multiple_choice"
        assert classify_domains(row["prompt"]).primary == target
