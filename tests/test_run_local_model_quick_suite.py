from __future__ import annotations

import subprocess
from pathlib import Path


def test_quick_suite_script_references_hard_benchmark_and_summary_tool():
    script = Path("scripts/run_local_model_quick_suite.sh").read_text(encoding="utf-8")

    assert "hard_model_benchmark_tasks_16.json" in script
    assert "summarize_benchmark_results.py" in script
    assert "QWEN15_MODEL_PATH" in script
    assert "QWEN3_MODEL_PATH" in script
    assert "PHI_MODEL_PATH" in script
    assert "SMOLLM2_MODEL_PATH" in script
    assert "INCLUDE_SMOLLM2" in script
    assert "qwen15_majority_3" in script
    assert "qwen3_self_consistency_2" in script
    assert "phi_self_consistency_2" in script


def test_quick_suite_skips_missing_models_without_crashing(tmp_path):
    missing = tmp_path / "missing.gguf"
    result = subprocess.run(
        [
            "bash",
            "scripts/run_local_model_quick_suite.sh",
        ],
        check=False,
        capture_output=True,
        text=True,
        env={
            "PATH": "/bin:/usr/bin",
            "PYTHON_BIN": "/bin/false",
            "OUTDIR": str(tmp_path / "out"),
            "QWEN15_MODEL_PATH": str(missing),
            "QWEN3_MODEL_PATH": str(missing),
            "PHI_MODEL_PATH": str(missing),
            "SMOLLM2_MODEL_PATH": str(missing),
            "INCLUDE_SMOLLM2": "1",
        },
    )

    assert result.returncode == 0
    assert "Skipping qwen15 qwen15_one_shot" in result.stderr
    assert "Skipping qwen3 qwen3_one_shot" in result.stderr
    assert "Skipping phi phi_one_shot" in result.stderr
    assert "Skipping smollm2 generic_one_shot" in result.stderr
    assert "No benchmark outputs were produced." in result.stderr
