from __future__ import annotations

from pathlib import Path


def test_quick_suite_script_references_hard_benchmark_and_summary_tool():
    script = Path("scripts/run_local_model_quick_suite.sh").read_text(encoding="utf-8")

    assert "hard_model_benchmark_tasks_16.json" in script
    assert "hard_model_benchmark_tasks_32.json" in script
    assert "summarize_benchmark_results.py" in script
    assert "generic_one_shot" in script
    assert "generic_majority_3" in script
    assert "MODEL_PATH" in script
