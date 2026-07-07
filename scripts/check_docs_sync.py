from __future__ import annotations

from pathlib import Path

REQUIRED = [
    "README.md",
    "AGENTS.md",
    "CHANGELOG.md",
    "docs/PROJECT_BRIEF.md",
    "docs/ARCHITECTURE.md",
    "docs/TASKS.md",
    "docs/DECISIONS.md",
    "docs/EVAL_REPORT.md",
    "docs/AI_FIRST_WORKFLOW.md",
]


def main() -> int:
    missing = [path for path in REQUIRED if not Path(path).exists()]
    if missing:
        print("Missing required docs:")
        for path in missing:
            print(f"- {path}")
        return 1
    print("Required docs are present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
