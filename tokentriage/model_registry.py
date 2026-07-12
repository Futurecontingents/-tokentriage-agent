from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass

GENERAL = "general"
REASONING = "reasoning"
CODE = "code"
CHEAP = "cheap"
STRONG = "strong"

DIRECT_ANSWER = "direct_answer"
SEMANTIC_PARSER = "semantic_parser"
CRITIC = "critic"
VERIFIER = "verifier"
REPAIR = "repair"
FALLBACK = "fallback"

_FAMILY_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("gemma", re.compile(r"(?:^|[^a-z0-9])gemma(?:$|[^a-z]|[0-9])")),
    ("kimi", re.compile(r"(?:^|[^a-z0-9])kimi(?:$|[^a-z]|[0-9])")),
    ("minimax", re.compile(r"(?:^|[^a-z0-9])mini[-_]?max(?:$|[^a-z]|[0-9])")),
)
_CODE_MARKERS: tuple[str, ...] = (
    "code",
    "coder",
    "codestral",
    "devstral",
)
_REASONING_MARKERS: tuple[str, ...] = (
    "reason",
    "reasoning",
    "thinking",
    "deepseek",
    "glm",
    "qwq",
    "math",
    "kimi",
)
_STRONG_MARKERS: tuple[str, ...] = (
    "strong",
    "large",
    "pro",
    "ultra",
    "deepseek",
    "glm",
    "kimi",
    "minimax",
)
_CHEAP_TOKEN = re.compile(
    r"(?:^|[-_/])(e?4b|7b|8b|mini|flash|lite|small|nano)(?:$|[-_/])"
)
_STRONG_SIZE_TOKEN = re.compile(
    r"(?:^|[-_/])(2[67]b|3[12]b|70b|72b|120b|405b)(?:$|[-_/])"
)

_TASK_PREFERENCES: dict[str, tuple[str, ...]] = {
    "code_debug": (CODE, STRONG, REASONING, GENERAL),
    "code_generation": (CODE, STRONG, REASONING, GENERAL),
    "math": (REASONING, STRONG, GENERAL),
    "logic": (REASONING, STRONG, GENERAL),
    "factual_qa": (STRONG, REASONING, GENERAL),
    "summarization": (STRONG, GENERAL, REASONING),
    "sentiment": (CHEAP, GENERAL, STRONG),
    "ner": (CHEAP, GENERAL, STRONG),
    "formatting": (CHEAP, GENERAL, STRONG),
    "unknown": (STRONG, REASONING, GENERAL),
}

_ROLE_PREFERENCES: dict[str, tuple[str, ...]] = {
    DIRECT_ANSWER: (STRONG, REASONING, GENERAL),
    SEMANTIC_PARSER: (REASONING, STRONG, GENERAL),
    CRITIC: (REASONING, STRONG, GENERAL),
    VERIFIER: (REASONING, CHEAP, STRONG, GENERAL),
    REPAIR: (CODE, REASONING, STRONG, GENERAL),
    FALLBACK: (STRONG, GENERAL, REASONING),
}


@dataclass(frozen=True, slots=True)
class RuntimeModelCapabilities:
    """Soft capabilities inferred from one exact runtime-authorized model ID."""

    model_id: str
    capabilities: frozenset[str]

    @property
    def family(self) -> str:
        for family, _ in _FAMILY_PATTERNS:
            if family in self.capabilities:
                return family
        return "unknown"

    @property
    def chat_eligible(self) -> bool:
        # ALLOWED_MODELS is evaluator authority. Unknown future IDs stay eligible.
        return True

    @property
    def suggested_roles(self) -> tuple[str, ...]:
        return tuple(
            task_type
            for task_type, preferences in _TASK_PREFERENCES.items()
            if any(capability in self.capabilities for capability in preferences[:-1])
        )

    def supports(self, capability: str) -> bool:
        return capability in self.capabilities


