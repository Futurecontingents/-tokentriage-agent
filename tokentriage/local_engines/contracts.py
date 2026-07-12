from __future__ import annotations

import json
import re
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ContractSpec:
    kind: str
    required_keys: tuple[str, ...] = ()
    allowed_labels: tuple[str, ...] = ()
    function_signature: str | None = None
    language: str | None = None
    max_words: int | None = None
    max_sentences: int | None = None
    max_characters: int | None = None
    explanation_required: bool = False
    explanation_forbidden: bool = False
    source_span_required: bool = False
    confidence: float = 0.5
    evidence: tuple[str, ...] = ()


def infer_contract(prompt: str) -> ContractSpec:
    text = prompt.casefold()
    evidence: list[str] = []
    max_words = _limit(text, r"(?:at most|no more than|under)\s+(\d+)\s+words?")
    max_sentences = _limit(text, r"(?:at most|no more than|under|exactly)\s+(\d+)\s+sentences?")
    max_characters = _limit(text, r"(?:at most|no more than|under)\s+(\d+)\s+characters?")
    forbidden = bool(re.search(r"\b(no explanation|without explanation|answer only|code only)\b", text))
    required = bool(re.search(r"\b(explain|show your work|provide reasoning)\b", text)) and not forbidden
    signature_match = re.search(r"`?(def\s+[A-Za-z_]\w*\s*\([^)]*\)\s*:?)`?", prompt)
    function_signature = signature_match.group(1) if signature_match else None

    labels = _labels(prompt)
    if labels:
        evidence.append("closed label set")
    required_keys = _json_keys(prompt)
    if required_keys:
        evidence.append("explicit JSON keys")

    if "json object" in text or required_keys:
        kind = "JSON object"
    elif "json array" in text:
        kind = "JSON array"
    elif "code only" in text or function_signature:
        kind = "code only"
    elif labels:
        kind = "multiple choice" if "choose" in text else "single label"
    elif "return an integer" in text or "integer sum" in text or "integer difference" in text:
        kind = "integer"
    elif "decimal" in text or "percentage" in text or "%" in text:
        kind = "decimal"
    elif "summary" in text:
        kind = "summary with word limit" if max_words is not None else "long string"
    else:
        kind = "short string"

    return ContractSpec(
        kind=kind,
        required_keys=required_keys,
        allowed_labels=labels,
        function_signature=function_signature,
        language="python" if "python" in text or function_signature else None,
        max_words=max_words,
        max_sentences=max_sentences,
        max_characters=max_characters,
        explanation_required=required,
        explanation_forbidden=forbidden,
        source_span_required="source order" in text or "source-span" in text,
        confidence=0.99 if evidence or function_signature or kind != "short string" else 0.70,
        evidence=tuple(evidence),
    )


def _limit(text: str, pattern: str) -> int | None:
    match = re.search(pattern, text)
    return int(match.group(1)) if match else None


def _labels(prompt: str) -> tuple[str, ...]:
    for pattern in (
        r"one of\s*(\[[^\]]+\])",
        r"from\s*(\[[^\]]+\])",
    ):
        match = re.search(pattern, prompt, flags=re.I)
        if not match:
            continue
        try:
            values = json.loads(match.group(1).replace("'", '"'))
        except json.JSONDecodeError:
            continue
        if isinstance(values, list) and 2 <= len(values) <= 20:
            return tuple(str(value) for value in values)
    return ()


def _json_keys(prompt: str) -> tuple[str, ...]:
    match = re.search(r"keys?\s+([A-Za-z_][\w-]*(?:\s*,\s*[A-Za-z_][\w-]*)+)", prompt, flags=re.I)
    if not match:
        return ()
    return tuple(value.strip() for value in match.group(1).split(","))
