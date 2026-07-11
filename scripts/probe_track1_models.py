from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from time import perf_counter
from typing import Any

from tokentriage.config import Settings
from tokentriage.providers.fireworks import FireworksProvider, RemoteFailure

DOCUMENTED_MODELS: tuple[str, ...] = (
    "minimax-m3",
    "kimi-k2p7-code",
    "gemma-4-31b-it",
    "gemma-4-26b-a4b-it",
    "gemma-4-31b-it-nvfp4",
)
FULL_PREFIX = "accounts/fireworks/models/"


@dataclass(frozen=True, slots=True)
class ProbeRecord:
    documented_model: str
    tested_id: str
    id_form: str
    listed_by_endpoint: bool
    attempted: bool
    chat_success: bool
    structured_output_success: bool | None
    status_code: int | None
    error_category: str
    error_message: str
    latency_ms: float | None
    finish_reason: str
    response_schema: tuple[str, ...]
    usage_schema: tuple[str, ...]
    reasoning_content_present: bool


def _probe_one(model: str, settings: Settings, listed: bool) -> ProbeRecord:
    settings.allowed_models = (model,)
    settings.fireworks_model = model
    settings.model_registry_path = None
    provider = FireworksProvider(settings)
    started = perf_counter()
    try:
        _, usage, diagnostics = provider.chat_completion(
            model=model,
            messages=[{"role": "user", "content": "Return only: ok"}],
            max_tokens=16,
            response_format=False,
            reasoning_effort="none",
            use_compatibility_mapping=False,
        )
        structured_success = False
        try:
            provider.chat_completion(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": 'Return only JSON matching: {"answer":"ok"}',
                    }
                ],
                max_tokens=32,
                response_format=True,
                reasoning_effort="none",
                use_compatibility_mapping=False,
            )
            structured_success = True
        except RemoteFailure:
            structured_success = False
        response_shape = diagnostics.get("raw_response_shape", ())
        return ProbeRecord(
            documented_model=model.removeprefix(FULL_PREFIX),
            tested_id=model,
            id_form="full" if model.startswith(FULL_PREFIX) else "short",
            listed_by_endpoint=listed,
            attempted=True,
            chat_success=True,
            structured_output_success=structured_success,
            status_code=diagnostics.get("http_status"),
            error_category="",
            error_message="",
            latency_ms=round((perf_counter() - started) * 1000, 3),
            finish_reason=str(diagnostics.get("finish_reason", "")),
            response_schema=tuple(str(item) for item in response_shape),
            usage_schema=tuple(sorted(str(key) for key in usage)),
            reasoning_content_present=bool(diagnostics.get("reasoning_content_present")),
        )
    except RemoteFailure as exc:
        return ProbeRecord(
            documented_model=model.removeprefix(FULL_PREFIX),
            tested_id=model,
            id_form="full" if model.startswith(FULL_PREFIX) else "short",
            listed_by_endpoint=listed,
            attempted=True,
            chat_success=False,
            structured_output_success=None,
            status_code=exc.status_code,
            error_category=exc.category,
            error_message=exc.message,
            latency_ms=round((perf_counter() - started) * 1000, 3),
            finish_reason="",
            response_schema=(),
            usage_schema=(),
            reasoning_content_present=False,
        )


def probe_models(output: Path) -> list[ProbeRecord]:
    settings = Settings()
    settings.allowed_models = DOCUMENTED_MODELS
    settings.fireworks_model = ""
    settings.model_registry_path = None
    endpoint_rows: list[dict[str, Any]] = []
    list_error = ""
    try:
        endpoint_rows = FireworksProvider(settings).list_models()
    except RemoteFailure as exc:
        list_error = f"{exc.category}: {exc.message}"
    listed_ids = {str(row.get("id", "")) for row in endpoint_rows}

    records: list[ProbeRecord] = []
    for short_id in DOCUMENTED_MODELS:
        short_record = _probe_one(short_id, settings, short_id in listed_ids)
        records.append(short_record)
        full_id = FULL_PREFIX + short_id
        if full_id in listed_ids or not short_record.chat_success:
            records.append(_probe_one(full_id, settings, full_id in listed_ids))
        else:
            records.append(
                ProbeRecord(
                    documented_model=short_id,
                    tested_id=full_id,
                    id_form="full",
                    listed_by_endpoint=False,
                    attempted=False,
                    chat_success=False,
                    structured_output_success=None,
                    status_code=None,
                    error_category="not_needed",
                    error_message="short ID succeeded and full ID was not endpoint-listed",
                    latency_ms=None,
                    finish_reason="",
                    response_schema=(),
                    usage_schema=(),
                    reasoning_content_present=False,
                )
            )

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        handle.write(
            json.dumps(
                {
                    "record_type": "endpoint_inventory",
                    "listed_ids": sorted(listed_ids),
                    "list_error": list_error,
                },
                sort_keys=True,
            )
            + "\n"
        )
        for record in records:
            handle.write(json.dumps(asdict(record), sort_keys=True) + "\n")
    return records


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    records = probe_models(args.output)
    summary = {
        "attempted": sum(record.attempted for record in records),
        "chat_success": sum(record.chat_success for record in records),
        "structured_success": sum(record.structured_output_success is True for record in records),
        "output": str(args.output),
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
