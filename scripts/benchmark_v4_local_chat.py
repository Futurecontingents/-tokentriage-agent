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

# ruff: noqa: E402

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.benchmark_model_strategies import load_benchmark_tasks, task_category, task_validator
from tokentriage.answer_contract import infer_answer_contract
from tokentriage.benchmark_validators import validate_answer as validate_benchmark_answer
from tokentriage.features import normalize_type
from tokentriage.models.local_gguf import extract_llama_text, time_limit
from tokentriage.response_parser import parse_response
from tokentriage.schemas import Task
from tokentriage.validators import validate_answer as validate_contract_answer


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Direct V4 GGUF chat-template benchmark")
    parser.add_argument("--model-path", type=Path, required=True)
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--n-ctx", type=int, default=2048)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--timeout-s", type=float, default=45.0)
    parser.add_argument("--max-tokens", type=int, default=512)
    args = parser.parse_args(argv)

    tasks = load_benchmark_tasks(args.tasks)
    if args.limit is not None:
        tasks = tasks[: max(0, args.limit)]
    payload = benchmark(
        model_path=args.model_path,
        tasks=tasks,
        n_ctx=args.n_ctx,
        threads=args.threads,
        timeout_s=args.timeout_s,
        default_max_tokens=args.max_tokens,
        output_path=args.output,
    )
    write_json(args.output, payload)
    print(json.dumps(payload["aggregate"], indent=2, sort_keys=True), flush=True)
    return 0 if payload["model"]["load_succeeded"] else 2


def benchmark(
    *,
    model_path: Path,
    tasks: list[dict[str, Any]],
    n_ctx: int,
    threads: int,
    timeout_s: float,
    default_max_tokens: int,
    output_path: Path | None = None,
) -> dict[str, Any]:
    model: dict[str, Any] = {
        "path": str(model_path),
        "size_bytes": model_path.stat().st_size if model_path.exists() else 0,
        "sha256": sha256_file(model_path) if model_path.exists() else "",
        "rss_before_load": rss_bytes(),
        "load_succeeded": False,
        "load_latency_seconds": None,
        "rss_after_load": None,
        "chat_template": "gguf_auto",
        "error": "",
    }
    records: list[dict[str, Any]] = []
    llm: Any | None = None
    try:
        from llama_cpp import Llama

        started = perf_counter()
        with time_limit(timeout_s):
            llm = Llama(model_path=str(model_path), n_ctx=n_ctx, n_threads=threads, verbose=False)
        model["load_succeeded"] = True
        model["load_latency_seconds"] = round(perf_counter() - started, 4)
        model["rss_after_load"] = rss_bytes()
    except Exception as exc:  # noqa: BLE001 - benchmark records backend feasibility
        model["error"] = type(exc).__name__
        return {
            "model": model,
            "tasks": records,
            "aggregate": aggregate(records),
            "interrupted": False,
        }

    try:
        for raw in tasks:
            record = run_task(llm, raw, timeout_s, default_max_tokens)
            records.append(record)
            if output_path is not None:
                write_json(
                    output_path,
                    {
                        "model": model,
                        "tasks": records,
                        "aggregate": aggregate(records),
                        "interrupted": False,
                    },
                )
    except KeyboardInterrupt:
        if output_path is not None:
            write_json(
                output_path,
                {
                    "model": model,
                    "tasks": records,
                    "aggregate": aggregate(records),
                    "interrupted": True,
                },
            )
        return {
            "model": model,
            "tasks": records,
            "aggregate": aggregate(records),
            "interrupted": True,
        }
    return {"model": model, "tasks": records, "aggregate": aggregate(records), "interrupted": False}


