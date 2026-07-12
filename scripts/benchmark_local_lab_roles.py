from __future__ import annotations

import argparse
import hashlib
import json
import resource
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.models.local_gguf import extract_llama_text, time_limit  # noqa: E402
from tokentriage.response_parser import parse_response  # noqa: E402

TOOLS = "math_solver|logic_solver|ner_extractor|code_runner|summary_checker|retriever|direct"


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark a GGUF as typed local roles")
    parser.add_argument("--model-path", type=Path, required=True)
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--decoding", choices=("prompt", "json_object"), default="prompt")
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--n-ctx", type=int, default=1024)
    parser.add_argument("--max-tokens", type=int, default=192)
    parser.add_argument("--timeout-s", type=float, default=30.0)
    args = parser.parse_args()

    tasks = json.loads(args.tasks.read_text(encoding="utf-8"))
    if not isinstance(tasks, list):
        raise ValueError("role suite must be a JSON list")
    from llama_cpp import Llama

    started = perf_counter()
    load_started = perf_counter()
    with time_limit(args.timeout_s):
        llm = Llama(
            model_path=str(args.model_path),
            n_ctx=args.n_ctx,
            n_threads=args.threads,
            verbose=False,
        )
    load_seconds = perf_counter() - load_started
    rss_after_load = peak_rss_bytes()
    records = [run_one(llm, task, args) for task in tasks]
    payload = {
        "model": {
            "path": str(args.model_path),
            "sha256": sha256_file(args.model_path),
            "weight_bytes": args.model_path.stat().st_size,
            "startup_seconds": round(load_seconds, 4),
            "rss_after_load_bytes": rss_after_load,
            "peak_rss_bytes": peak_rss_bytes(),
            "threads": args.threads,
            "n_ctx": args.n_ctx,
        },
        "suite": str(args.tasks),
        "decoding": args.decoding,
        "summary": summarize(records, perf_counter() - started),
        "records": records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2, sort_keys=True))
    return 0


def run_one(llm: Any, task: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    mode = str(task["mode"])
    messages = [
        {
            "role": "system",
            "content": (
                "You are a typed pipeline component. Return exactly one JSON object and no prose. "
                "Do not solve the final task unless the schema requests a representation."
            ),
        },
        {"role": "user", "content": f"Schema: {schema_for(mode)}\nInput:\n{task['input']}"},
    ]
    kwargs: dict[str, Any] = {
        "messages": messages,
        "temperature": 0.0,
        "top_p": 1.0,
        "seed": 7,
        "max_tokens": args.max_tokens,
    }
    if args.decoding == "json_object":
        kwargs["response_format"] = {"type": "json_object"}
    started = perf_counter()
    raw_text = ""
    parsed: Any = None
    completion_tokens = 0
    error = ""
    try:
        with time_limit(args.timeout_s):
            response = llm.create_chat_completion(**kwargs)
        raw_text = extract_llama_text(response)
        parsed = parse_response(raw_text).answer
        usage = response.get("usage", {}) if isinstance(response, dict) else {}
        completion_tokens = int(usage.get("completion_tokens", 0) or 0)
    except Exception as exc:  # noqa: BLE001 - benchmark records feasibility failures
        error = type(exc).__name__
    correct, reasons = validate_role_output(mode, parsed, task["expected"])
    latency = perf_counter() - started
    return {
        "task_id": task["task_id"],
        "mode": mode,
        "correct": correct,
        "reasons": reasons,
        "parsed": parsed,
        "raw_text": raw_text,
        "error": error,
        "completion_tokens": completion_tokens,
        "latency_seconds": round(latency, 4),
        "tokens_per_second": round(completion_tokens / latency, 3) if completion_tokens else 0.0,
    }


def schema_for(mode: str) -> str:
    if mode == "category_classifier":
        return '{"category":"factual|math|sentiment|summary|ner|code_debugging|logic|code_generation|unknown","confidence":0.0}'
    if mode == "contract_classifier":
        return (
            '{"answer_type":"string|number|boolean|list|object","constraints":{},"confidence":0.0}'
        )
    if mode == "tool_selector":
        return '{"tool":"math|logic|ner|code|summary|retrieval|sentiment|remote","confidence":0.0}'
    if mode == "sentiment_classifier":
        return '{"label":"positive|negative|neutral","confidence":0.0}'
    if mode == "tool_call":
        return (
            '{"tool":"'
            + TOOLS
            + '","arguments":{},"target_contract":{"kind":"numeric|string|json|code|label"}}'
        )
    if mode == "math_formalizer":
        return '{"quantities":[{"value":0,"unit":""}],"relations":[],"target":"","equation":""}'
    if mode == "ner_formalizer":
        return '{"spans":[{"text":"source-exact","type":"person|organization|date|location"}]}'
    if mode == "summary_planner":
        return '{"facts":["source-exact fact"],"must_include":["term"]}'
    raise ValueError(f"unknown role mode: {mode}")


def validate_role_output(
    mode: str, parsed: Any, expected: dict[str, Any]
) -> tuple[bool, list[str]]:
    if not isinstance(parsed, dict):
        return False, ["not_json_object"]
    reasons: list[str] = []
    if mode == "tool_call":
        if parsed.get("tool") != expected["tool"]:
            reasons.append("wrong_tool")
        if not isinstance(parsed.get("arguments"), dict):
            reasons.append("invalid_arguments")
        contract = parsed.get("target_contract")
        if not isinstance(contract, dict) or contract.get("kind") != expected["contract"]:
            reasons.append("wrong_contract")
    elif not contains_expected(parsed, expected):
        reasons.append("semantic_mismatch")
    return not reasons, reasons


def contains_expected(actual: Any, expected: Any) -> bool:
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(
            key in actual and contains_expected(actual[key], value)
            for key, value in expected.items()
        )
    if isinstance(expected, list):
        return isinstance(actual, list) and all(item in actual for item in expected)
    return actual == expected


def summarize(records: list[dict[str, Any]], runtime: float) -> dict[str, Any]:
    modes = sorted({str(record["mode"]) for record in records})
    latencies = sorted(float(record["latency_seconds"]) for record in records)
    return {
        "tasks": len(records),
        "correct": sum(bool(record["correct"]) for record in records),
        "json_objects": sum(isinstance(record["parsed"], dict) for record in records),
        "errors": dict(Counter(str(record["error"] or "none") for record in records)),
        "by_mode": {
            mode: {
                "tasks": sum(record["mode"] == mode for record in records),
                "correct": sum(record["mode"] == mode and record["correct"] for record in records),
            }
            for mode in modes
        },
        "p50_latency_seconds": percentile(latencies, 0.5),
        "p95_latency_seconds": percentile(latencies, 0.95),
        "full_runtime_seconds": round(runtime, 4),
        "peak_rss_bytes": peak_rss_bytes(),
    }


def percentile(values: list[float], quantile: float) -> float | None:
    if not values:
        return None
    return round(values[min(len(values) - 1, int((len(values) - 1) * quantile))], 4)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def peak_rss_bytes() -> int:
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


if __name__ == "__main__":
    raise SystemExit(main())
