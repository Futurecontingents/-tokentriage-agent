from __future__ import annotations

import hashlib
import json
from typing import Any

from tokentriage.schemas import CandidateAnswer, Task


class ExactAnswerCache:
    def __init__(self) -> None:
        self._items: dict[str, CandidateAnswer] = {}

    def get(self, task: Task) -> CandidateAnswer | None:
        return self._items.get(self.key(task))

    def set(self, task: Task, answer: CandidateAnswer) -> None:
        self._items[self.key(task)] = answer

    @staticmethod
    def key(task: Task) -> str:
        normalized = {
            "type": task.task_type.strip().lower(),
            "prompt": " ".join(task.prompt.strip().lower().split()),
        }
        raw = json.dumps(normalized, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def __len__(self) -> int:
        return len(self._items)


class TokenUsageTracker:
    def __init__(self) -> None:
        self.remote_calls = 0
        self.remote_input_tokens_est = 0
        self.remote_output_tokens_est = 0

    def record_remote_call(self, prompt: str, answer: Any) -> None:
        self.remote_calls += 1
        self.remote_input_tokens_est += estimate_tokens(prompt)
        self.remote_output_tokens_est += estimate_tokens(str(answer))


def estimate_tokens(text: str) -> int:
    # Cheap approximation: English text is often ~4 chars/token; keep minimum 1.
    return max(1, int(len(text) / 4))
