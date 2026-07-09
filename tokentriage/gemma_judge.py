from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from tokentriage.config import Settings
from tokentriage.providers.fireworks import FireworksProvider, RemoteUnavailable
from tokentriage.schemas import CandidateAnswer, Task


@dataclass(slots=True)
class GemmaDecision:
    decision: str
    answer: Any = ""
    confidence: float = 0.0
    reason: str = ""
    chosen_index: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def accepts(self) -> bool:
        return self.decision == "accept" and self.confidence >= 0.70 and str(self.answer).strip() != ""


class GemmaJudge:
    def __init__(self, settings: Settings, provider: FireworksProvider | None = None) -> None:
        self.settings = settings
        self.provider = provider or FireworksProvider(settings)

    def available_model(self) -> str:
        if not self.settings.gemma_judge_enabled:
            raise RemoteUnavailable("Gemma judge disabled")
        allowed = self.settings.allowed_models
        if not allowed:
            raise RemoteUnavailable("Gemma judge requires ALLOWED_MODELS")
        for model in allowed:
            if "gemma" in model.lower():
                return model
        raise RemoteUnavailable("Gemma model not present in ALLOWED_MODELS")

    def verify(
        self,
        task: Task,
        candidate: CandidateAnswer,
        validator_reasons: list[str] | None = None,
    ) -> GemmaDecision | None:
        return self._call_json_mode(
            mode="verify",
            task=task,
            payload={
                "candidate_answer": candidate.answer,
                "candidate_source": candidate.source,
                "validator_reasons": validator_reasons or [],
                "allowed_decisions": ["accept", "repair", "escalate"],
            },
            max_tokens=64,
        )

    def arbitrate(self, task: Task, candidates: list[CandidateAnswer]) -> GemmaDecision | None:
        trimmed = candidates[:3]
        return self._call_json_mode(
            mode="arbitrate",
            task=task,
            payload={
                "candidate_answers": [candidate.answer for candidate in trimmed],
                "candidate_sources": [candidate.source for candidate in trimmed],
                "allowed_decisions": ["accept", "escalate"],
            },
            max_tokens=96,
        )

    def repair_format(self, task: Task, candidate: CandidateAnswer, constraints: str = "") -> GemmaDecision | None:
        return self._call_json_mode(
            mode="repair_format",
            task=task,
            payload={
                "candidate_answer": candidate.answer,
                "expected_output_constraints": constraints,
                "allowed_decisions": ["accept", "escalate"],
            },
            max_tokens=96,
        )

    def _call_json_mode(
        self,
        mode: str,
        task: Task,
        payload: dict[str, Any],
        max_tokens: int,
    ) -> GemmaDecision | None:
        try:
            model = self.available_model()
            content, usage = self.provider.chat_completion(
                model=model,
                messages=build_judge_messages(mode, task, payload),
                max_tokens=max_tokens,
                response_format=True,
            )
        except RemoteUnavailable:
            return None

        decision = parse_gemma_decision(content, mode)
        decision.metadata.update({"model": model, "usage": usage, "mode": mode})
        return decision


def build_judge_messages(mode: str, task: Task, payload: dict[str, Any]) -> list[dict[str, str]]:
    if mode == "verify":
        schema = '{"decision":"accept|repair|escalate","answer":"...","confidence":0.0,"reason":"short"}'
    elif mode == "arbitrate":
        schema = '{"decision":"accept|escalate","answer":"...","chosen_index":0,"confidence":0.0,"reason":"short"}'
    else:
        schema = '{"decision":"accept|escalate","answer":"...","confidence":0.0,"reason":"short"}'

    system = (
        "You are a strict Gemma quality-control judge. "
        f"Return only JSON matching {schema}. "
        "Prefer escalation when uncertain. Do not reveal reasoning."
    )
    user = {
        "mode": mode,
        "task_type": task.task_type,
        "prompt": task.prompt,
        **payload,
    }
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": json.dumps(user, ensure_ascii=False, sort_keys=True)},
    ]


def parse_gemma_decision(content: str, mode: str) -> GemmaDecision:
    try:
        payload = json.loads(content.strip())
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, flags=re.DOTALL)
        if not match:
            return GemmaDecision("escalate", confidence=0.0, reason="gemma_malformed_json", metadata={"mode": mode})
        try:
            payload = json.loads(match.group(0))
        except json.JSONDecodeError:
            return GemmaDecision("escalate", confidence=0.0, reason="gemma_malformed_json", metadata={"mode": mode})

    if not isinstance(payload, dict):
        return GemmaDecision("escalate", confidence=0.0, reason="gemma_non_object", metadata={"mode": mode})

    decision = str(payload.get("decision", "escalate")).strip().lower()
    allowed = {"accept", "repair", "escalate"} if mode == "verify" else {"accept", "escalate"}
    if decision not in allowed:
        decision = "escalate"

    confidence = safe_float(payload.get("confidence", 0.0))
    return GemmaDecision(
        decision=decision,
        answer=payload.get("answer", ""),
        confidence=max(0.0, min(1.0, confidence)),
        reason=str(payload.get("reason", ""))[:160],
        chosen_index=safe_int(payload.get("chosen_index")),
        metadata={"mode": mode},
    )


def safe_float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def safe_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
