from __future__ import annotations

import re
from dataclasses import dataclass

from tokentriage.schemas import Task


@dataclass(frozen=True, slots=True)
class CompressionResult:
    text: str
    applied: bool
    reasons: tuple[str, ...]


def compress_task(task: Task) -> CompressionResult:
    """Apply only whitespace normalization that passes deterministic preservation.

    This is intentionally narrow. It offers a safe baseline for compression
    experiments without asking a model to summarize away task constraints.
    """
    original = task.prompt
    if "```" in original or "\t" in original:
        return CompressionResult(original, False, ("code_or_tab_preserved_verbatim",))
    compact = re.sub(r"\s+", " ", original).strip()
    if len(compact) >= len(original) or not preserves_critical_information(original, compact):
        return CompressionResult(original, False, ("preservation_check_failed_or_no_gain",))
    return CompressionResult(compact, True, ("whitespace_only", "critical_tokens_preserved"))


def preserves_critical_information(original: str, compressed: str) -> bool:
    if not compressed:
        return False
    protected_patterns = (
        r"[-+]?\d+(?:\.\d+)?%?",
        r"\b(?:not|never|no|except|unless|only|must|mustn't|cannot|can't)\b",
        r"\[[^\]]*\]",
        r"\([^\)]*\)",
        r"\b[A-Z][A-Za-z0-9_-]*(?:\s+[A-Z][A-Za-z0-9_-]*)*\b",
    )
    for pattern in protected_patterns:
        for token in re.findall(pattern, original):
            if token and token not in compressed:
                return False
    return True