@dataclass(frozen=True, slots=True)
class RuntimeModelRegistry:
    """Registry derived only from the evaluator-injected runtime allowlist."""

    models: tuple[RuntimeModelCapabilities, ...]

    @classmethod
    def from_allowed_models(cls, allowed_models: Iterable[str]) -> RuntimeModelRegistry:
        seen: set[str] = set()
        models: list[RuntimeModelCapabilities] = []
        for raw_model_id in allowed_models:
            model_id = str(raw_model_id).strip()
            if not model_id or model_id in seen:
                continue
            seen.add(model_id)
            models.append(classify_runtime_model(model_id))
        return cls(tuple(models))

    @property
    def model_ids(self) -> tuple[str, ...]:
        return tuple(model.model_id for model in self.models)

    def capabilities_for(self, model_id: str) -> frozenset[str]:
        for model in self.models:
            if model.model_id == model_id:
                return model.capabilities
        return frozenset()

    def select_for_task(self, task_type: str, *, exclude: Iterable[str] = ()) -> str:
        preferences = _TASK_PREFERENCES.get(task_type, _TASK_PREFERENCES["unknown"])
        return self.select_for_capabilities(preferences, exclude=exclude)

    def select_for_role(self, role: str, *, exclude: Iterable[str] = ()) -> str:
        """Select a runtime-authorized model using role-specific soft capabilities."""

        preferences = _ROLE_PREFERENCES.get(role, (STRONG, REASONING, GENERAL))
        return self.select_for_capabilities(preferences, exclude=exclude)

    def role_assignment(self) -> dict[str, str]:
        """Return a deterministic provisional assignment for every remote role.

        Tournament measurements may replace these capability priors. An independent
        critic and fallback use a distinct model when the runtime supplies one.
        """

        direct = self.select_for_role(DIRECT_ANSWER)
        parser = self.select_for_role(SEMANTIC_PARSER)
        critic = self.select_for_role(CRITIC, exclude=(parser,)) or parser
        verifier = self.select_for_role(VERIFIER)
        repair = self.select_for_role(REPAIR)
        fallback = self.select_for_role(FALLBACK, exclude=(direct,)) or direct
        return {
            DIRECT_ANSWER: direct,
            SEMANTIC_PARSER: parser,
            CRITIC: critic,
            VERIFIER: verifier,
            REPAIR: repair,
            FALLBACK: fallback,
        }

    def select_for_capabilities(
        self,
        preferences: Iterable[str],
        *,
        exclude: Iterable[str] = (),
    ) -> str:
        excluded = set(exclude)
        candidates = [model for model in self.models if model.model_id not in excluded]
        if not candidates:
            return ""
        ordered_preferences = tuple(preferences)

        def rank(model: RuntimeModelCapabilities) -> tuple[int | str, ...]:
            capability_scores = tuple(
                0 if capability in model.capabilities else 1
                for capability in ordered_preferences
            )
            # Prefer a general model over a code specialist when all requested
            # capability scores tie on a non-code task. The final ID tie-break
            # makes selection independent of ALLOWED_MODELS ordering.
            code_specialist_penalty = (
                1
                if CODE in model.capabilities
                and ordered_preferences[:1] not in {(CODE,), (REASONING,)}
                else 0
            )
            return (code_specialist_penalty, *capability_scores, model.model_id.casefold())

        return min(candidates, key=rank).model_id


def classify_runtime_model(model_id: str) -> RuntimeModelCapabilities:
    """Infer soft capabilities without rewriting or authorizing the model ID."""

    lowered = model_id.casefold()
    capabilities: set[str] = {GENERAL}

    for family, pattern in _FAMILY_PATTERNS:
        if pattern.search(lowered):
            capabilities.add(family)

    if any(_contains_id_token(lowered, marker) for marker in _CODE_MARKERS):
        capabilities.update({CODE, REASONING, STRONG})
    if any(_contains_id_token(lowered, marker) for marker in _REASONING_MARKERS):
        capabilities.add(REASONING)
    if any(
        _contains_id_token(lowered, marker) for marker in _STRONG_MARKERS
    ) or _STRONG_SIZE_TOKEN.search(lowered):
        capabilities.add(STRONG)
    if _CHEAP_TOKEN.search(lowered):
        capabilities.add(CHEAP)

    return RuntimeModelCapabilities(model_id, frozenset(capabilities))


def _contains_id_token(model_id: str, marker: str) -> bool:
    return bool(
        re.search(rf"(?:^|[-_/]){re.escape(marker)}(?:$|[-_/])", model_id)
    )


def filter_chat_models(runtime_allowed: tuple[str, ...]) -> tuple[str, ...]:
    """Compatibility wrapper: the evaluator's runtime list remains authoritative."""

    return RuntimeModelRegistry.from_allowed_models(runtime_allowed).model_ids


def production_intersection(
    runtime_allowed: tuple[str, ...], records: object = None
) -> tuple[str, ...]:
    """Compatibility wrapper returning the exact deduplicated runtime allowlist."""

    del records
    return RuntimeModelRegistry.from_allowed_models(runtime_allowed).model_ids


def select_capability_model(task_type: str, allowed: tuple[str, ...]) -> str:
    return RuntimeModelRegistry.from_allowed_models(allowed).select_for_task(task_type)
