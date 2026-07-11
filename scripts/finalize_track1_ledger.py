from __future__ import annotations

import json
from pathlib import Path
from typing import Any

LEDGER = Path("output/track1_rebuild/experiment_ledger.jsonl")


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def entry(
    experiment_id: str,
    candidate: str,
    dataset: str,
    models: list[str],
    result: dict[str, Any],
    *,
    prompt: str,
    call_budget: int,
    wrong_to_correct: int | None,
    correct_to_wrong: int | None,
    decision: str,
) -> dict[str, Any]:
    return {
        "experiment_id": experiment_id,
        "hypothesis": "measured architecture can exceed the best single-model control",
        "candidate": candidate,
        "dataset": dataset,
        "models": models,
        "prompt": prompt,
        "temperature": 0,
        "reasoning": "none",
        "call_budget": call_budget,
        "promotion_rule": "accuracy match or gain, no material regression, runtime compliant",
        "result": result,
        "wrong_to_correct": wrong_to_correct,
        "correct_to_wrong": correct_to_wrong,
        "decision": decision,
    }


def main() -> int:
    existing = LEDGER.read_text(encoding="utf-8").splitlines() if LEDGER.exists() else []
    seen = {
        str(row.get("experiment_id"))
        for line in existing
        if isinstance((row := json.loads(line)), dict) and row.get("experiment_id")
    }
    architecture = load(Path("output/track1_rebuild/architecture_tournament.json"))
    sealed = load(Path("output/track1_rebuild/sealed/grades.json"))
    repairs = {
        "self": load(Path("output/track1_rebuild/repairs/kimi-self-repair.json")),
        "cross": load(Path("output/track1_rebuild/repairs/minimax-cross-repair.json")),
    }
    rows: list[dict[str, Any]] = []
    for name, details in architecture["architectures"].items():
        rows.append(
            entry(
                f"architecture:{name}",
                name,
                "corrected validation+OOD+contracts",
                ["minimax-m3", "kimi-k2p7-code"],
                {key: details[key] for key in ("correct", "total", "strict_accuracy")},
                prompt="frozen P0/P3",
                call_budget=508,
                wrong_to_correct=details["wrong_to_correct"],
                correct_to_wrong=details["correct_to_wrong"],
                decision="promote" if details["correct"] == 253 else "measured_or_rejected",
            )
        )
    for mode, details in repairs.items():
        rows.append(
            entry(
                f"repair:{mode}",
                details["candidate"],
                "corrected contracts",
                [details["model"]],
                {key: details[key] for key in ("triggers", "repair_correct", "provider_tokens", "errors")},
                prompt="objective literal repair",
                call_budget=24,
                wrong_to_correct=details["wrong_to_correct"],
                correct_to_wrong=details["correct_to_wrong"],
                decision="reject_dominated_by_deterministic_proof",
            )
        )
    for name, details in sealed["finalists"].items():
        rows.append(
            entry(
                f"sealed:{name}",
                name,
                "fresh sealed 136",
                ["minimax-m3", "kimi-k2p7-code"],
                {key: details[key] for key in ("correct", "total", "strict_accuracy")},
                prompt="frozen finalist manifest",
                call_budget=272,
                wrong_to_correct=details["wrong_to_correct"],
                correct_to_wrong=details["correct_to_wrong"],
                decision="winner" if name == "B" else "not_selected",
            )
        )
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a", encoding="utf-8") as handle:
        for row in rows:
            if row["experiment_id"] in seen:
                continue
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    print(json.dumps({"appended": sum(row["experiment_id"] not in seen for row in rows)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
