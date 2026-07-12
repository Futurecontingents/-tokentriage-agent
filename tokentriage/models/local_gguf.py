from __future__ import annotations

import signal
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any

from tokentriage.config import DEFAULT_LOCAL_GGUF_STOP_SEQUENCES, Settings
from tokentriage.local_postprocess import postprocess_answer
from tokentriage.response_parser import parse_response
from tokentriage.schemas import CandidateAnswer, Task


@dataclass(slots=True)
class LocalGGUFConfig:
    enabled: bool
    model_path: str
    n_ctx: int = 1024
    threads: int = 2
    max_tokens: int = 64
    timeout_s: float = 20.0
    temperature: float = 0.0
    stop_sequences: tuple[str, ...] = DEFAULT_LOCAL_GGUF_STOP_SEQUENCES

    @classmethod
    def from_settings(cls, settings: Settings) -> LocalGGUFConfig:
        return cls(
            enabled=settings.enable_local_gguf,
            model_path=settings.local_model_path,
            n_ctx=settings.local_gguf_n_ctx,
            threads=settings.local_gguf_threads,
            max_tokens=settings.local_gguf_max_tokens,
            timeout_s=settings.local_gguf_timeout_s,
            temperature=settings.local_gguf_temperature,
            stop_sequences=settings.local_gguf_stop_sequences,
        )


class LocalGGUFSolver:
    def __init__(self, config: LocalGGUFConfig) -> None:
        self.config = config
        self._llm: Any | None = None
        self._model_hash: str = ""
        self.last_error: str = ""

    @classmethod
    def from_settings(cls, settings: Settings) -> LocalGGUFSolver:
        return cls(LocalGGUFConfig.from_settings(settings))

    def solve(
        self,
        task: Task,
        *,
        role: str = "solver",
        draft: object | None = None,
        feedback: str = "",
        temperature: float | None = None,
    ) -> CandidateAnswer | None:
        self.last_error = ""
        llm = self.load_model()
        if llm is None:
            return None

        try:
            with time_limit(self.config.timeout_s):
                output = llm(
                    build_local_prompt(task, role=role, draft=draft, feedback=feedback),
                    max_tokens=self.config.max_tokens,
                    temperature=self.config.temperature if temperature is None else temperature,
                    stop=list(self.config.stop_sequences),
                )
        except TimeoutError:
            self.last_error = "local_gguf_timeout"
            return None
        except MemoryError:
            self.last_error = "local_gguf_oom"
            return None
        except Exception as exc:  # noqa: BLE001 - local model failures should never kill batch routing
            self.last_error = f"local_gguf_error:{type(exc).__name__}"
            return None

        answer = extract_llama_text(output)
        answer = postprocess_answer(answer, task_type=task.task_type)
        answer = parse_response(answer).answer
        if not answer:
            self.last_error = "local_gguf_empty_output"
            return None
        return CandidateAnswer(
            answer=answer,
            confidence=0.74,
            source="local_gguf" if role == "solver" else f"local_gguf_{role}",
            rationale=f"local GGUF {role} generation",
            metadata={
                "model_path": Path(self.config.model_path).name,
                "model_hash": self.model_hash(),
                "max_tokens": self.config.max_tokens,
                "temperature": self.config.temperature if temperature is None else temperature,
                "stop_sequences": list(self.config.stop_sequences),
                "role": role,
            },
        )

    def load_model(self) -> Any | None:
        if self._llm is not None:
            return self._llm

        self.last_error = ""
        if not self.config.enabled:
            self.last_error = "local_gguf_disabled"
            return None
        if not self.config.model_path:
            self.last_error = "local_gguf_missing_model_path"
            return None
        if not Path(self.config.model_path).exists():
            self.last_error = "local_gguf_model_not_found"
            return None

        try:
            with time_limit(self.config.timeout_s):
                self._llm = self._load_model()
        except TimeoutError:
            self.last_error = "local_gguf_timeout"
            return None
        except MemoryError:
            self.last_error = "local_gguf_oom"
            return None
        except Exception as exc:  # noqa: BLE001 - optional dependency and runtime failures should be graceful
            self.last_error = f"local_gguf_error:{type(exc).__name__}"
            return None

        return self._llm

    def release(self) -> None:
        """Drop the Python reference after a batch; worker-process exit is stronger."""
        self._llm = None

    def model_hash(self) -> str:
        if self._model_hash:
            return self._model_hash
        path = Path(self.config.model_path)
        if not path.is_file():
            return ""
        digest = sha256()
        try:
            with path.open("rb") as handle:
                for block in iter(lambda: handle.read(1024 * 1024), b""):
                    digest.update(block)
        except OSError:
            return ""
        self._model_hash = digest.hexdigest()
        return self._model_hash

    def _load_model(self) -> Any:
        if self._llm is not None:
            return self._llm
        try:
            from llama_cpp import Llama  # type: ignore[import-not-found]
        except Exception as exc:  # noqa: BLE001 - optional dependency
            raise RuntimeError("llama_cpp_missing") from exc
        self._llm = Llama(
            model_path=self.config.model_path,
            n_ctx=self.config.n_ctx,
            n_threads=self.config.threads,
            verbose=False,
        )
        return self._llm


