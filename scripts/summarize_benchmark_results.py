from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

HEADERS = (
    "file",
    "strategy",
    "model",
    "total_accuracy",
    "accuracy_by_category",
    "avg_latency",
    "p95_latency",
    "timeout_rate",
    "valid_output_rate",
    "estimated_max_tasks_in_10_minutes",
    "recommendation",
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize local benchmark output JSON files")
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args(argv)

    rows = [summarize_file(path) for path in args.files]
    print(render_table(rows))
    return 0


def summarize_file(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    aggregate = dict(payload.get("aggregate", payload))
    strategy = payload.get("strategy") or aggregate.get("strategy") or ""
    model = payload.get("model_path") or payload.get("model") or aggregate.get("model") or ""
    return {
        "file": path.name,
        "strategy": strategy,
        "model": model,
        "total_accuracy": float(aggregate.get("total_accuracy", 0.0)),
        "accuracy_by_category": format_accuracy_by_category(
            aggregate.get("accuracy_by_category", {})
        ),
        "avg_latency": float(aggregate.get("avg_latency", 0.0)),
        "p95_latency": float(aggregate.get("p95_latency", 0.0)),
        "timeout_rate": float(aggregate.get("timeout_rate", 0.0)),
        "valid_output_rate": float(aggregate.get("valid_output_rate", 0.0)),
        "estimated_max_tasks_in_10_minutes": int(
            aggregate.get("estimated_max_tasks_in_10_minutes", 0)
        ),
        "recommendation": aggregate.get("recommendation", ""),
    }


def format_accuracy_by_category(value: Any) -> str:
    if not isinstance(value, dict) or not value:
        return ""
    parts: list[str] = []
    for category in sorted(value):
        stats = value.get(category, {})
        if not isinstance(stats, dict):
            continue
        accuracy = float(stats.get("accuracy", 0.0))
        parts.append(f"{category}={accuracy:.2f}")
    return "; ".join(parts)


def render_table(rows: list[dict[str, Any]]) -> str:
    widths = {header: len(header) for header in HEADERS}
    for row in rows:
        for header in HEADERS:
            widths[header] = max(widths[header], len(str(row.get(header, ""))))

    lines = [format_row({header: header for header in HEADERS}, widths)]
    lines.append(format_separator(widths))
    for row in rows:
        lines.append(format_row(row, widths))
    return "\n".join(lines)


def format_row(row: dict[str, Any], widths: dict[str, int]) -> str:
    return " | ".join(str(row.get(header, "")).ljust(widths[header]) for header in HEADERS)


def format_separator(widths: dict[str, int]) -> str:
    return "-+-".join("-" * widths[header] for header in HEADERS)


if __name__ == "__main__":
    raise SystemExit(main())
