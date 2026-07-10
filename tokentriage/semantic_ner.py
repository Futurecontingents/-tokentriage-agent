from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from time import perf_counter

from tokentriage.schemas import Task
from tokentriage.semantic import SemanticToolResult

SEMANTIC_NER_VERSION = "semantic-ner-v1"
SEMANTIC_NER_VERIFIER_VERSION = "semantic-ner-verify-v1"

_SOURCE_MARKER = re.compile(r"(?is)(?:^|\n)\s*(?:text|source|passage|input)\s*:\s*(.+)\Z")
_ACTION = re.compile(r"\b(?:extract|identify|list|return|find)\b", re.IGNORECASE)
_ENTITY_WORD = re.compile(
    r"\b(?:ner|entity|entities|email(?:s)?|url(?:s)?|date(?:s)?|time(?:s)?|"
    r"phone(?:\s+numbers?)?|money|amounts?|percentages?|names?|people|"
    r"organizations?|locations?)\b",
    re.IGNORECASE,
)
_TYPE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("email", re.compile(r"\be-?mails?\b", re.IGNORECASE)),
    ("url", re.compile(r"\burls?\b|\bweb\s+(?:addresses|links)\b", re.IGNORECASE)),
    ("phone", re.compile(r"\bphone(?:\s+numbers?)?\b", re.IGNORECASE)),
    ("percentage", re.compile(r"\bpercentages?\b|\bpercent\s+values?\b", re.IGNORECASE)),
    ("money", re.compile(r"\bmoney\b|\bmonetary\s+amounts?\b|\bcurrency\s+amounts?\b", re.IGNORECASE)),
    ("time", re.compile(r"\btimes?\b", re.IGNORECASE)),
    ("date", re.compile(r"\bdates?\b", re.IGNORECASE)),
    ("person", re.compile(r"\b(?:persons?|people|names?)\b", re.IGNORECASE)),
    ("organization", re.compile(r"\borganizations?\b|\bcompanies\b", re.IGNORECASE)),
    ("location", re.compile(r"\blocations?\b|\bplaces\b", re.IGNORECASE)),
)
_EXACT_TYPES = {"email", "url", "phone", "percentage", "money", "time", "date"}


@dataclass(frozen=True, slots=True)
class SourceSpan:
    text: str
    start: int
    end: int
    entity_type: str

    def diagnostic(self) -> dict[str, object]:
        return {
            "text": self.text,
            "type": self.entity_type,
            "start": self.start,
            "end": self.end,
        }

    def structured(self) -> dict[str, object]:
        return {
            "text": self.text,
            "start": self.start,
            "end": self.end,
            "type": self.entity_type,
        }


def analyze_ner_task(task: Task) -> SemanticToolResult:
    """Recognize only explicit, source-delimited NER extraction requests."""

    started = perf_counter()
    prompt = task.prompt
    marker = _SOURCE_MARKER.search(prompt)
    instruction = prompt[: marker.start()] if marker else prompt
    recognized = bool(_ACTION.search(instruction) and _ENTITY_WORD.search(instruction))
    if not recognized:
        return _result(False, False, None, False, 0.0, (), (), "", started)
    if marker is None:
        return _result(
            True,
            False,
            None,
            False,
            0.0,
            ("source_not_delimited",),
            (),
            "semantic_ner",
            started,
        )

    requested = _requested_types(instruction)
    if not requested:
        return _result(
            True,
            False,
            None,
            False,
            0.0,
            ("unsupported_or_unspecified_entity_type",),
            (),
            "semantic_ner",
            started,
        )
    source = marker.group(1)
    structured = _requires_structured_output(instruction)
    spans = tuple(_source_spans(source, requested))
    unsupported = sorted(set(requested) - _EXACT_TYPES)
    if unsupported:
        return _result(
            True,
            False,
            None,
            False,
            0.0,
            tuple(f"unsupported_entity_type:{entity_type}" for entity_type in unsupported),
            spans,
            "semantic_ner",
            started,
            requested_types=requested,
            output_schema="structured" if structured else "strings",
            source_length=len(source),
        )
    if not _json_array_requested(instruction):
        return _result(
            True,
            False,
            None,
            False,
            0.0,
            ("unsupported_output_schema",),
            spans,
            "semantic_ner",
            started,
            requested_types=requested,
            output_schema="structured" if structured else "strings",
            source_length=len(source),
        )

    candidate: object = [span.structured() for span in spans] if structured else [span.text for span in spans]
    return _result(
        True,
        True,
        candidate,
        True,
        1.0,
        (),
        spans,
        "semantic_ner_exact",
        started,
        requested_types=requested,
        output_schema="structured" if structured else "strings",
        source_length=len(source),
        source_span_count=len(spans),
    )


