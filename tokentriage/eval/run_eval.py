from __future__ import annotations

import argparse
import json
from pathlib import Path

from tokentriage.config import Settings
from tokentriage.eval.metrics import summarize_results
from tokentriage.io_contract import load_tasks
from tokentriage.router import TokenEfficientRouter


def main() -> int:
    parser = argparse.ArgumentParser(description="Run local TokenTriage eval")
    parser.add_argument("--input", type=Path, default=Path("examples/tasks.json"))
    parser.add_argument("--allow-remote", action="store_true", help="Allow live remote fallback during eval")
    args = parser.parse_args()

    settings = Settings()
    settings.input_path = args.input
    settings.allow_remote = args.allow_remote
    settings.include_debug_metadata = True

    tasks = load_tasks(args.input)
    router = TokenEfficientRouter(settings)
    results = [router.solve_task(task) for task in tasks]
    summary = summarize_results(tasks, results)
    summary["remote_input_tokens_est"] = router.usage.remote_input_tokens_est
    summary["remote_output_tokens_est"] = router.usage.remote_output_tokens_est

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
