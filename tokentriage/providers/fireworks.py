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
        model = self.select_model_for(task.task_type)
        messages = build_messages(task)
        content, usage = self.chat_completion(
            model=model,
            messages=messages,
            max_tokens=self.max_tokens_for(task.task_type),
            response_format=True,
        )

        answer = parse_answer(content)
        return CandidateAnswer(
            answer=answer,
            confidence=0.96,
            source="remote_fireworks",
            rationale="remote fallback",
            metadata={"model": model, "usage": usage},
        )

    def chat_completion(
        self,
        model: str,
        messages: list[dict[str, str]],
        max_tokens: int,
        response_format: bool = True,
    ) -> tuple[str, dict[str, Any]]:
        self._ensure_base_configured()
        if self.settings.allowed_models and model not in self.settings.allowed_models:
            raise RemoteUnavailable("Fireworks model is not in ALLOWED_MODELS")

        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": 0,
            "max_tokens": max_tokens,
        }
        if response_format:
            payload["response_format"] = {"type": "json_object"}
        headers = {
            "Authorization": f"Bearer {self.settings.fireworks_api_key}",
            "Content-Type": "application/json",
        }
        url = self.settings.fireworks_base_url.rstrip("/") + "/chat/completions"

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=self.timeout_seconds)
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
        except requests.RequestException as exc:
            raise RemoteUnavailable(f"Fireworks request failed: {type(exc).__name__}") from exc
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise RemoteUnavailable("Fireworks response did not match expected chat schema") from exc
        return str(content), data.get("usage", {})

    def select_model_for(self, task_type: str) -> str:
        self._ensure_base_configured()
        allowed = self.settings.allowed_models
        explicit = self.settings.fireworks_model

        if explicit:
            if allowed and explicit not in allowed:
                raise RemoteUnavailable("Fireworks model is not in ALLOWED_MODELS: FIREWORKS_MODEL")
            return explicit

        if not allowed:
            raise RemoteUnavailable("Fireworks remote is not configured: missing ALLOWED_MODELS or FIREWORKS_MODEL")

        preferences = model_preferences_for(task_type)
        for preferred in preferences:
            for model in allowed:
                if preferred in model.lower():
                    return model
        return allowed[0]

    @staticmethod
    def max_tokens_for(task_type: str) -> int:
        if task_type in {"sentiment", "math"}:
            return 64
        if task_type in {"ner", "formatting"}:
            return 128
        if task_type in {"summarization", "factual_qa", "logic"}:
            return 256
        if task_type in {"code_debug", "code_generation"}:
            return 512
        return 256

    def _ensure_base_configured(self) -> None:
        if not self.settings.allow_remote:
            raise RemoteUnavailable("Fireworks remote is disabled by ALLOW_REMOTE=false")
        missing: list[str] = []
        if not self.settings.fireworks_api_key:
            missing.append("FIREWORKS_API_KEY")
        if not self.settings.fireworks_base_url:
            missing.append("FIREWORKS_BASE_URL")
        if not self.settings.fireworks_model and not self.settings.allowed_models:
            missing.append("ALLOWED_MODELS or FIREWORKS_MODEL")
        if missing:
            raise RemoteUnavailable("Fireworks remote is not configured: missing " + ", ".join(missing))


def model_preferences_for(task_type: str) -> tuple[str, ...]:
    if task_type in {"math", "logic", "code_debug", "code_generation"}:
        return ("kimi", "deepseek", "qwen", "codestral", "llama", "mixtral")
    if task_type in {"factual_qa", "summarization", "sentiment", "ner"}:
        return ("minimax", "gemma", "llama", "qwen", "kimi")
    return ()


def build_messages(task: Task) -> list[dict[str, str]]:
    system = (
        "You are a concise benchmark solver. "
        "Return only JSON matching: {\"answer\": <final answer>}. "
        "Do not include extra keys, markdown, or explanations."
    )
    instruction = task_instruction(task.task_type)
    user = f"Task type: {task.task_type}\nInstruction: {instruction}\nTask:\n{task.prompt}"
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def task_instruction(task_type: str) -> str:
    if task_type == "math":
        return "Solve carefully and put only the final value in answer unless the task requests a unit."
    if task_type == "logic":
        return "Return the final yes/no, option, or requested concise answer only."
    if task_type == "code_debug":
        return "Return the minimal fix, error, or output requested. No explanation unless explicitly requested."
    if task_type == "code_generation":
        return "Return code only in the answer string. Do not wrap it in markdown."
    if task_type == "ner":
        return "Preserve any requested schema; otherwise return a compact list or JSON object in answer."
    if task_type == "summarization":
        return "Obey the requested length and format exactly."
    if task_type == "sentiment":
        return "Return exactly one label if labels are provided."
    if task_type == "factual_qa":
        return "Answer directly and briefly."
    return "Answer directly in the requested format."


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
