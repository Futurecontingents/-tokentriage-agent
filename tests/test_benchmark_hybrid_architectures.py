from __future__ import annotations

from argparse import Namespace

from scripts.benchmark_hybrid_architectures import aggregate, settings_for


def test_h3_configuration_uses_bounded_three_sample_local_policy():
    settings = settings_for(
        Namespace(
            architecture="h3",
            model_path="models/test.gguf",
            local_policy="qwen15_fast",
            allow_remote=False,
            accept_checked_local=False,
            local_samples=None,
        )
    )

    assert settings.hybrid_mode == "self_consistency"
    assert settings.hybrid_local_samples == 3
    assert settings.allow_remote is False


def test_aggregate_separates_realized_accuracy_and_routes():
    payload = aggregate(
        [
            {"route": "local_gguf_verified", "strict_correct": True, "proof_level": "checked", "latency_seconds": 1.0},
            {"route": "remote_fireworks", "strict_correct": False, "proof_level": "structural", "latency_seconds": 2.0},
        ]
    )

    assert payload["strict_accuracy"] == 0.5
    assert payload["local_verified"] == 1
    assert payload["remote_calls"] == 1
