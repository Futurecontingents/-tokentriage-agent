#!/usr/bin/env python3
"""Build the ten publication figures from public aggregate data."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

PAPER = Path(__file__).resolve().parents[1]
DATA = PAPER / "data"
FIGURES = PAPER / "figures"
BLUE, ORANGE, GREEN, RED, GRAY = "#2457A7", "#D97706", "#2B7A4B", "#B33A3A", "#5F6B7A"


def rows(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def save(fig: plt.Figure, stem: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(FIGURES / f"{stem}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def box(
    ax: plt.Axes, x: float, y: float, w: float, h: float, label: str, color: str = BLUE
) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02",
            facecolor="white",
            edgecolor=color,
            linewidth=1.5,
        )
    )
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=8)


def arrow(ax: plt.Axes, start: tuple[float, float], end: tuple[float, float]) -> None:
    ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "->", "lw": 1.2, "color": GRAY})


def architecture() -> None:
    fig, ax = plt.subplots(figsize=(7.1, 3.5))
    ax.set(xlim=(0, 10), ylim=(0, 6))
    ax.axis("off")
    nodes = [
        (0.1, 4.8, 1.5, 0.7, "tasks.json"),
        (1.9, 4.8, 1.5, 0.7, "Normalize +\nclassify"),
        (3.7, 4.8, 1.6, 0.7, "Proof-backed\nexact tools"),
        (5.7, 4.8, 1.5, 0.7, "One-call\nremote gate"),
        (5.0, 2.7, 1.6, 0.8, "MiniMax M3\ngeneral"),
        (7.0, 2.7, 1.6, 0.8, "Kimi K2P7\ncode"),
        (3.1, 2.7, 1.5, 0.8, "Verified local\nanswer"),
        (4.8, 0.8, 3.0, 0.8, "String normalization +\natomic checkpoint"),
    ]
    for x, y, w, h, t in nodes:
        box(ax, x, y, w, h, t, GREEN if "Verified" in t or "Proof" in t else BLUE)
    for a, b in [
        ((1.6, 5.15), (1.9, 5.15)),
        ((3.4, 5.15), (3.7, 5.15)),
        ((5.3, 5.15), (5.7, 5.15)),
        ((4.5, 4.8), (3.85, 3.5)),
        ((6.45, 4.8), (5.8, 3.5)),
        ((6.45, 4.8), (7.8, 3.5)),
        ((3.85, 2.7), (5.4, 1.6)),
        ((5.8, 2.7), (6.0, 1.6)),
        ((7.8, 2.7), (7.2, 1.6)),
    ]:
        arrow(ax, a, b)
    ax.text(
        6.5,
        5.65,
        "stable 53c4f85: P0, no reasoning, 220 cap, no retry",
        ha="center",
        fontsize=8,
        color=GRAY,
    )
    save(fig, "stable_production_architecture")


def lifecycle() -> None:
    fig, ax = plt.subplots(figsize=(7.0, 1.6))
    ax.set(xlim=(0, 10), ylim=(0, 2))
    ax.axis("off")
    labels = [
        "Validate\ninput",
        "Write all\nfallback rows",
        "Solve within\ntask boundary",
        "Atomic full-list\ncheckpoint",
        "Final schema\nverification",
    ]
    xs = [0.1, 2.1, 4.1, 6.1, 8.1]
    for x, t in zip(xs, labels, strict=True):
        box(ax, x, 0.9, 1.55, 0.62, t)
    for x in xs[:-1]:
        arrow(ax, (x + 1.55, 1.21), (x + 2.0, 1.21))
    ax.text(
        5,
        0.3,
        "The last complete results.json remains available after task failure or forced termination.",
        ha="center",
        fontsize=8,
        color=GRAY,
    )
    save(fig, "output_safe_lifecycle")


def timeline() -> None:
    data = rows("project_timeline.csv")
    fig, ax = plt.subplots(figsize=(7.0, 4.1))
    ys = list(range(len(data)))
    ax.hlines(ys, 0.04, 0.98, color="#D8DEE8", lw=2)
    colors = [BLUE] * (len(data) - 3) + [ORANGE, ORANGE, RED]
    ax.scatter([0.08] * len(data), ys, s=45, color=colors, zorder=3)
    for i, r in enumerate(data):
        ax.text(0.12, i, f"{r['date']}  {r['phase']} ({r['commit']})", va="center", fontsize=7.5)
    ax.set(xlim=(0, 1), ylim=(-0.7, len(ys) - 0.3))
    ax.invert_yaxis()
    ax.axis("off")
    save(fig, "project_timeline")


def pareto() -> None:
    data = rows("pareto_points.csv")
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    styles = {
        "post895_seal": ("o", BLUE),
        "validation64": ("s", GREEN),
        "ultimate_seal": ("^", ORANGE),
        "competition_observation": ("D", RED),
    }
    for r in data:
        marker, color = styles[r["comparable_group"]]
        x = int(r["total_tokens"])
        y = float(r["accuracy"]) * 100
        ax.scatter(x, y, marker=marker, color=color, s=55)
        ax.annotate(r["candidate"], (x, y), xytext=(4, 4), textcoords="offset points", fontsize=7)
    ax.set(xlabel="Provider tokens (suite total)", ylabel="Accuracy (%)", ylim=(70, 100))
    ax.grid(alpha=0.25)
    ax.text(
        0.01,
        0.01,
        "Shapes identify evidence strata; only points within the same suite are comparable.",
        transform=ax.transAxes,
        fontsize=7,
        color=GRAY,
    )
    save(fig, "accuracy_token_pareto")


def domains() -> None:
    data = rows("per_domain_results.csv")
    names = list(dict.fromkeys(r["domain"] for r in data))
    by = {(r["candidate"], r["domain"]): int(r["correct"]) for r in data}
    pos = list(range(len(names)))
    w = 0.36
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    ax.bar(
        [p - w / 2 for p in pos],
        [by[("A0", n)] for n in names],
        w,
        label="A0 sealed",
        color="#9CB7E5",
    )
    ax.bar(
        [p + w / 2 for p in pos],
        [by[("A6.1", n)] for n in names],
        w,
        label="A6.1 opened regression",
        color=BLUE,
    )
    ax.set_xticks(pos, [n.replace(" ", "\n") for n in names], fontsize=7)
    ax.set(ylim=(0, 16.8), ylabel="Correct of 16")
    ax.legend(frameon=False, ncol=2)
    ax.grid(axis="y", alpha=0.2)
    save(fig, "per_domain_local_results")


def model_routing() -> None:
    data = [r for r in rows("model_tournament.csv") if r["suite"] == "corrected77"]
    fig, ax = plt.subplots(figsize=(6.7, 3.7))
    names = [r["model"] for r in data]
    vals = [float(r["accuracy"]) * 100 for r in data]
    ax.barh(names, vals, color=[BLUE, ORANGE, GREEN, "#7A6BB0"][: len(names)])
    ax.set(xlim=(80, 91), xlabel="Accuracy on corrected77 (%)")
    ax.grid(axis="x", alpha=0.2)
    for i, v in enumerate(vals):
        ax.text(v + 0.15, i, f"{v:.1f}%", va="center", fontsize=8)
    save(fig, "model_routing_experiments")


def transfer() -> None:
    fig, ax = plt.subplots(figsize=(6.5, 3.7))
    ax.axis("off")
    ax.set(xlim=(0, 10), ylim=(0, 6))
    box(ax, 0.3, 4.1, 2.4, 1.0, "A6.1 local opened seal\n119/128 (92.97%)", GREEN)
    box(ax, 3.8, 4.1, 2.4, 1.0, "Competition gate\nfailed; score unavailable", RED)
    box(ax, 7.3, 4.1, 2.4, 1.0, "Promotion rejected\nA6.1 research-only", RED)
    box(ax, 3.8, 1.2, 2.4, 1.0, "Rollback target\nstable 53c4f85", BLUE)
    arrow(ax, (2.7, 4.6), (3.8, 4.6))
    arrow(ax, (6.2, 4.6), (7.3, 4.6))
    arrow(ax, (8.5, 4.1), (5.3, 2.2))
    ax.text(
        5,
        0.35,
        "Local validation improvement did not guarantee competition transfer.",
        ha="center",
        fontsize=9,
        color=GRAY,
    )
    save(fig, "local_vs_competition_outcome")


def funnel() -> None:
    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    ax.axis("off")
    ax.set(xlim=(0, 10), ylim=(0, 6))
    widths = [8.8, 7.0, 5.2, 3.5]
    labels = [
        "Explored: local models, reasoning, M9, model routes, token caps",
        "Evidence-qualified: exact tools + authorized one-call routes",
        "Release candidates: stable 53c4f85, A6, A6.1",
        "Promoted: stable 53c4f85 only",
    ]
    for i, (w, t) in enumerate(zip(widths, labels, strict=True)):
        x = (10 - w) / 2
        y = 5 - i * 1.35
        box(ax, x, y, w, 0.75, t, BLUE if i == 3 else ORANGE)
        if i < 3:
            arrow(ax, (5, y), (5, y - 0.55))
    save(fig, "candidate_promotion_funnel")


def tokens() -> None:
    data = rows("primary_results.csv")
    data = [r for r in data if r["prompt_tokens"]]
    names = [r["candidate"] for r in data]
    prompt = [int(r["prompt_tokens"]) for r in data]
    completion = [int(r["completion_tokens"]) for r in data]
    fig, ax = plt.subplots(figsize=(5.8, 3.8))
    ax.bar(names, prompt, label="Prompt", color="#9CB7E5")
    ax.bar(names, completion, bottom=prompt, label="Completion", color=ORANGE)
    ax.set_ylabel("Provider tokens")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.2)
    for i, r in enumerate(data):
        ax.text(
            i, int(r["total_tokens"]) + 350, f"{int(r['total_tokens']):,}", ha="center", fontsize=8
        )
    save(fig, "token_composition")


def failures() -> None:
    labels = [
        "Distribution\ntransfer",
        "Model access /\nallowlist",
        "Output loss /\ndeadline",
        "Routing /\ncontract",
        "Provider drift /\ntruncation",
        "Evidence\nprovenance",
    ]
    vals = [1, 2, 1, 3, 3, 2]
    fig, ax = plt.subplots(figsize=(6.8, 3.7))
    ax.bar(labels, vals, color=[RED, ORANGE, BLUE, GREEN, "#7A6BB0", GRAY])
    ax.set_ylabel("Documented failure families")
    ax.set_ylim(0, 3.6)
    ax.grid(axis="y", alpha=0.2)
    ax.tick_params(axis="x", labelsize=7)
    ax.text(
        0.01,
        0.98,
        "Counts summarize distinct recorded mechanisms, not incident frequency.",
        transform=ax.transAxes,
        va="top",
        fontsize=7,
        color=GRAY,
    )
    save(fig, "failure_taxonomy")


def main() -> int:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    architecture()
    lifecycle()
    timeline()
    pareto()
    domains()
    model_routing()
    transfer()
    funnel()
    tokens()
    failures()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
