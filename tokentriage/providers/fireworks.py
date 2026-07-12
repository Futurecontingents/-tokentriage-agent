from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Any

import requests

from tokentriage.answer_contract import AnswerContract, infer_answer_contract
from tokentriage.config import Settings, select_ranked_model
from tokentriage.model_registry import (
    classify_runtime_model,
    load_model_registry,
    production_intersection,
    provider_request_model,
    select_capability_model,
    select_registry_model,
)
from tokentriage.output_contracts import cap_for, infer_output_contract_class
from tokentriage.prompts.specialists import (
    N0_SPECIALIST_PROMPT_VERSION,
    SpecialistSelection,
    apply_specialist_contract,
    classify_specialist_category,
    specialist_instruction,
)
from tokentriage.response_parser import parse_response
from tokentriage.schemas import CandidateAnswer, Task


@dataclass(slots=True)
class RemoteFailure(RuntimeError):
    category: str
    message: str
    retryable: bool = False
    status_code: int | None = None
    retry_after_s: float | None = None
    model_specific: bool = False

    def __str__(self) -> str:
        return self.message


class RemoteUnavailable(RemoteFailure):
    """Raised when remote fallback cannot be attempted safely."""

    def __init__(self, message: str, *, category: str = "configuration") -> None:
        super().__init__(category=category, message=message, retryable=False)