def verify_ner_answer(task: Task, answer: object, analysis: SemanticToolResult | None = None) -> SemanticToolResult:
    """Verify a candidate against exact source spans when the request is supported."""

    started = perf_counter()
    base = analysis or analyze_ner_task(task)
    if not base.recognized or not base.supported:
        return _result(
            base.recognized,
            base.supported,
            None,
            False,
            0.0,
            base.failure_reasons,
            (),
            "semantic_ner_verify",
            started,
            **base.metadata,
        )
    parsed = _decode_answer(answer)
    if not isinstance(parsed, list):
        return _result(
            True,
            True,
            None,
            False,
            0.0,
            ("semantic_ner_expected_json_array",),
            base.evidence,
            "semantic_ner_verify",
            started,
            **base.metadata,
        )
    structured = base.metadata.get("output_schema") == "structured"
    expected = list(base.evidence)
    actual = _normalize_candidate(parsed, structured)
    if actual is None:
        return _result(
            True,
            True,
            None,
            False,
            0.0,
            ("semantic_ner_invalid_entity_schema",),
            base.evidence,
            "semantic_ner_verify",
            started,
            **base.metadata,
        )
    if (structured and actual != expected) or (
        not structured
        and [str(item.get("text", "")) for item in actual]
        != [str(item.get("text", "")) for item in expected]
    ):
        reasons = _comparison_reasons(expected, actual, structured)
        return _result(
            True,
            True,
            None,
            False,
            0.0,
            reasons,
            base.evidence,
            "semantic_ner_verify",
            started,
            **base.metadata,
        )
    return _result(
        True,
        True,
        answer,
        True,
        1.0,
        (),
        base.evidence,
        "semantic_ner_verify",
        started,
        **base.metadata,
    )


def _result(
    recognized: bool,
    supported: bool,
    candidate: object | None,
    verified: bool,
    confidence: float,
    reasons: tuple[str, ...],
    spans: Iterable[SourceSpan] | Iterable[dict[str, object]],
    route_name: str,
    started: float,
    **metadata: object,
) -> SemanticToolResult:
    evidence: tuple[dict[str, object], ...] = tuple(
        span.diagnostic() if isinstance(span, SourceSpan) else dict(span) for span in spans
    )
    return SemanticToolResult(
        recognized=recognized,
        supported=supported,
        candidate_answer=candidate,
        verified=verified,
        confidence=confidence,
        failure_reasons=reasons,
        evidence=evidence,
        route_name=route_name,
        runtime_ms=round((perf_counter() - started) * 1000, 3),
        metadata=dict(metadata),
    )


def _requested_types(instruction: str) -> tuple[str, ...]:
    requested = [entity_type for entity_type, pattern in _TYPE_PATTERNS if pattern.search(instruction)]
    if re.search(r"\b(?:named\s+)?entities\b", instruction, re.IGNORECASE) and not requested:
        return ()
    return tuple(dict.fromkeys(requested))


def _json_array_requested(instruction: str) -> bool:
    return bool(re.search(r"\bjson\s+(?:array|list)\b|\barray\s+of\b", instruction, re.IGNORECASE))


