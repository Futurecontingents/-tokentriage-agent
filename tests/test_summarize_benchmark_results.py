from __future__ import annotations

import json

from scripts.summarize_benchmark_results import main


def test_summary_tool_renders_compact_table(tmp_path, capsys):
    output_1 = tmp_path / "generic_one_shot.json"
    output_2 = tmp_path / "generic_majority_3.json"
    output_1.write_text(
        json.dumps(
            {
                "strategy": "generic_one_shot",
                "model_path": "models/mock.gguf",
                "aggregate": {
                    "total_accuracy": 0.75,
                    "accuracy_by_category": {
                        "logic_puzzle": {"accuracy": 0.5},
                        "multi_step_word_problem": {"accuracy": 1.0},
                    },
                    "avg_latency": 1.25,
                    "p95_latency": 2.5,
                    "timeout_rate": 0.125,
                    "valid_output_rate": 0.875,
                    "estimated_max_tasks_in_10_minutes": 480,
                    "recommendation": "format_unstable",
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    output_2.write_text(
        json.dumps(
            {
                "strategy": "generic_majority_3",
                "model_path": "models/mock.gguf",
                "aggregate": {
                    "total_accuracy": 0.5,
                    "accuracy_by_category": {"logic_puzzle": {"accuracy": 0.25}},
                    "avg_latency": 3.0,
                    "p95_latency": 4.5,
                    "timeout_rate": 0.0,
                    "valid_output_rate": 0.5,
                    "estimated_max_tasks_in_10_minutes": 200,
                    "recommendation": "risky",
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    assert main([str(output_1), str(output_2)]) == 0
    captured = capsys.readouterr().out

    assert "file" in captured
    assert "generic_one_shot" in captured
    assert "models/mock.gguf" in captured
    assert "logic_puzzle=0.50; multi_step_word_problem=1.00" in captured
    assert "format_unstable" in captured
