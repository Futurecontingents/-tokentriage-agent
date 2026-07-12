#!/usr/bin/env python3
"""Fail closed when public claims drift from the stable evidence registry."""

from __future__ import annotations

import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]
ROOT = PAPER.parent
DATA = PAPER / "data"
RESEARCH = ROOT / "research" / "data"
STABLE_COMMIT = "53c4f850b91378719264cc04c40ee6361cf8a3ea"
STABLE_TAG = "track1-gate-optimized-53c4f85"
STABLE_IMAGE = "futurecontingents/tokentriage-agent:gate-optimized-53c4f85-single-amd64"
STABLE_DIGEST = "sha256:7a90a20b319404c415fe05d7b6ebe52d4131e63cc8bb7d08dbc07ca717dfdb16"


def load(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def fail(message: str) -> None:
    raise AssertionError(message)


def public_text() -> str:
    paths = [ROOT / "README.md", PAPER / "CLAIMS.md", PAPER / "README.md"]
    paths += sorted((PAPER / "sections").glob("*.tex")) + [PAPER / "main.tex"]
    return "\n".join(path.read_text(encoding="utf-8") for path in paths)


def main() -> int:
    for name in ("evidence_registry.csv", "experiment_registry.csv"):
        paper_bytes = (DATA / name).read_bytes()
        research_bytes = (RESEARCH / name).read_bytes()
        if paper_bytes != research_bytes:
            fail(f"paper and research copies differ: {name}")

    experiments = {row["experiment_id"]: row for row in load(RESEARCH / "experiment_registry.csv")}
    allowed_evidence = {
        "OFFICIAL_COMPETITION_RESULT",
        "HISTORICAL_COMPETITION_OBSERVATION",
        "SEALED_LOCAL_EVALUATION",
        "OPENED_SEAL_REGRESSION",
        "DIAGNOSTIC_LOCAL_EVALUATION",
        "SYNTHETIC_STRESS_EVALUATION",
        "CONTAINER_SMOKE",
        "UNIT_TEST_RESULT",
        "MODEL_ACCESS_PROBE",
        "ESTIMATE",
        "UNVERIFIED_HISTORICAL_RECORD",
    }
    for row in experiments.values():
        if None in row:
            fail(f"experiment row has excess fields: {row['experiment_id']}")
        if row["evidence_type"] not in allowed_evidence:
            fail(f"unknown evidence type for {row['experiment_id']}: {row['evidence_type']}")
    stable = experiments.get("E014") or fail("missing stable experiment E014")
    if stable["commit"] != STABLE_COMMIT or stable["promotion_status"] != "PROMOTED_STABLE":
        fail("stable experiment identity or promotion status drifted")
    if (
        stable["completion_caps"] != "universal 220"
        or stable["retry_policy"] != "no repair or retry"
    ):
        fail("stable token/retry policy drifted")
    a61 = experiments.get("E018") or fail("missing A6.1 experiment E018")
    if (
        a61["promotion_status"] != "RESEARCH_ONLY"
        or "COMPETITION_GATE_FAILED" not in a61["competition_status"]
        or "NOT_PRODUCTION" not in a61["competition_status"]
    ):
        fail("A6.1 non-promotion labels drifted")
    if (a61["correct"], a61["task_count"], a61["provider_tokens"], a61["evidence_type"]) != (
        "119",
        "128",
        "24140",
        "OPENED_SEAL_REGRESSION",
    ):
        fail("A6.1 local evidence drifted")

    primary = {row["candidate"]: row for row in load(DATA / "primary_results.csv")}
    expected = {
        "Stable 53c4f85": ("86", "96", "19220", "SEALED_LOCAL_EVALUATION"),
        "A0": ("115", "128", "25798", "SEALED_LOCAL_EVALUATION"),
        "A6": ("119", "128", "23634", "SEALED_LOCAL_EVALUATION"),
        "A6.1": ("119", "128", "24140", "OPENED_SEAL_REGRESSION"),
    }
    # Stable has two rows; select the sealed row explicitly.
    stable_rows = [
        r
        for r in load(DATA / "primary_results.csv")
        if r["candidate"] == "Stable 53c4f85" and r["evidence_type"] == "SEALED_LOCAL_EVALUATION"
    ]
    if len(stable_rows) != 1:
        fail("stable sealed row missing or duplicated")
    primary["Stable 53c4f85"] = stable_rows[0]
    for name, values in expected.items():
        row = primary.get(name) or fail(f"missing primary row: {name}")
        actual = (row["correct"], row["total"], row["total_tokens"], row["evidence_type"])
        if actual != values:
            fail(f"primary table contradiction for {name}: {actual} != {values}")

    text = public_text()
    for required in (
        STABLE_COMMIT,
        STABLE_IMAGE,
        STABLE_DIGEST,
        "A6.1 failed the competition gate",
    ):
        if required not in text:
            fail(f"required claim missing: {required}")

    forbidden = {
        r"A6\.1\s+(is|as)\s+(the\s+)?(current|final|stable)\s+production": "A6.1 described as production",
        r"A6\.1[^\n]{0,80}(passed|cleared)\s+the\s+competition\s+gate": "A6.1 described as gate-passing",
        r"92\.97\%[^\n]{0,80}(official|competition accuracy)": "local 92.97% described as official",
        r"(final|production)\s+(model|route)[^\n]{0,50}Gemma|Gemma[^\n]{0,50}(final|production)\s+(model|route)": "Gemma described as final",
        r"is\s+(a\s+)?fully reproduced official result": "historical observation overclaimed",
    }
    for pattern, message in forbidden.items():
        if re.search(pattern, text, flags=re.IGNORECASE):
            fail(message)

    tag_target = subprocess.check_output(
        ["git", "rev-list", "-n", "1", STABLE_TAG], cwd=ROOT, text=True
    ).strip()
    if tag_target != STABLE_COMMIT:
        fail(f"stable tag moved: {tag_target}")

    expected_figures = {
        "stable_production_architecture",
        "output_safe_lifecycle",
        "project_timeline",
        "accuracy_token_pareto",
        "per_domain_local_results",
        "model_routing_experiments",
        "local_vs_competition_outcome",
        "candidate_promotion_funnel",
        "token_composition",
        "failure_taxonomy",
    }
    missing = [
        stem for stem in expected_figures if not (PAPER / "figures" / f"{stem}.pdf").exists()
    ]
    if missing:
        fail(f"missing generated figures: {sorted(missing)}")

    digest = hashlib.sha256((RESEARCH / "experiment_registry.csv").read_bytes()).hexdigest()
    print(
        f"CLAIMS_VALID experiments={len(experiments)} evidence={len(load(RESEARCH / 'evidence_registry.csv'))} registry_sha256={digest}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, subprocess.CalledProcessError) as exc:
        print(f"CLAIMS_INVALID: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
