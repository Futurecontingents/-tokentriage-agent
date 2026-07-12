from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from tokentriage.schemas import Task

AnswerKind = Literal[
    "unknown",
    "scalar_string",
    "numeric",
    "boolean",
    "enum",
    "ordered_list",
    "list_of_strings",
    "json_object",
    "json_array",
    "code",
    "constrained_prose",
]


@dataclass(frozen=True, slots=True)
class AnswerContract:
    kind: AnswerKind = "unknown"
    confidence: float = 0.0
    source: str = "unknown"
    allowed_labels: tuple[str, ...] = ()
    max_words: int | None = None
    max_sentences: int | None = None
    required_words: tuple[str, ...] = ()
    forbidden_words: tuple[str, ...] = ()

    @property
    def known(self) -> bool:
        return self.kind != "unknown"

    def describe(self) -> str:
        labels = f" one label from {list(self.allowed_labels)!r}" if self.allowed_labels else ""
        descriptions = {
            "scalar_string": "a single string",
            "numeric": "a single numeric value",
            "boolean": "a boolean value",
            "enum": labels.strip() or "one allowed label",
            "ordered_list": "an ordered JSON list",
            "list_of_strings": "a JSON array of strings in the requested order",
            "json_object": "a valid JSON object only",
            "json_array": "a valid JSON array only",
            "code": "code only",
            "constrained_prose": "prose satisfying the stated constraints",
            "unknown": "the format explicitly requested by the task",
        }
        return descriptions[self.kind]


def infer_answer_contract(task: Task) -> AnswerContract:
    explicit = _explicit_contract(task)
    if explicit is not None:
        return explicit

    prompt = task.prompt
    lower = prompt.lower()
    labels = _labels_from_prompt(prompt)
    if labels:
        return AnswerContract("enum", 0.9, "prompt_choices", allowed_labels=labels)
    if task.task_type == "sentiment":
        return AnswerContract("enum", 0.85, "category", ("positive", "negative", "neutral"))
    if re.search(r"\bconvert\s+to\s+(?:uppercase|lowercase|title case)\s*:", lower):
        return AnswerContract("scalar_string", 0.9, "prompt")
    if re.search(r"\bextract\s+(?:an?\s+)?(?:email|url)\b", lower):
        return AnswerContract("scalar_string", 0.8, "prompt")
    if re.search(
        r"\b(return|output|respond with|answer with)\s+(?:only\s+)?(?:valid\s+)?json\s+(?:object|dictionary)\b",
        lower,
    ):
        return AnswerContract("json_object", 0.9, "prompt")
    if re.search(r"\breturn\s+json\s+with\s+keys?\b", lower):
        return AnswerContract("json_object", 0.95, "explicit_json_fields")
    if re.search(r"\b(?:into|as)\s+json\s+under\b", lower):
        return AnswerContract("json_object", 0.95, "structured_json_prompt")
    if re.search(
        r"\b(return|output|respond with|answer with)\s+(?:only\s+)?(?:a\s+)?(?:json\s+)?(?:array|list)\b",
        lower,
    ):
        if all(term in lower for term in ("text", "start", "end", "type")):
            return AnswerContract("json_array", 0.9, "prompt_structured_ner")
        kind: AnswerKind = (
            "list_of_strings" if "string" in lower or task.task_type == "ner" else "ordered_list"
        )
        return AnswerContract(kind, 0.85, "prompt")
    if task.task_type == "ner" or "named entities" in lower:
        return AnswerContract("list_of_strings", 0.75, "category")
    if re.fullmatch(
        r"\s*return\s+(?:only\s+integer\s+[-+]?\d+|only\s+[-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:e[-+]?\d+)?(?:\s+as\s+a\s+number)?|exactly\s+(?:true|false))\.\s*",
        lower,
    ):
        kind: AnswerKind = "boolean" if re.search(r"\b(?:true|false)\b", lower) else "numeric"
        return AnswerContract(kind, 1.0, "explicit_literal_directive")
    if task.task_type in {"math", "arithmetic"} or re.search(
        r"\b(single\s+)?numeric\s+(?:value|answer)\b", lower
    ):
        return AnswerContract("numeric", 0.8, "category_or_prompt")
    if re.search(r"\b(true|false)\b", lower) and re.search(r"\b(return|answer|respond)\b", lower):
        return AnswerContract("boolean", 0.7, "prompt")
    if task.task_type == "code_debug" and re.search(
        r"\b(?:what\s+(?:does|will).+\bprint|what\s+is\s+the\s+output)\b",
        lower,
        flags=re.DOTALL,
    ):
        return AnswerContract("scalar_string", 0.95, "code_output_prompt")
    if task.task_type in {"code_debug", "code_generation"} or "code only" in lower:
        return AnswerContract("code", 0.75, "category_or_prompt")
    if task.task_type == "summarization" or any(
        term in lower for term in ("summarize", "summary", "tl;dr")
    ):
        return AnswerContract(
            "constrained_prose",
            0.65,
            "category",
            max_words=_number_constraint(lower, "words?"),
            max_sentences=_number_constraint(lower, "sentences?"),
            required_words=_summary_required_words(prompt),
        )
    if "one word" in lower or "single string" in lower:
        return AnswerContract("scalar_string", 0.7, "prompt")
    return AnswerContract()


