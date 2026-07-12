from __future__ import annotations

import json

from tokentriage.diagnostics import write_diagnostic
from tokentriage.schemas import Result, Task


def test_diagnostics_include_sanitized_usage_and_candidate_policy(tmp_path):
    path = tmp_path / "diagnostics.jsonl"
    task = Task("x", "secret benchmark prompt")
    result = Result(
        "x",
        "secret answer",
        "remote_fireworks_preserved",
        0.0,
        metadata={
            "remote_usage": {
                "prompt_tokens": 8,
                "completion_tokens": 3,
                "total_tokens": 11,
            },
            "candidate_preserved_after_validation": True,
        },
    )

    write_diagnostic(path, task, result)

    record = json.loads(path.read_text(encoding="utf-8"))
    assert record["remote_usage"] == {"input": 8, "output": 3, "total": 11}
    assert record["candidate_preserved_after_validation"] is True
    assert "secret benchmark prompt" not in path.read_text(encoding="utf-8")
    assert "secret answer" not in path.read_text(encoding="utf-8")
