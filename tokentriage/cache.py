from __future__ import annotations

import hashlib
import json
from typing import Any

from tokentriage.schemas import CandidateAnswer, Task
from tokentriage.token_accounting import estimate_tokens


class ExactAnswerCache:
    def __init__(self) -> None:
        self._items: dict[str, CandidateAnswer] = {}

    def get(self, task: Task, identity: str = "") -> CandidateAnswer | None:
        return self._items.get(self.key(task, identity))

    def set(self, task: Task, answer: CandidateAnswer, identity: str = "") -> None:
        self._items[self.key(task, identity)] = answer

    @staticmethod
    def key(task: Task, identity: str = "") -> str:
        normalized = {
            "type": task.task_type.strip().lower(),
            "prompt": " ".join(task.prompt.strip().lower().split()),
            "identity": identity,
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