def _requires_structured_output(instruction: str) -> bool:
    lower = instruction.lower()
    return all(word in lower for word in ("text", "start", "end", "type")) and _json_array_requested(instruction)


def _source_spans(source: str, requested: tuple[str, ...]) -> list[SourceSpan]:
    spans: list[SourceSpan] = []
    for entity_type in requested:
        for match in _pattern_for(entity_type, source):
            text, start, end = match
            if start < end:
                spans.append(SourceSpan(text, start, end, entity_type))
    unique: dict[tuple[int, int, str], SourceSpan] = {}
    for span in spans:
        unique[(span.start, span.end, span.entity_type)] = span
    return sorted(unique.values(), key=lambda span: (span.start, span.end, span.entity_type))


def _pattern_for(entity_type: str, source: str) -> list[tuple[str, int, int]]:
    if entity_type == "email":
        return _matches(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", source)
    if entity_type == "url":
        raw = _matches(r"https?://[^\s<>()\[\]{}]+", source)
        return [(text.rstrip(".,;:!?"), start, start + len(text.rstrip(".,;:!?"))) for text, start, _ in raw]
    if entity_type == "phone":
        return _matches(r"(?<!\w)(?:\+\d{1,3}[ -]?)?(?:\(\d{2,3}\)[ -]?)?\d{3}[ -]\d{3}[ -]\d{4}(?!\w)", source)
    if entity_type == "percentage":
        return _matches(r"(?<!\w)\d+(?:\.\d+)?\s*%(?!\w)", source)
    if entity_type == "money":
        return _matches(r"(?:[$€£]\s?\d+(?:,\d{3})*(?:\.\d{2})?|\d+(?:\.\d{2})?\s(?:USD|EUR|GBP))", source)
    if entity_type == "time":
        return _matches(r"(?<!\d)(?:[01]?\d|2[0-3]):[0-5]\d(?:\s?[AP]M)?(?!\d)", source)
    if entity_type == "date":
        patterns = (
            r"\b\d{4}-\d{2}-\d{2}\b",
            r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2},\s+\d{4}\b",
        )
        return [item for pattern in patterns for item in _matches(pattern, source)]
    return []


def _matches(pattern: str, source: str) -> list[tuple[str, int, int]]:
    return [(match.group(0), match.start(), match.end()) for match in re.finditer(pattern, source)]


def _decode_answer(answer: object) -> object:
    if not isinstance(answer, str):
        return answer
    try:
        return json.loads(answer)
    except json.JSONDecodeError:
        return answer


def _normalize_candidate(payload: list[object], structured: bool) -> list[dict[str, object]] | None:
    if structured:
        normalized: list[dict[str, object]] = []
        for item in payload:
            if not isinstance(item, dict):
                return None
            text, start, end, entity_type = item.get("text"), item.get("start"), item.get("end"), item.get("type")
            if not isinstance(text, str) or not isinstance(start, int) or not isinstance(end, int) or not isinstance(entity_type, str):
                return None
            normalized.append({"text": text, "type": entity_type, "start": start, "end": end})
        return normalized
    if not all(isinstance(item, str) for item in payload):
        return None
    return [{"type": "", "start": -1, "end": -1, "text": item} for item in payload]


def _comparison_reasons(
    expected: list[dict[str, object]], actual: list[dict[str, object]], structured: bool
) -> tuple[str, ...]:
    expected_text = [str(item.get("text", "")) for item in expected]
    actual_text = [str(item.get("text", "")) for item in actual]
    if actual_text != expected_text:
        missing = [item for item in expected_text if item not in actual_text]
        extra = [item for item in actual_text if item not in expected_text]
        if missing:
            return tuple(f"likely_missing_{item}" for item in missing)
        if extra:
            return tuple(f"text_not_in_source:{item}" for item in extra)
        return ("source_order_mismatch_or_duplicate",)
    return ("invalid_offset_or_entity_type",) if structured else ("semantic_ner_mismatch",)
