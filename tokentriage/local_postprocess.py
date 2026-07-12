from __future__ import annotations

import json
import re
import textwrap
from collections.abc import Mapping
from typing import Any

from tokentriage.benchmark_validators import normalize_text

CONTINUATION_MARKER_RE = re.compile(r"^\s*(task type|task|answer)\s*:\s*", re.IGNORECASE | re.MULTILINE)
INLINE_CONTINUATION_MARKER_RE = re.compile(r"\s+(task type|task|answer)\s*:\s*", re.IGNORECASE)
NUMERIC_RE = re.compile(r"[-+]?\d[\d,]*(?:\.\d+)?")
FENCE_RE = re.compile(r"```(?:json|python|py|text)?\s*(.*?)```", re.IGNORECASE | re.DOTALL)


def postprocess_answer(answer: Any, task_type: str = "", validator: Mapping[str, Any] | None = None) -> str:
    text = strip_continuation_artifacts(str(answer))
    validator_type = str((validator or {}).get("type", "")).strip().lower()
    normalized_task = str(task_type or "").strip().lower()

    if validator_type in {"numeric_exact", "numeric_tolerance"} or normalized_task in {
        "math",
        "multi_step_word_problem",
    }:
        return postprocess_numeric(text)
    if validator_type == "label_exact" or normalized_task in {"sentiment", "logic", "logic_puzzle"}:
        return postprocess_label(text, validator)
    if validator_type == "json_contains" or normalized_task in {
        "formatting",
        "structured_ner",
        "formatting_json",
        "ner",
    }:
        return postprocess_json(text)
    if validator_type == "code_output_exact":
        return postprocess_code_output(text)
    if validator_type == "regex_match":
        return postprocess_regex(text)
    if validator_type == "python_function_tests" or normalized_task in {
        "code_generation",
        "code_debugging",
    }:
        return postprocess_code(text)
    if validator_type == "summary_constraints" or normalized_task in {"summarization", "summarization_constraints"}:
        return postprocess_summary(text, validator)
    return text.strip()


def strip_continuation_artifacts(text: str) -> str:
    if not text:
        return ""
    lines: list[str] = []
    for line in text.splitlines():
        if CONTINUATION_MARKER_RE.match(line):
            break
        lines.append(line)
    cleaned = "\n".join(lines).strip()
    cleaned = re.split(r"\n\s*(?:task type|task|answer)\s*:\s*", cleaned, maxsplit=1, flags=re.IGNORECASE)[0]
    cleaned = INLINE_CONTINUATION_MARKER_RE.split(cleaned, maxsplit=1)[0]
    return cleaned.strip()


def postprocess_numeric(text: str) -> str:
    match = NUMERIC_RE.search(text)
    if not match:
        return text.strip()
    return match.group(0).replace(",", "").rstrip(".")


def postprocess_label(text: str, validator: Mapping[str, Any] | None = None) -> str:
    allowed = label_candidates(validator)
    normalized_text = normalize_text(text)
    for label in allowed:
        normalized_label = normalize_text(label)
        if not normalized_label:
            continue
        if normalized_text == normalized_label:
            return str(label)
        if re.search(rf"\b{re.escape(normalized_label)}\b", normalized_text):
            return str(label)
    first_line = text.strip().splitlines()[0].strip() if text.strip() else ""
    if first_line:
        return first_line
    return text.strip()


def label_candidates(validator: Mapping[str, Any] | None = None) -> list[str]:
    if not validator:
        return []
    candidates: list[str] = []
    for key in ("expected", "label", "answer"):
        value = validator.get(key)
        if isinstance(value, str) and value.strip():
            candidates.append(value.strip())
    for key in ("aliases", "labels", "allowed_labels", "choices"):
        value = validator.get(key)
        if isinstance(value, list):
            candidates.extend(str(item).strip() for item in value if str(item).strip())
    seen: set[str] = set()
    unique: list[str] = []
    for item in candidates:
        marker = normalize_text(item)
        if marker and marker not in seen:
            seen.add(marker)
            unique.append(item)
    return unique


def postprocess_json(text: str) -> str:
    candidate = first_json_candidate(text)
    if candidate is None:
        return text.strip()
    try:
        payload = json.loads(candidate)
    except json.JSONDecodeError:
        return text.strip()
    return json.dumps(payload, ensure_ascii=False, sort_keys=True)


def first_json_candidate(text: str) -> str | None:
    raw = text.strip()
    fenced = FENCE_RE.search(raw)
    if fenced:
        raw = fenced.group(1).strip()
    for index, char in enumerate(raw):
        if char not in "{[":
            continue
        candidate = balanced_json_slice(raw, index)
        if candidate is None:
            continue
        try:
            json.loads(candidate)
        except json.JSONDecodeError:
            continue
        return candidate
    return None


def balanced_json_slice(text: str, start: int) -> str | None:
    opener = text[start]
    closer = "}" if opener == "{" else "]"
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
            continue
        if char == opener:
            depth += 1
        elif char == closer:
            depth -= 1
            if depth == 0:
                return text[start : index + 1]
    return None


def postprocess_code(text: str) -> str:
    raw = text.strip()
    fenced = FENCE_RE.search(raw)
    if fenced:
        raw = fenced.group(1).strip()
    if not raw:
        return raw

    lines = [line.rstrip() for line in raw.splitlines()]
    start = 0
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(("def ", "class ", "async def ", "from ", "import ", "@", "if __name__")):
            start = index
            break
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*\s*=", stripped):
            start = index
            break
    cleaned = "\n".join(lines[start:]).strip()
    cleaned = strip_continuation_artifacts(cleaned)
    return textwrap.dedent(cleaned).strip()


def postprocess_code_output(text: str) -> str:
    cleaned = strip_continuation_artifacts(text).strip()
    if not cleaned:
        return cleaned
    first_line = next((line.strip() for line in cleaned.splitlines() if line.strip()), cleaned)
    return first_line.strip("`'\" ")


def postprocess_regex(text: str) -> str:
    cleaned = strip_continuation_artifacts(text).strip()
    if not cleaned:
        return cleaned
    return next((line.strip() for line in cleaned.splitlines() if line.strip()), cleaned)


def postprocess_summary(text: str, validator: Mapping[str, Any] | None = None) -> str:
    cleaned = strip_continuation_artifacts(text).strip()
    if not cleaned:
        return cleaned

    sentences = [item.strip() for item in re.split(r"(?<=[.!?])\s+", cleaned) if item.strip()]
    max_sentences = validator.get("max_sentences") if validator else None
    if isinstance(max_sentences, int) and max_sentences > 0 and len(sentences) > max_sentences:
        cleaned = " ".join(sentences[:max_sentences]).strip()

    max_words = validator.get("max_words") if validator else None
    if isinstance(max_words, int) and max_words > 0:
        words = cleaned.split()
        if len(words) > max_words:
            cleaned = " ".join(words[:max_words]).rstrip(" ,;:-")
    return cleaned.strip()


def has_continuation_artifact(text: Any) -> bool:
    raw = str(text or "")
    return bool(CONTINUATION_MARKER_RE.search(raw) or INLINE_CONTINUATION_MARKER_RE.search(raw))
