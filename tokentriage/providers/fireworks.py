from __future__ import annotations

import json
import re
from typing import Any

import requests

from tokentriage.config import Settings
from tokentriage.schemas import CandidateAnswer, Task


class RemoteUnavailable(RuntimeError):
    """Raised when remote fallback is disabled or not configured."""


class FireworksProvider:
    def __init__(self, settings: Settings, timeout_seconds: int = 60) -> None:
        self.settings = settings
        self.timeout_seconds = timeout_seconds

    def solve(self, task: Task) -> CandidateAnswer:
        if not self.settings.remote_enabled:
            raise RemoteUnavailable("Fireworks remote is disabled or missing FIREWORKS_API_KEY/model")

        model = self.settings.remote_model_name
        url = self.settings.fireworks_base_url.rstrip("/") + "/chat/completions"
        system = (
            "You are a concise benchmark solver. "
            "Return only valid JSON matching this schema: {\"answer\": <final answer>} . "
            "Do not include explanations unless the task explicitly asks for them."
        )
        user = f"Task type: {task.task_type}\nTask:\n{task.prompt}"

        payload: dict[str, Any] = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0,
            "max_tokens": self.max_tokens_for(task.task_type),
        }
        headers = {
            "Authorization": f"Bearer {self.settings.fireworks_api_key}",
            "Content-Type": "application/json",
        }

        response = requests.post(url, headers=headers, json=payload, timeout=self.timeout_seconds)
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        answer = parse_answer(content)
        return CandidateAnswer(
            answer=answer,
            confidence=0.96,
            source="remote_fireworks",
            rationale="remote fallback",
            metadata={"model": model, "usage": data.get("usage", {})},
        )

    @staticmethod
    def max_tokens_for(task_type: str) -> int:
        if task_type in {"sentiment", "math", "ner", "formatting"}:
            return 128
        if task_type in {"summarization", "factual_qa", "logic"}:
            return 384
        if task_type in {"code_debug", "code_generation"}:
            return 768
        return 384


def parse_answer(content: str) -> Any:
    text = content.strip()
    try:
        payload = json.loads(text)
        if isinstance(payload, dict) and "answer" in payload:
            return payload["answer"]
        return payload
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        try:
            payload = json.loads(match.group(0))
            if isinstance(payload, dict) and "answer" in payload:
                return payload["answer"]
            return payload
        except json.JSONDecodeError:
            pass

    return text
