#!/usr/bin/env python3
"""Generate the paper's LaTeX tables from canonical CSV data."""

from __future__ import annotations

import csv
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]
DATA = PAPER / "data"
TABLES = PAPER / "tables"


def read_csv(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def esc(value: object) -> str:
    text = str(value)
    for old, new in (
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("_", r"\_"),
        ("#", r"\#"),
    ):
        text = text.replace(old, new)
    return text


def write_table(
    filename: str,
    columns: str,
    header: list[str],
    rows: list[list[object]],
    caption: str,
    label: str,
    *,
    width: str = r"\columnwidth",
    footnote: str = "",
) -> None:
    environment = "table*" if width == r"\textwidth" else "table"
    body = [
        rf"\begin{{{environment}}}[t]",
        r"\centering",
        r"\small",
        rf"\caption{{{caption}}}",
        rf"\label{{{label}}}",
        rf"\resizebox{{{width}}}{{!}}{{%",
        rf"\begin{{tabular}}{{{columns}}}",
        r"\toprule",
        " & ".join(header) + r" \\",
        r"\midrule",
    ]
    body.extend(" & ".join(esc(cell) for cell in row) + r" \\" for row in rows)
    body.extend([r"\bottomrule", r"\end{tabular}%", r"}"])
    if footnote:
        body.extend([r"\vspace{2pt}", rf"\parbox{{{width}}}{{\scriptsize {footnote}}}"])
    body.append(rf"\end{{{environment}}}")
    (TABLES / filename).write_text("\n".join(body) + "\n", encoding="utf-8")


def main() -> int:
    TABLES.mkdir(parents=True, exist_ok=True)

    primary = read_csv("primary_results.csv")
    write_table(
        "primary_results.tex",
        "llrrrrrl",
        ["Candidate", "Evidence", "Correct", "Accuracy", "Tokens", "Calls", "Trunc.", "Status"],
        [
            [
                row["candidate"],
                row["evidence_type"],
                f"{row['correct']}/{row['total']}",
                f"{float(row['accuracy']):.2%}",
                f"{int(row['total_tokens']):,}",
                row["calls"],
                row["truncations"] or "--",
                row["competition_status"],
            ]
            for row in primary
        ],
        "Stable production evidence and post-release research (different suites are not pooled).",
        "tab:primary",
        width=r"\textwidth",
        footnote="The 17/19 row is a historical competition observation without an archived exact leaderboard export. A6.1 failed the competition gate; its score is unavailable.",
    )

    domains = read_csv("per_domain_results.csv")
    names = list(dict.fromkeys(row["domain"] for row in domains))
    lookup = {(row["candidate"], row["domain"]): row for row in domains}
    write_table(
        "per_domain_results.tex",
        "lrr",
        ["Domain", "A0", "A6.1"],
        [
            [
                name,
                f"{lookup[('A0', name)]['correct']}/16",
                f"{lookup[('A6.1', name)]['correct']}/16",
            ]
            for name in names
        ],
        "Per-domain local sealed results.",
        "tab:domains",
    )

    caps = read_csv("cap_ablation.csv")
    write_table(
        "cap_ablation.tex",
        "llrrrr",
        ["ID", "Policy", "Correct", "Accuracy", "Tokens", "Trunc."],
        [
            [
                row["candidate"],
                row["policy"],
                f"{row['correct']}/64",
                f"{float(row['accuracy']):.2%}",
                f"{int(row['total_tokens']):,}",
                row["truncations"],
            ]
            for row in caps
        ],
        "Completion-cap and routing ablation on validation64.",
        "tab:caps",
        footnote="A6 also changes logic routing, so it is not a cap-only ablation.",
    )

    models = read_csv("model_tournament.csv")
    write_table(
        "model_tournament.tex",
        "llrrrl",
        ["Model", "Suite", "Correct", "Accuracy", "Tokens", "Decision"],
        [
            [
                row["model"],
                row["suite"],
                f"{row['correct']}/{row['total']}",
                f"{float(row['accuracy']):.2%}",
                f"{int(row['total_tokens']):,}" if row["total_tokens"] else "--",
                row["status"],
            ]
            for row in models
        ],
        "Remote-model evidence; suites are not pooled.",
        "tab:models",
        width=r"\textwidth",
        footnote="Rows from different suites support role selection but are not direct rank comparisons.",
    )

    local = read_csv("local_models.csv")
    write_table(
        "local_models.tex",
        "llrrrl",
        ["Model", "Quant.", "Correct", "Accuracy", "RSS (GB)", "Decision"],
        [
            [
                row["model"],
                row["quantization"],
                f"{row['correct']}/{row['total']}",
                f"{float(row['accuracy']):.2%}",
                row["peak_rss_gb"],
                row["status"],
            ]
            for row in local
        ],
        "Compact local GGUF experiments on corrected16.",
        "tab:local-models",
        width=r"\textwidth",
    )

    reasoning = read_csv("reasoning_ablation.csv")
    write_table(
        "reasoning_ablation.tex",
        "lllrrrr",
        ["Candidate", "Reasoning", "Suite", "Correct", "Accuracy", "Tokens", "Trunc."],
        [
            [
                row["candidate"],
                row["reasoning"],
                row["suite"],
                f"{row['correct']}/{row['total']}" if row["correct"] else "--",
                f"{float(row['accuracy']):.2%}" if row["accuracy"] else "--",
                f"{int(row['total_tokens']):,}",
                row["truncations"] or "--",
            ]
            for row in reasoning
        ],
        "Reasoning-mode ablations.",
        "tab:reasoning",
        width=r"\textwidth",
        footnote="The matched five-model rows aggregate 60 calls and report no accuracy because retained evidence is token/truncation-only.",
    )

    reliability = read_csv("runtime_reliability.csv")
    write_table(
        "runtime_reliability.tex",
        "lrrll",
        ["Check", "Passed", "Total", "Environment", "Evidence"],
        [
            [row["check"], row["passed"], row["total"], row["environment"], row["evidence_type"]]
            for row in reliability
        ],
        "Stable 53c4f85 reliability evidence.",
        "tab:reliability",
        width=r"\textwidth",
    )

    timeline = read_csv("project_timeline.csv")
    write_table(
        "project_timeline.tex",
        "llll",
        ["Date", "Phase", "Commit", "Observed outcome"],
        [[row["date"], row["phase"], row["commit"], row["outcome"]] for row in timeline],
        "Selected project-evolution milestones.",
        "tab:timeline",
        width=r"\textwidth",
    )

    errors = read_csv("error_analysis.csv")
    write_table(
        "error_analysis.tex",
        "lrrrr",
        ["Domain", "Errors", "Route", "Format", "Unresolved"],
        [
            [
                row["domain"],
                row["total_errors"],
                row["confirmed_routing_errors"],
                row["confirmed_format_errors"],
                row["unresolved_task_level_causes"],
            ]
            for row in errors
        ],
        "Remaining A6.1 local regression errors without prompt disclosure.",
        "tab:errors",
        footnote="No task-level causal adjudication was retained for these nine failures; assigning knowledge, reasoning, or validator causes would be speculative.",
    )

    classes = read_csv("contract_classes.csv")
    write_table(
        "contract_classes.tex",
        "llllll",
        ["Class", "Shape", "Min.", "Std.", "Exp.", "Research tier"],
        [
            [
                row["contract_class"],
                row["output_shape"],
                row["minimum_cap"],
                row["standard_cap"],
                row["expanded_cap"],
                "expanded" if row["expanded_in_a61"] == "yes" else "standard",
            ]
            for row in classes
        ],
        "Prompt-only output-contract classes and completion caps.",
        "tab:contracts",
        width=r"\textwidth",
        footnote="C7 and C8 caps scale with requested counts and word limits; values are therefore dynamic.",
    )

    evidence_types = [
        ["OFFICIAL_COMPETITION_RESULT", "Archived official competition record"],
        [
            "HISTORICAL_COMPETITION_OBSERVATION",
            "Competition observation without a complete archived primary artifact",
        ],
        ["SEALED_LOCAL_EVALUATION", "Frozen tasks evaluated after candidate freeze"],
        ["OPENED_SEAL_REGRESSION", "A previously sealed suite reused after a change"],
        ["DIAGNOSTIC_LOCAL_EVALUATION", "Opened or development-oriented local evaluation"],
        ["SYNTHETIC_STRESS_EVALUATION", "Synthetic failure/stress distribution"],
        ["CONTAINER_SMOKE", "Runtime, schema, resource, or registry check"],
        ["UNIT_TEST_RESULT", "Deterministic test-suite result"],
        ["MODEL_ACCESS_PROBE", "Endpoint/access result without model-quality inference"],
        ["ESTIMATE", "Derived projection with explicit assumptions"],
        ["UNVERIFIED_HISTORICAL_RECORD", "Retained record without sufficient primary artifact"],
    ]
    write_table(
        "evidence_types.tex",
        "lp{8.4cm}",
        ["Evidence type", "Interpretation"],
        evidence_types,
        "Evidence taxonomy used throughout this paper.",
        "tab:evidence-types",
        width=r"\textwidth",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