class FireworksProvider:
    def __init__(self, settings: Settings, timeout_seconds: int | None = None) -> None:
        self.settings = settings
        self.registry_records = load_model_registry(settings.model_registry_path)
        self.production_allowed_models = production_intersection(
            settings.allowed_models, self.registry_records
        )
        self.timeout = (
            settings.remote_connect_timeout_s,
            float(timeout_seconds)
            if timeout_seconds is not None
            else settings.remote_read_timeout_s,
        )
        self.deadline: float | None = None

    def set_deadline(self, deadline: float | None) -> None:
        self.deadline = deadline

    def solve(self, task: Task) -> CandidateAnswer:
        model = self.select_model_for(
            task.task_type, override=str(task.metadata.get("_fireworks_model_override", ""))
        )
        specialist = classify_specialist_category(task)
        specialist_applied = self.settings.enable_category_prompts and specialist.specialized
        response_mode = (
            "contract_native" if specialist_applied else self.settings.fireworks_response_mode
        )
        contract = infer_answer_contract(task)
        if specialist_applied:
            contract = apply_specialist_contract(specialist, contract)
        messages = build_messages(
            task,
            contract,
            model=model,
            enable_category_prompts=self.settings.enable_category_prompts,
            prompt_style=self.settings.fireworks_prompt_style,
            response_mode=response_mode,
            specialist=specialist,
        )
        content, usage, diagnostics = self.chat_completion(
            model=model,
            messages=messages,
            max_tokens=self.max_tokens_for(task.task_type, task.prompt),
            response_format=self.response_format_for(contract, response_mode=response_mode),
            reasoning_effort=self.reasoning_effort_for_request(),
        )
        parsed = parse_response(content)
        diagnostics.update(
            {
                "parse_method": parsed.parse_method,
                "parse_error": parsed.parse_error,
                "raw_response": parsed.raw,
                "answer_type": parsed.answer_type,
                "answer_contract": contract.kind,
                "specialist_category": specialist.category,
                "specialist_confidence": specialist.confidence,
                "specialist_reason": specialist.reason,
                "specialist_prompt_applied": specialist_applied,
                "specialist_prompt_version": N0_SPECIALIST_PROMPT_VERSION
                if specialist_applied
                else "generic",
            }
        )
        return CandidateAnswer(
            answer=parsed.answer,
            confidence=1.0,
            source="remote_fireworks",
            rationale="single Fireworks attempt",
            metadata={
                "model": model,
                "usage": usage,
                "remote_diagnostics": diagnostics,
                "specialist_category": specialist.category,
                "specialist_confidence": specialist.confidence,
                "specialist_reason": specialist.reason,
                "specialist_prompt_applied": specialist_applied,
                "specialist_prompt_version": N0_SPECIALIST_PROMPT_VERSION
                if specialist_applied
                else "generic",
            },
        )

    def list_models(self) -> list[dict[str, Any]]:
        """Return sanitized endpoint model metadata for explicit research audits."""
        self._ensure_base_configured()
        url = self.settings.fireworks_base_url.rstrip("/") + "/models"
        headers = {"Authorization": f"Bearer {self.settings.fireworks_api_key}"}
        try:
            response = requests.get(url, headers=headers, timeout=self._bounded_timeout())
        except requests.Timeout as exc:
            raise RemoteFailure("timeout", "Fireworks model listing timed out", True) from exc
        except requests.ConnectionError as exc:
            raise RemoteFailure("connection_error", "Fireworks model listing failed", True) from exc
        except requests.RequestException as exc:
            raise RemoteFailure(
                "request_error", f"Fireworks model listing failed: {type(exc).__name__}", True
            ) from exc
        status = getattr(response, "status_code", 200)
        if status >= 400:
            raise self._http_failure(status, getattr(response, "headers", {}))
        try:
            payload = response.json()
        except ValueError as exc:
            raise RemoteFailure("malformed_response", "Model listing was not JSON") from exc
        rows = payload.get("data", []) if isinstance(payload, dict) else []
        if not isinstance(rows, list):
            raise RemoteFailure("malformed_response", "Model listing data was not a list")
        sanitized: list[dict[str, Any]] = []
        for row in rows:
            if not isinstance(row, dict) or not str(row.get("id", "")).strip():
                continue
            sanitized.append(
                {
                    key: row[key]
                    for key in (
                        "id",
                        "object",
                        "owned_by",
                        "display_name",
                        "context_length",
                        "status",
                    )
                    if key in row
                }
            )
        return sanitized

    def chat_completion(
        self,
        model: str,
        messages: list[dict[str, str]],
        max_tokens: int,
        response_format: bool = True,
        reasoning_effort: str | None = None,
        temperature: float = 0.0,
        use_compatibility_mapping: bool = True,
    ) -> tuple[str, dict[str, Any], dict[str, Any]]:
        self._ensure_base_configured()
        if model not in self.production_allowed_models:
            raise RemoteUnavailable(
                "Fireworks model is not in ALLOWED_MODELS", category="invalid_model"
            )

        if not 0.0 <= temperature <= 2.0:
            raise ValueError("temperature must be between 0.0 and 2.0")
        request_model = provider_request_model(model) if use_compatibility_mapping else model
        payload: dict[str, Any] = {
            "model": request_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if response_format:
            payload["response_format"] = {"type": "json_object"}
        if reasoning_effort:
            payload["reasoning_effort"] = reasoning_effort
        headers = {
            "Authorization": f"Bearer {self.settings.fireworks_api_key}",
            "Content-Type": "application/json",
        }
        url = self.settings.fireworks_base_url.rstrip("/") + "/chat/completions"
        started = perf_counter()
        timeout = self._bounded_timeout()
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=timeout)
        except requests.Timeout as exc:
            raise RemoteFailure("timeout", "Fireworks request timed out", retryable=True) from exc
        except requests.ConnectionError as exc:
            raise RemoteFailure(
                "connection_error", "Fireworks connection failed", retryable=True
            ) from exc
        except requests.RequestException as exc:
            raise RemoteFailure(
                "request_error", f"Fireworks request failed: {type(exc).__name__}", retryable=True
            ) from exc

        status = getattr(response, "status_code", 200)
        if status >= 400:
            raise self._http_failure(status, getattr(response, "headers", {}))
        try:
            data = response.json()
            choice = data["choices"][0]
            message = choice["message"]
            content = message.get("content", "")
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise RemoteFailure(
                "malformed_response", "Fireworks response did not match expected chat schema"
            ) from exc
        reasoning_content = str(message.get("reasoning_content", "") or "")
        raw_content = str(content or "")
        diagnostics = {
            "model": model,
            "request_model": request_model,
            "compatibility_mapping_applied": request_model != model,
            "attempt_http_status_class": f"{status // 100}xx",
            "http_status": status,
            "latency_ms": round((perf_counter() - started) * 1000, 3),
            "finish_reason": choice.get("finish_reason", "") if isinstance(choice, dict) else "",
            "response_format_mode": "json_object" if response_format else "text",
            "reasoning_effort": reasoning_effort or "default",
            "reasoning_content": reasoning_content,
            "reasoning_content_present": bool(reasoning_content),
            "reasoning_content_length": len(reasoning_content),
            "raw_content": raw_content,
            "raw_content_length": len(raw_content),
            "raw_content_type": type(content).__name__,
            "raw_response_shape": sorted(data.keys())
            if isinstance(data, dict)
            else type(data).__name__,
        }
        return str(content), data.get("usage", {}) if isinstance(data, dict) else {}, diagnostics

    def _bounded_timeout(self) -> tuple[float, float]:
        if self.deadline is None:
            return self.timeout
        remaining = self.deadline - perf_counter()
        if remaining <= 0:
            raise RemoteFailure("timeout", "Task deadline reached before provider call")
        connect = min(self.timeout[0], max(0.1, remaining / 2))
        read = min(self.timeout[1], max(0.1, remaining - connect))
        return connect, read

    def select_model_for(self, task_type: str, override: str = "") -> str:
        self._ensure_base_configured()
        explicit = override or self.settings.fireworks_model
        if not explicit and self.registry_records:
            selected = select_registry_model(
                task_type,
                self.production_allowed_models,
                self.registry_records,
            )
            if selected:
                return selected
        if not explicit and not self.settings.fireworks_model_ranking:
            selected = select_capability_model(task_type, self.production_allowed_models)
            if selected:
                return selected
        model, error = select_ranked_model(
            self.production_allowed_models,
            self.settings.fireworks_model_ranking,
            explicit,
            self.settings.strict_allowed_models,
        )
        if error:
            raise RemoteUnavailable(error, category="invalid_model")
        return model

    def max_tokens_for(self, task_type: str, prompt: str = "") -> int:
        if self.settings.fireworks_prompt_style == "ultimate_p0" and prompt:
            contract = infer_output_contract_class(prompt)
            tier = (
                "expanded"
                if contract.code in {"C3", "C5", "C10", "C11", "C12"}
                else "standard"
            )
            return cap_for(prompt, tier)
        if task_type in {"sentiment", "math"}:
            return self.settings.fireworks_max_tokens_simple
        if task_type in {"ner", "formatting"}:
            return self.settings.fireworks_max_tokens_structured
        if task_type == "summarization":
            return self.settings.fireworks_max_tokens_summarization
        if task_type in {"code_debug", "code_generation"}:
            return self.settings.fireworks_max_tokens_code
        if task_type in {"logic", "unknown", "factual_qa"}:
            return self.settings.fireworks_max_tokens_reasoning
        return self.settings.fireworks_max_tokens_default

    def response_format_for(
        self, contract: AnswerContract, *, response_mode: str | None = None
    ) -> bool:
        active_mode = response_mode or self.settings.fireworks_response_mode
        if active_mode == "plain_text":
            return False
        if active_mode == "contract_native":
            return contract.kind == "json_object"
        return True

    def reasoning_effort_for_request(self) -> str | None:
        return "none" if self.settings.fireworks_reasoning_mode == "none" else None

    def _ensure_base_configured(self) -> None:
        if not self.settings.allow_remote:
            raise RemoteUnavailable("Fireworks remote is disabled by ALLOW_REMOTE=false")
        missing: list[str] = []
        if not self.settings.fireworks_api_key:
            missing.append("FIREWORKS_API_KEY")
        if not self.settings.fireworks_base_url:
            missing.append("FIREWORKS_BASE_URL")
        if not self.settings.allowed_models:
            missing.append("ALLOWED_MODELS")
        if missing:
            raise RemoteUnavailable(
                "Fireworks remote is not configured: missing " + ", ".join(missing)
            )
        if self.settings.remote_configuration_error:
            raise RemoteUnavailable(
                self.settings.remote_configuration_error, category="invalid_model"
            )
        if self.settings.allowed_models and not self.production_allowed_models:
            raise RemoteUnavailable(
                "ALLOWED_MODELS contains no chat-eligible model",
                category="invalid_model",
            )

    @staticmethod
    def _http_failure(status: int, headers: Any) -> RemoteFailure:
        retry_after = _retry_after(headers)
        if status in {401, 403}:
            return RemoteFailure("authentication", f"Fireworks HTTP {status}", status_code=status)
        if status == 404:
            return RemoteFailure(
                "model_unavailable", "Fireworks HTTP 404", status_code=status, model_specific=True
            )
        if status in {400, 422}:
            return RemoteFailure("invalid_request", f"Fireworks HTTP {status}", status_code=status)
        if status == 429:
            return RemoteFailure("rate_limited", "Fireworks HTTP 429", True, status, retry_after)
        if status in {500, 502, 503, 504}:
            return RemoteFailure(
                "server_error", f"Fireworks HTTP {status}", True, status, retry_after
            )
        return RemoteFailure("http_error", f"Fireworks HTTP {status}", False, status, retry_after)


