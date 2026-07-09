from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from tokentriage.features import TaskFeatures, extract_features
from tokentriage.local_solvers.code_solver import simple_python_function, try_code
from tokentriage.local_solvers.factual_solver import KNOWN_FACTS, explicit_answer
from tokentriage.schemas import Task

RiskLevel = str


@dataclass(frozen=True, slots=True)
class RiskAssessment:
    level: RiskLevel
    reasons: list[str]
    prefer_remote: bool
    allow_local_llm: bool
    allow_deterministic: bool


LOGIC_RISK_WORDS = (
    "each",
    "different",
    "exactly one",
    "seating",
    "left",
    "right",
    "before",
    "after",
    "between",
    "constraint",
)

RELATIVE_MATH_WORDS = (
    "remaining",
    "remain",
    "sold",
    "more than",
    "less than",
    "discount",
    "percent",
    "after",
    "before",
    "twice",
    "half",
    "total",
)

STRICT_SUMMARY_WORDS = (
    "exactly",
    "at most",
    "no more than",
    "under",
    "bullet",
    "bullets",
    "json",
    "schema",
)

SEMANTIC_NER_WORDS = (
    "label",
    "labels",
    "person",
    "people",
    "organization",
    "organisations",
    "organizations",
    "company",
    "location",
    "role",
    "category",
    "semantic",
)


def assess_task_risk(task: Task, task_type: str, features: dict[str, Any] | TaskFeatures | None = None) -> RiskAssessment:
    prompt = task.prompt
    lower = " ".join(prompt.lower().split())
    extracted = normalize_features(prompt, features)
    reasons: list[str] = []
    level: RiskLevel = "safe"
    allow_deterministic = True
    allow_local_llm = True

    if task_type == "unknown":
        reasons.append("unknown_task_type")
        level = "high"
        allow_deterministic = False
        allow_local_llm = False

    if task_type == "logic" and any(word in lower for word in LOGIC_RISK_WORDS):
        reasons.append("constraint_logic_keywords")
        level = "high"
        allow_deterministic = False
        allow_local_llm = False

    if task_type == "math" and is_relative_multistep_math(lower, extracted):
        reasons.append("relative_multistep_math")
        level = "high"
        allow_deterministic = False
        allow_local_llm = False

    if task_type == "code_generation" and simple_python_function(prompt) is None:
        reasons.append("unsupported_code_generation_template")
        level = "high"
        allow_deterministic = False
        allow_local_llm = False

    if task_type == "code_debug" and try_code(task) is None:
        reasons.append("nontrivial_code_debug")
        level = "high"
        allow_deterministic = False
        allow_local_llm = False

    if task_type == "factual_qa" and not factual_answer_is_grounded(prompt):
        reasons.append("factual_answer_not_grounded_locally")
        level = "high"
        allow_deterministic = False
        allow_local_llm = False

    if task_type == "summarization" and has_strict_summary_requirement(lower):
        reasons.append("strict_summary_format")
        level = "high"
        allow_deterministic = False

    if task_type == "ner" and requires_semantic_ner_labels(lower):
        reasons.append("semantic_ner_labels")
        level = "high"
        allow_deterministic = False

    if not reasons:
        if task_type in {"summarization", "logic", "factual_qa", "code_debug", "code_generation"}:
            reasons.append(f"{task_type}_needs_verification")
            level = "medium"
        else:
            reasons.append("structured_low_risk")

    prefer_remote = level == "high"
    return RiskAssessment(
        level=level,
        reasons=reasons,
        prefer_remote=prefer_remote,
        allow_local_llm=allow_local_llm,
        allow_deterministic=allow_deterministic,
    )


def normalize_features(prompt: str, features: dict[str, Any] | TaskFeatures | None) -> TaskFeatures:
    if isinstance(features, TaskFeatures):
        return features
    if isinstance(features, dict):
        extracted = extract_features(prompt)
        values = {field: getattr(extracted, field) for field in TaskFeatures.__dataclass_fields__}
        values.update({key: value for key, value in features.items() if key in values})
        return TaskFeatures(**values)
    return extract_features(prompt)


def is_relative_multistep_math(lower: str, features: TaskFeatures) -> bool:
    if not features.has_numbers:
        return False
    numbers = re.findall(r"\d+(?:\.\d+)?", lower)
    has_relative_word = any(word in lower for word in RELATIVE_MATH_WORDS)
    return len(numbers) >= 2 and has_relative_word


def factual_answer_is_grounded(prompt: str) -> bool:
    lower = prompt.lower()
    if explicit_answer(prompt):
        return True
    return any(key in lower for key in KNOWN_FACTS)


def has_strict_summary_requirement(lower: str) -> bool:
    if any(word in lower for word in STRICT_SUMMARY_WORDS):
        return True
    return bool(re.search(r"\b\d+\s+(?:word|words|sentence|sentences|bullet|bullets)\b", lower))


def requires_semantic_ner_labels(lower: str) -> bool:
    if any(word in lower for word in SEMANTIC_NER_WORDS):
        direct_patterns = ("emails", "urls", "dates")
        return not any(pattern in lower for pattern in direct_patterns)
    return False
