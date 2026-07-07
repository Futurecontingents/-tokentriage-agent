from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tokentriage.config import RUN_MODES, Settings
from tokentriage.io_contract import IOContractError, load_tasks, write_results
from tokentriage.route_policy import load_route_policy_file
from tokentriage.router import TokenEfficientRouter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="TokenTriage hybrid token-efficient routing agent")
    parser.add_argument("--input", type=Path, default=None, help="Input tasks JSON path")
    parser.add_argument("--output", type=Path, default=None, help="Output results JSON path")
    parser.add_argument("--debug", action="store_true", help="Include route metadata in output")
    parser.add_argument("--mode", choices=RUN_MODES, default=None, help="Routing mode")
    parser.add_argument("--route-policy", type=Path, default=None, help="Optional route policy JSON override")
    parser.add_argument("--no-remote", action="store_true", help="Disable Fireworks fallback")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    settings = Settings()
    if args.input is not None:
        settings.input_path = args.input
    if args.output is not None:
        settings.output_path = args.output
    if args.debug:
        settings.include_debug_metadata = True
    if args.mode is not None:
        settings.run_mode = args.mode
    if args.no_remote:
        settings.allow_remote = False
        if args.mode is None:
            settings.run_mode = "local_only"
    if args.route_policy is not None:
        settings.route_policy = load_route_policy_file(args.route_policy, settings.route_policy)

    try:
        tasks = load_tasks(settings.input_path)
    except IOContractError as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2

    router = TokenEfficientRouter(settings)
    results = [router.solve_task(task, mode=settings.run_mode) for task in tasks]
    write_results(settings.output_path, results, include_debug=settings.include_debug_metadata)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
