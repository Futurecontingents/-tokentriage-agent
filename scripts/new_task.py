from __future__ import annotations

import argparse
from pathlib import Path

TASKS_PATH = Path("docs/TASKS.md")


def main() -> int:
    parser = argparse.ArgumentParser(description="Append a task row to docs/TASKS.md")
    parser.add_argument("id", help="Task id, e.g. TASK-013")
    parser.add_argument("title", help="Task title")
    parser.add_argument("--priority", default="P1")
    parser.add_argument("--owner", default="Codex")
    parser.add_argument("--acceptance", default="Tests/docs updated; behavior verified.")
    args = parser.parse_args()

    row = f"| {args.id} | todo | {args.priority} | {args.owner} | {args.title} | {args.acceptance} |\n"
    text = TASKS_PATH.read_text(encoding="utf-8")
    marker = "## Backlog notes"
    if marker in text:
        text = text.replace(f"\n{marker}", row + f"\n{marker}")
    else:
        text += "\n" + row
    TASKS_PATH.write_text(text, encoding="utf-8")
    print(f"Added {args.id} to {TASKS_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