def run_task(
    llm: Any, raw: dict[str, Any], timeout_s: float, default_max_tokens: int
) -> dict[str, Any]:
    category = task_category(raw)
    task = Task(
        id=str(raw["task_id"]),
        prompt=str(raw["prompt"]),
        task_type=normalize_type(category),
        raw=raw,
    )
    contract = infer_answer_contract(task)
    max_tokens = max_tokens_for(task.task_type, default_max_tokens)
    record: dict[str, Any] = {
        "task_id": task.id,
        "category": category,
        "max_tokens": max_tokens,
        "answer_contract": contract.kind,
        "chat_template": "gguf_auto",
    }
    messages = [
        {
            "role": "system",
            "content": "Solve carefully. Return only the requested final answer, with no explanation or Markdown.",
        },
        {
            "role": "user",
            "content": f"Expected output: {contract.describe()}.\nTask:\n{task.prompt}",
        },
    ]
    started = perf_counter()
    try:
        with time_limit(timeout_s):
            response = llm.create_chat_completion(
                messages=messages, temperature=0, max_tokens=max_tokens
            )
        latency = perf_counter() - started
        choice = response["choices"][0]
        message = choice.get("message", {}) if isinstance(choice, dict) else {}
        content = str(message.get("content", "") or "")
        if not content:
            content = extract_llama_text(response)
        parsed = parse_response(content)
        strict = validate_benchmark_answer(parsed.answer, task_validator(raw))
        contract_result = validate_contract_answer(task, parsed.answer, contract)
        usage = response.get("usage", {}) if isinstance(response, dict) else {}
        prompt_tokens = int(usage.get("prompt_tokens", 0) or 0)
        completion_tokens = int(usage.get("completion_tokens", 0) or 0)
        record.update(
            {
                "answer": parsed.answer,
                "strict_correct": strict.passed,
                "contract_valid": contract_result.is_valid,
                "nonempty": parsed.answer is not None
                and (not isinstance(parsed.answer, str) or bool(parsed.answer.strip())),
                "parse_method": parsed.parse_method,
                "parse_error": parsed.parse_error,
                "finish_reason": choice.get("finish_reason", "")
                if isinstance(choice, dict)
                else "",
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "tokens_per_second": round(completion_tokens / latency, 3)
                if latency and completion_tokens
                else None,
                "latency_seconds": round(latency, 4),
                "error": "",
            }
        )
    except TimeoutError:
        record.update(failure("timeout"))
    except Exception as exc:  # noqa: BLE001 - one task should not erase a direct benchmark
        record.update(failure(type(exc).__name__))
    return record


def max_tokens_for(task_type: str, default: int) -> int:
    if task_type in {"code_debug", "code_generation"}:
        return max(default, 768)
    if task_type in {"logic", "unknown", "summarization"}:
        return max(default, 512)
    return default


def failure(error: str) -> dict[str, Any]:
    return {
        "answer": "",
        "strict_correct": False,
        "contract_valid": False,
        "nonempty": False,
        "parse_method": "",
        "parse_error": "",
        "finish_reason": "",
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "tokens_per_second": None,
        "latency_seconds": None,
        "error": error,
    }


def aggregate(records: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(records)
    categories: dict[str, dict[str, int]] = {}
    for record in records:
        bucket = categories.setdefault(
            str(record.get("category", "unknown")), {"total": 0, "strict": 0, "contract_valid": 0}
        )
        bucket["total"] += 1
        bucket["strict"] += int(bool(record.get("strict_correct")))
        bucket["contract_valid"] += int(bool(record.get("contract_valid")))
    return {
        "total": total,
        "strict_correct": sum(bool(record.get("strict_correct")) for record in records),
        "contract_valid": sum(bool(record.get("contract_valid")) for record in records),
        "nonempty": sum(bool(record.get("nonempty")) for record in records),
        "truncated": sum(
            str(record.get("finish_reason", "")).lower() in {"length", "max_tokens"}
            for record in records
        ),
        "parser_failures": sum(bool(record.get("parse_error")) for record in records),
        "timeouts": sum(record.get("error") == "timeout" for record in records),
        "errors": dict(Counter(str(record.get("error", "") or "none") for record in records)),
        "per_category": categories,
    }


def rss_bytes() -> int:
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    raise SystemExit(main())