def _retry_after(headers: Any) -> float | None:
    if not isinstance(headers, dict):
        return None
    raw = headers.get("Retry-After") or headers.get("retry-after")
    try:
        return max(0.0, min(60.0, float(raw))) if raw is not None else None
    except (TypeError, ValueError):
        return None


def build_messages(
    task: Task,
    contract: AnswerContract | None = None,
    *,
    model: str = "",
    enable_category_prompts: bool = False,
    prompt_style: str = "baseline",
    response_mode: str = "json_object",
    specialist: SpecialistSelection | None = None,
) -> list[dict[str, str]]:
    active_specialist = specialist or classify_specialist_category(task)
    active_contract = contract or infer_answer_contract(task)
    if enable_category_prompts and active_specialist.specialized:
        active_contract = apply_specialist_contract(active_specialist, active_contract)
    if response_mode == "json_object":
        output_instruction = (
            'Return only JSON matching exactly: {"answer": <final answer>}. '
            "Do not include extra keys, Markdown, or commentary."
        )
    else:
        output_instruction = (
            "Return only the final answer in the exact requested type and structure. "
            "Do not include reasoning, explanation, commentary, prefixes, or Markdown."
        )
    if prompt_style == "track1_actual":
        family = classify_runtime_model(model).family
        if family == "kimi":
            system = (
                "Solve the task, silently verify the answer against every explicit "
                "requirement, then return only the final answer with no reasoning or extra text."
            )
        else:
            system = (
                "Solve the task exactly as requested. Return only the final answer in the "
                "requested format. Do not include explanations, reasoning, Markdown, or extra fields."
            )
    elif prompt_style == "ultimate_p0":
        system = "Solve the task exactly as requested."
    elif prompt_style == "strict_final":
        system = (
            "Solve the task carefully and reason internally. " + output_instruction
        )
    else:
        system = (
            "Solve the benchmark task carefully. " + output_instruction
        )
    contract_line = (
        f"Expected output: {active_contract.describe()}." if active_contract.known else ""
    )
    if active_contract.kind == "constrained_prose":
        contract_line += (
            " Preserve only claims supported by the source; do not add rankings, "
            "comparisons, or causal claims."
        )
    category_line = (
        specialist_instruction(active_specialist, active_contract)
        if enable_category_prompts and active_specialist.specialized
        else ""
    )
    user = (
        task.prompt
        if prompt_style in {"track1_actual", "ultimate_p0"}
        else "\n".join(
            part for part in (contract_line, category_line, f"Task:\n{task.prompt}") if part
        )
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def task_instruction(task_type: str) -> str:
    """Compatibility helper for older direct benchmark callers."""
    if task_type in {"code_debug", "code_generation"}:
        return "Return corrected code only when the task requests code."
    if task_type == "ner":
        return "Preserve the requested entity order and JSON shape."
    return ""


def parse_answer(content: str) -> Any:
    """Compatibility wrapper for direct benchmark callers."""
    return parse_response(content).answer
