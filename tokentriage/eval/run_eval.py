from __future__ import annotations

import argparse
import json
from pathlib import Path

from tokentriage.config import RUN_MODES, Settings
from tokentriage.decision_log import build_route_decision, write_decision_log
from tokentriage.eval.metrics import summarize_results
from tokentriage.eval.reports import build_calibration_report, build_failure_report, write_json_report
from tokentriage.io_contract import load_tasks
from tokentriage.route_policy import load_route_policy_file
from tokentriage.router import TokenEfficientRouter


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run local TokenTriage eval")
    parser.add_argument("--input", type=Path, default=Path("examples/tasks.json"))
    parser.add_argument("--mode", choices=RUN_MODES, default="router")
    parser.add_argument("--allow-remote", action="store_true", help="Allow live remote fallback during eval")
    parser.add_argument("--metrics-output", type=Path, default=None, help="Optional metrics JSON output path")
    parser.add_argument("--decision-log-output", type=Path, default=None, help="Optional JSONL route decision output path")
    parser.add_argument("--failure-report-output", type=Path, default=None, help="Optional failure analysis JSON output path")
    parser.add_argument("--calibration-output", type=Path, default=None, help="Optional calibration JSON output path")
    parser.add_argument("--route-policy", type=Path, default=None, help="Optional route policy JSON override")
    args = parser.parse_args(argv)

    settings = Settings()
    settings.input_path = args.input
    settings.run_mode = args.mode
    settings.allow_remote = args.allow_remote or args.mode == "remote_all"
    if args.mode == "local_only":
        settings.allow_remote = False
    settings.include_debug_metadata = True
    if args.route_policy is not None:
        settings.route_policy = load_route_policy_file(args.route_policy, settings.route_policy)

    tasks = load_tasks(args.input)
    router = TokenEfficientRouter(settings)
    results = [router.solve_task(task, mode=args.mode) for task in tasks]
    decisions = [build_route_decision(task, result, args.mode) for task, result in zip(tasks, results, strict=True)]
    summary = summarize_results(tasks, results, decisions=decisions)
    summary["mode"] = args.mode
    summary["remote_input_tokens_est"] = router.usage.remote_input_tokens_est
    summary["remote_output_tokens_est"] = router.usage.remote_output_tokens_est
    summary["dry_run_remote_unavailable"] = summary["controlled_unavailable_count"]

    if args.metrics_output is not None:
        write_metrics(args.metrics_output, summary)
    if args.decision_log_output is not None:
        write_decision_log(args.decision_log_output, decisions)
    if args.failure_report_output is not None:
        write_json_report(args.failure_report_output, build_failure_report(tasks, results, decisions))
    if args.calibration_output is not None:
        write_json_report(args.calibration_output, build_calibration_report(tasks, results, decisions))

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def write_metrics(path: Path, summary: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    raise SystemExit(main())
