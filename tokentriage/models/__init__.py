from __future__ import annotations

from typing import Any

__all__ = ["LocalGGUFConfig", "LocalGGUFSolver", "LocalLLMSolver"]


def __getattr__(name: str) -> Any:
    if name == "LocalLLMSolver":
        from tokentriage.models.local_llm import LocalLLMSolver

        return LocalLLMSolver
    if name in {"LocalGGUFConfig", "LocalGGUFSolver"}:
        from tokentriage.models.local_gguf import LocalGGUFConfig, LocalGGUFSolver

        return {"LocalGGUFConfig": LocalGGUFConfig, "LocalGGUFSolver": LocalGGUFSolver}[name]
    raise AttributeError(name)