def build_local_prompt(
    task: Task,
    *,
    role: str = "solver",
    draft: object | None = None,
    feedback: str = "",
) -> str:
    task_type = task.task_type or "unknown"
    lines = [
        "You are a strict answer-only engine.",
        "Return only the final answer to the current task.",
        "Do not create new tasks.",
        "Do not include examples.",
        "Do not explain unless the user explicitly asks.",
    ]
    if task_type in {"code_generation", "code_debug", "code_debugging"}:
        lines.append("If the task asks for code, return only code.")
    if task_type in {"formatting", "formatting_json", "structured_ner", "ner"}:
        lines.append("If the task asks for JSON, return only compact valid JSON.")
    if task_type in {"math", "multi_step_word_problem"}:
        lines.append("Return only the number.")
    if task_type in {"sentiment", "logic", "logic_puzzle"}:
        lines.append("Return only one label.")
    if task_type in {"summarization", "summarization_constraints"}:
        lines.append("Obey the requested word/sentence limit exactly.")
    if role == "reviser":
        lines.extend(
            [
                "A previous candidate may violate the task contract.",
                "Return a replacement only when you can correct the concrete issue.",
                f"Previous candidate: {str(draft)[:800]}",
                f"Verifier feedback: {feedback[:800]}",
            ]
        )
    elif role == "critic":
        lines.extend(
            [
                "Inspect the previous candidate against the task and output exactly one verdict.",
                "Output KEEP when no concrete contract or source-grounded defect exists.",
                "Otherwise output REVISE: followed by one concrete defect. Do not rewrite the answer.",
                f"Previous candidate: {str(draft)[:800]}",
            ]
        )
    lines.extend(
        [
            f"Task type: {task_type}",
            f"Task: {task.prompt}",
            "Critic verdict:" if role == "critic" else "Final answer:",
        ]
    )
    return "\n".join(lines)


def extract_llama_text(output: Any) -> str:
    if isinstance(output, dict):
        choices = output.get("choices")
        if isinstance(choices, list) and choices:
            first = choices[0]
            if isinstance(first, dict):
                text = first.get("text") or first.get("message", {}).get("content")
                return str(text or "").strip()
        if "text" in output:
            return str(output["text"]).strip()
    return str(output or "").strip()


class time_limit:
    def __init__(self, seconds: float) -> None:
        self.seconds = max(0.001, seconds)
        self.previous: Any = None

    def __enter__(self) -> None:
        self.previous = signal.getsignal(signal.SIGALRM)
        signal.signal(signal.SIGALRM, self._handle_timeout)
        signal.setitimer(signal.ITIMER_REAL, self.seconds)

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, self.previous)

    @staticmethod
    def _handle_timeout(signum: int, frame: Any) -> None:
        raise TimeoutError("local GGUF generation timed out")
