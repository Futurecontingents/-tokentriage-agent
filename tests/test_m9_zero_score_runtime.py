from __future__ import annotations

import json

import pytest

from tokentriage.config import Settings
from tokentriage.io_contract import write_results
from tokentriage.providers.fireworks import FireworksProvider
from tokentriage.runtime import run_tasks
from tokentriage.schemas import Result, Task

PRIMARY_MODEL = "runtime/models/reasoning-pro"
GENERAL_MODEL = "runtime/models/general-large"


class FakeResponse:
    status_code = 200
    headers: dict[str, str] = {}

    def __init__(self, content: object, finish_reason: str = "stop") -> None:
        self.content = content
        self.finish_reason = finish_reason

    def json(self) -> dict[str, object]:
        return {
            "choices": [
                {"message": {"content": self.content}, "finish_reason": self.finish_reason}
            ],
            "usage": {"total_tokens": 7},
        }


def _settings(output_path, diagnostics_path) -> Settings:
    settings = Settings()
    settings.output_path = output_path
    settings.diagnostics_path = diagnostics_path
    settings.allow_remote = True
    settings.accuracy_mode = True
    settings.fireworks_api_key = "test-key"
    settings.fireworks_base_url = "https://fireworks.test/v1"
    settings.max_remote_attempts = 1
    settings.global_deadline_s = 570
    settings.finalization_reserve_s = 30
    return settings


@pytest.mark.parametrize(
    "raw_allowlist",
    [
        PRIMARY_MODEL,
        f"{PRIMARY_MODEL},{GENERAL_MODEL}",
        f"{PRIMARY_MODEL} {GENERAL_MODEL}",
        f'["{PRIMARY_MODEL}", "{GENERAL_MODEL}"]',
        f"['{PRIMARY_MODEL}', '{GENERAL_MODEL}']",
        f"\n{PRIMARY_MODEL}\n{GENERAL_MODEL}\n",
    ],
)
def test_m9_remote_canary_replaces_pending_row_and_preserves_task_id(
    tmp_path, monkeypatch, raw_allowlist
):
    calls: list[dict[str, object]] = []

    def fake_post(url, headers, json, timeout):
        calls.append({"url": url, "payload": json, "timeout": timeout})
        return FakeResponse("canary-response")

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    output = tmp_path / "results.json"
    diagnostics = tmp_path / "diagnostics.json"
    settings = _settings(output, diagnostics)
    from tokentriage.config import parse_allowed_models

    settings.allowed_models = parse_allowed_models(raw_allowlist)
    task = Task("Case Sensitive / 001", "Name the first month after January.")

    results = run_tasks([task], settings)

    assert len(calls) == 1
    assert calls[0]["payload"]["model"] == PRIMARY_MODEL
    assert calls[0]["payload"]["messages"][-1]["content"].endswith(task.prompt)
    assert results[0].route == "remote_a2"
    assert results[0].metadata["runtime_state"] == "REMOTE_FINAL"
    assert json.loads(output.read_text(encoding="utf-8")) == [
        {"task_id": "Case Sensitive / 001", "answer": "canary-response"}
    ]
    aggregate = json.loads(diagnostics.read_text(encoding="utf-8"))
    assert aggregate["verified_intersection_count"] >= 1
    assert aggregate["calls_attempted_by_model"] == {PRIMARY_MODEL: 1}
    assert aggregate["calls_completed_by_model"] == {PRIMARY_MODEL: 1}


@pytest.mark.parametrize(
    "content, expected",
    [
        ('{"answer": 4}', 4),
        ('{"answer": true}', True),
        ('{"answer": null}', None),
        ('{"answer": ["x", {"nested": []}]}', ["x", {"nested": []}]),
        ('{"answer": {"a.b": {"nested": true}}}', {"a.b": {"nested": True}}),
    ],
)
def test_m9_provider_response_parsing_keeps_json_answer_types(
    monkeypatch, tmp_path, content, expected
):
    def fake_post(*args, **kwargs):
        return FakeResponse(content)

    monkeypatch.setattr("tokentriage.providers.fireworks.requests.post", fake_post)
    output = tmp_path / "results.json"
    settings = _settings(output, tmp_path / "diagnostics.json")
    settings.allowed_models = (PRIMARY_MODEL,)

    answer = FireworksProvider(settings).solve(Task("typed", "Return a JSON answer.")).answer
    write_results(output, [Result("typed", answer, "remote_fireworks", 1.0)])

    assert json.loads(output.read_text(encoding="utf-8"))[0]["answer"] == (
        expected
        if isinstance(expected, str)
        else json.dumps(expected, ensure_ascii=False, separators=(",", ":"))
    )
