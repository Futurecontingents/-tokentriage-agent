from __future__ import annotations

import argparse
import hashlib
import json
import resource
import sys
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tokentriage.models.local_gguf import LocalGGUFConfig, LocalGGUFSolver, extract_llama_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Direct local GGUF backend reality check")
    parser.add_argument("--model-path", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("output/local_backend_reality.json"))
    parser.add_argument("--prompt", default="What is 2 + 2? Return only the number.")
    parser.add_argument("--max-tokens", type=int, default=16)
    parser.add_argument("--n-ctx", type=int, default=512)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--timeout-s", type=float, default=60.0)
    args = parser.parse_args(argv)

    record: dict[str, Any] = {
        "model_path": str(args.model_path),
        "model_exists": args.model_path.exists(),
        "model_size_bytes": args.model_path.stat().st_size if args.model_path.exists() else 0,
        "model_sha256": sha256_file(args.model_path) if args.model_path.exists() else "",
        "rss_before_load": rss_bytes(),
        "load_attempted": True,
        "load_succeeded": False,
        "load_latency_seconds": None,
        "rss_after_load": None,
        "prompt_tokens_estimated": len(args.prompt.split()),
        "completion_tokens": None,
        "generation_latency_seconds": None,
        "raw_completion": "",
        "finish_reason": "",
        "exception_class": "",
        "llama_cpp_version": llama_version(),
    }
    config = LocalGGUFConfig(
        True, str(args.model_path), args.n_ctx, args.threads, args.max_tokens, args.timeout_s
    )
    solver = LocalGGUFSolver(config)
    started = perf_counter()
    backend = solver.load_model()
    record["load_latency_seconds"] = round(perf_counter() - started, 4)
    record["load_succeeded"] = backend is not None
    record["rss_after_load"] = rss_bytes()
    if backend is None:
        record["exception_class"] = solver.last_error
        write_record(args.output, record)
        print(json.dumps(record, indent=2, sort_keys=True))
        return 2
    try:
        started = perf_counter()
        output = backend(args.prompt, max_tokens=args.max_tokens, temperature=0)
        record["generation_latency_seconds"] = round(perf_counter() - started, 4)
        record["raw_completion"] = extract_llama_text(output)
        if isinstance(output, dict):
            usage = output.get("usage", {})
            record["completion_tokens"] = usage.get("completion_tokens") or usage.get(
                "tokens_predicted"
            )
            choices = output.get("choices", [])
            if choices and isinstance(choices[0], dict):
                record["finish_reason"] = choices[0].get("finish_reason", "")
    except Exception as exc:  # noqa: BLE001 - this script documents backend failures
        record["exception_class"] = type(exc).__name__
    write_record(args.output, record)
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0 if not record["exception_class"] else 2


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def rss_bytes() -> int:
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def llama_version() -> str:
    try:
        import llama_cpp

        return str(getattr(llama_cpp, "__version__", "unknown"))
    except Exception as exc:  # noqa: BLE001 - report optional dependency state
        return f"unavailable:{type(exc).__name__}"


def write_record(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    raise SystemExit(main())