def _summary_required_words(prompt: str) -> tuple[str, ...]:
    match = re.search(
        r"\band\s+include\s+(?:the\s+word\s+)?(?P<phrase>[A-Za-z][A-Za-z0-9_-]*(?:\s+[A-Za-z][A-Za-z0-9_-]*){0,2})\s*:",
        prompt,
        flags=re.IGNORECASE,
    )
    return (match.group("phrase").strip(),) if match else ()


def _explicit_contract(task: Task) -> AnswerContract | None:
    for container in (task.raw, task.metadata):
        raw = (
            container.get("answer_contract")
            or container.get("output_contract")
            or container.get("answer_type")
        )
        if not isinstance(raw, str):
            continue
        normalized = raw.strip().lower().replace("-", "_").replace(" ", "_")
        aliases: dict[str, AnswerKind] = {
            "string": "scalar_string",
            "scalar_string": "scalar_string",
            "number": "numeric",
            "numeric": "numeric",
            "numeric_scalar": "numeric",
            "boolean": "boolean",
            "bool": "boolean",
            "label": "enum",
            "enum": "enum",
            "list": "ordered_list",
            "ordered_list": "ordered_list",
            "list_of_strings": "list_of_strings",
            "json_object": "json_object",
            "object": "json_object",
            "json_array": "json_array",
            "array": "json_array",
            "code": "code",
            "prose": "constrained_prose",
            "constrained_prose": "constrained_prose",
        }
        kind = aliases.get(normalized)
        if kind:
            labels = _labels_from_fields(task)
            return AnswerContract(kind, 1.0, "explicit_field", labels)
    labels = _labels_from_fields(task)
    if labels:
        return AnswerContract("enum", 1.0, "explicit_choices", labels)
    return None


def _labels_from_fields(task: Task) -> tuple[str, ...]:
    for container in (task.raw, task.metadata):
        for key in ("choices", "labels", "allowed_labels", "options"):
            values = container.get(key)
            if isinstance(values, list) and all(
                isinstance(value, (str, int, float)) for value in values
            ):
                return tuple(str(value) for value in values)
    return ()


def _labels_from_prompt(prompt: str) -> tuple[str, ...]:
    match = re.search(
        r"(?:choose|one label from|one of)\s*[\[\(]([^\]\)]+)[\]\)]", prompt, flags=re.IGNORECASE
    )
    if not match:
        return ()
    values = tuple(item.strip(" '\"") for item in match.group(1).split(",") if item.strip(" '\""))
    return values if len(values) >= 2 else ()


def _number_constraint(text: str, noun: str) -> int | None:
    match = re.search(rf"(?:at most|no more than|under|less than)?\s*(\d+)\s+{noun}", text)
    return int(match.group(1)) if match else None
