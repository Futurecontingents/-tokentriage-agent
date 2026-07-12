from __future__ import annotations

import argparse
import sys
from pathlib import Path
from time import monotonic

from tokentriage.config import RUN_MODES, Settings
from tokentriage.io_contract import IOContractError, load_tasks
from tokentriage.route_policy import load_route_policy_file
from tokentriage.runtime import run_tasks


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
    started = monotonic()
    try:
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
            settings.route_policy = load_route_policy_file(
                args.route_policy, settings.route_policy
            )

        tasks = load_tasks(
            settings.input_path,
            allow_legacy_wrappers=False,
            require_task_id=True,
        )
        run_tasks(tasks, settings, started_at=started)
    except IOContractError as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Output error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 3
    except Exception as exc:  # noqa: BLE001 - final production safety boundary
        print(f"Runtime error: {type(exc).__name__}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
