from __future__ import annotations

import json

from tokentriage.config import Settings
from tokentriage.local_model_policy import canonical_task_type, resolve_local_model_policy
from tokentriage.models import LocalGGUFSolver, LocalLLMSolver
from tokentriage.router import TokenEfficientRouter
from tokentriage.schemas import Task


def test_local_model_policy_loader_disabled_by_default():
    selection = resolve_local_model_policy(Settings())

    assert selection.enabled is False
    assert selection.reason == "ENABLE_LOCAL_GGUF_not_enabled"


def test_local_model_provider_gguf_does_not_load_without_enable_flag():
    settings = Settings()
    settings.local_model_provider = "gguf"
    settings.local_model_policy = "phi_strong"
    settings.enable_local_gguf = False

    router = TokenEfficientRouter(settings)

    assert isinstance(router.local_llm, LocalLLMSolver)
    assert not isinstance(router.local_llm, LocalGGUFSolver)


def test_local_model_policy_config_parses(tmp_path):
    policy_path = tmp_path / "policy.json"
    policy_path.write_text(
        json.dumps(
            {
                "policies": {
                    "phi_strong": {
                        "enabled": True,
                        "preferred_model_path": "models/test.gguf",
                        "benchmark_strategy": "phi_one_shot",
                        "allowed_task_types": ["logic_puzzle", "summarization_constraints"],
                        "n_ctx": 512,
                        "threads": 1,
                        "max_tokens": 32,
                        "timeout_s": 7,
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    settings = Settings()
    settings.enable_local_gguf = True
    settings.local_model_policy = "phi_strong"
    settings.local_policy_config = str(policy_path)

    selection = resolve_local_model_policy(settings)

    assert selection.enabled is True
    assert selection.model_path == "models/test.gguf"
    assert selection.allowed_task_types == ("logic", "summarization")
    assert selection.n_ctx == 512
    assert selection.max_tokens == 32
    assert selection.timeout_s == 7.0


def test_missing_local_model_fails_gracefully(tmp_path):
    settings = Settings()
    settings.allow_remote = False
    settings.enable_local_gguf = True
    settings.local_model_policy = "phi_strong"
    settings.local_model_path = str(tmp_path / "missing.gguf")
    router = TokenEfficientRouter(settings)

    result = router.solve_task(
        Task(
            id="logic-local",
            prompt="Logic: choose the safer answer from the prompt, alpha or beta?",
            task_type="logic",
        ),
        mode="router",
    )

    assert result.route == "no_answer"
    assert result.answer == ""
    assert result.metadata["local_model_policy_enabled"] is True
    assert result.metadata["local_gguf_error"] == "local_gguf_model_not_found"


def test_local_policy_allows_only_medium_risk_categories():
    settings = Settings()
    settings.enable_local_gguf = True
    settings.local_model_policy = "phi_strong"
    selection = resolve_local_model_policy(settings)

    assert selection.allows_task("logic", "medium") == (True, "local_gguf_policy_allowed")
    assert selection.allows_task("logic", "high")[0] is False
    assert selection.allows_task("math", "medium")[0] is False
    assert canonical_task_type("structured_ner") == "ner"
