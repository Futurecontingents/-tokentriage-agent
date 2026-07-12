from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from tokentriage.config import RUN_MODES, Settings
from tokentriage.decision_log import build_route_decision, write_decision_log
from tokentriage.eval.metrics import summarize_results
from tokentriage.eval.reports import (
    build_calibration_report,
    build_failure_pool,
    build_failure_report,
    write_json_report,
)
from tokentriage.io_contract import load_tasks
from tokentriage.route_policy import load_route_policy_file
from tokentriage.router import TokenEfficientRouter


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run local TokenTriage eval")
    parser.add_argument("--input", type=Path, default=Path("examples/tasks.json"))
    parser.add_argument("--mode", choices=RUN_MODES, default="router")
    parser.add_argument(
        "--allow-remote",
        action="store_true",
        help="Require live Fireworks access; fail if configuration is incomplete",
    )
    parser.add_argument(
        "--no-remote", action="store_true", help="Disable Fireworks even if ALLOW_REMOTE=true"
    )
    parser.add_argument(
        "--metrics-output", type=Path, default=None, help="Optional metrics JSON output path"
    )
    parser.add_argument(
        "--decision-log-output",
        type=Path,
        default=None,
        help="Optional JSONL route decision output path",
    )
    parser.add_argument(
        "--failure-report-output",
        type=Path,
        default=None,
        help="Optional failure analysis JSON output path",
    )
    parser.add_argument(
        "--calibration-output",
        type=Path,
        default=None,
        help="Optional calibration JSON output path",
    )
    parser.add_argument(
        "--failure-pool-output",
        type=Path,
        default=None,
        help="Optional evaluator-only candidate/failure research JSON output path",
    )
    parser.add_argument(
        "--route-policy", type=Path, default=None, help="Optional route policy JSON override"
    )
    args = parser.parse_args(argv)

    settings = Settings()
    settings.input_path = args.input
    settings.run_mode = args.mode
    if args.allow_remote or args.mode == "remote_all":
        settings.allow_remote = True
    if args.no_remote:
        settings.allow_remote = False
    if args.mode == "local_only":
        settings.allow_remote = False
    settings.include_debug_metadata = True
    if args.route_policy is not None:
        settings.route_policy = load_route_policy_file(args.route_policy, settings.route_policy)

    tasks = load_tasks(args.input)
    duplicate_ids = sorted(
        {task.id for task in tasks if sum(item.id == task.id for item in tasks) > 1}
    )
    if duplicate_ids:
        print(f"Eval input error: duplicate task IDs: {', '.join(duplicate_ids)}", file=sys.stderr)
        return 2
    remote_requested = args.allow_remote or args.mode == "remote_all"
    if remote_requested and not settings.remote_enabled:
        error = (
            settings.remote_configuration_error
            or "missing FIREWORKS_API_KEY, FIREWORKS_BASE_URL, or ALLOWED_MODELS"
        )
        print(f"Remote eval requested but unavailable: {error}", file=sys.stderr)
        return 2
    print(
        json.dumps(
            {
                "eval_mode": args.mode,
                "accuracy_mode": settings.accuracy_mode,
                "remote_enabled": settings.remote_enabled,
                "remote_requested": remote_requested,
                "selected_model": settings.remote_model_name if settings.remote_enabled else "",
            },
            sort_keys=True,
        ),
        file=sys.stderr,
    )
    router = TokenEfficientRouter(settings)
    results = [router.solve_task(task, mode=args.mode) for task in tasks]
    decisions = [
        build_route_decision(task, result, args.mode)
        for task, result in zip(tasks, results, strict=True)
    ]
    summary = summarize_results(tasks, results, decisions=decisions)
    summary["mode"] = args.mode
    summary["remote_input_tokens_est"] = router.usage.remote_input_tokens_est
    summary["remote_output_tokens_est"] = router.usage.remote_output_tokens_est
    summary["dry_run_remote_unavailable"] = summary["controlled_unavailable_count"]
    summary["fireworks_calls_occurred"] = bool(summary["remote_calls"])
    summary["remote_enabled"] = settings.remote_enabled

    if args.metrics_output is not None:
        write_metrics(args.metrics_output, summary)
    if args.decision_log_output is not None:
        write_decision_log(args.decision_log_output, decisions)
    if args.failure_report_output is not None:
        write_json_report(
            args.failure_report_output, build_failure_report(tasks, results, decisions)
        )
    if args.calibration_output is not None:
        write_json_report(
            args.calibration_output, build_calibration_report(tasks, results, decisions)
        )
    if args.failure_pool_output is not None:
        write_json_report(
            args.failure_pool_output, {"records": build_failure_pool(tasks, results, decisions)}
        )

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def write_metrics(path: Path, summary: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    raise SystemExit(main())
