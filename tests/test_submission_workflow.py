from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def test_submission_license_and_docs_exist():
    assert Path("LICENSE").read_text(encoding="utf-8").startswith("MIT License")
    assert Path("docs/SUBMISSION_CHECKLIST.md").exists()
    assert Path("docs/SUBMISSION_SECURITY_WORKFLOW.md").exists()
    assert Path("docs/DOCKER_V2_LOCAL_MODEL_IMAGE.md").exists()
    assert Path("reports/GEMMA_JUDGE_ABLATION_PLAN.md").exists()


def test_fireworks_tiny_benchmark_dry_run_does_not_call_network(tmp_path):
    output = tmp_path / "fireworks_dry_run.json"
    result = subprocess.run(
        [
            sys.executable,
            "scripts/benchmark_fireworks_models.py",
            "--dry-run",
            "--limit",
            "2",
            "--max-remote-calls",
            "4",
            "--output",
            str(output),
        ],
        check=False,
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "RUN_REAL_FIREWORKS_BENCH": "",
            "ALLOWED_MODELS": "accounts/fireworks/models/gemma-test,accounts/fireworks/models/kimi-test",
            "FIREWORKS_API_KEY": "",
            "FIREWORKS_BASE_URL": "",
        },
    )

    assert result.returncode == 0
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["mode"] == "dry_run"
    assert payload["summary"]["network_calls_made"] == 0
    assert payload["summary"]["planned_remote_calls"] <= 4


def test_local_model_image_script_refuses_missing_selected_model_path():
    result = subprocess.run(
        ["bash", "scripts/build_local_model_image.sh"],
        check=False,
        capture_output=True,
        text=True,
        env={"PATH": os.environ.get("PATH", "")},
    )

    assert result.returncode == 2
    assert "SELECTED_LOCAL_MODEL_PATH is required" in result.stderr


def test_local_model_image_script_excludes_unselected_gguf_files(tmp_path):
    selected = tmp_path / "selected.gguf"
    selected.write_text("fake model", encoding="utf-8")
    context = tmp_path / "context"
    result = subprocess.run(
        ["bash", "scripts/build_local_model_image.sh"],
        check=False,
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "SELECTED_LOCAL_MODEL_PATH": str(selected),
            "LOCAL_MODEL_BUILD_CONTEXT": str(context),
            "PREPARE_ONLY": "1",
            "KEEP_TEMP_CONTEXT": "1",
            "IMAGE_TAG": "tokentriage-agent:test-localmodel",
            "PYTHON_BIN": sys.executable,
        },
    )

    assert result.returncode == 0
    copied_models = sorted(path.name for path in (context / "models").glob("*.gguf"))
    assert copied_models == ["selected.gguf"]
    dockerignore = (context / ".dockerignore").read_text(encoding="utf-8")
    assert "models/*" in dockerignore
    assert "!models/selected.gguf" in dockerignore


def test_public_output_schema_remains_task_id_answer_only(tmp_path):
    output = tmp_path / "results.json"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "tokentriage.main",
            "--input",
            "examples/tasks.json",
            "--output",
            str(output),
            "--mode",
            "router",
            "--no-remote",
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload
    assert all(set(item) == {"task_id", "answer"} for item in payload)
