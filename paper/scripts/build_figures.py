#!/usr/bin/env python3
"""Build all publication figures from frozen CSV inputs."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


PAPER = Path(__file__).resolve().parents[1]
DATA = PAPER / "data"
FIGURES = PAPER / "figures"
BLUE = "#2457A7"
ORANGE = "#D97706"
GREEN = "#2B7A4B"
RED = "#B33A3A"
GRAY = "#5F6B7A"


def rows(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def save(fig: plt.Figure, stem: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(FIGURES / f"{stem}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def box(ax: plt.Axes, x: float, y: float, w: float, h: float, text: str, color: str = BLUE) -> None:
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", facecolor="white", edgecolor=color, linewidth=1.5)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8)


def arrow(ax: plt.Axes, start: tuple[float, float], end: tuple[float, float]) -> None:
    ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "->", "lw": 1.2, "color": GRAY})


def architecture() -> None:
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    items = [
        (0.2, 4.8, 1.55, 0.72, "tasks.json"),
        (2.05, 4.8, 1.55, 0.72, "Normalize +\nclassify"),
        (3.9, 4.8, 1.55, 0.72, "Contract\nC0--C12"),
        (5.75, 4.8, 1.55, 0.72, "Proof-backed\nlocal tools"),
        (7.75, 4.8, 1.85, 0.72, "Remote route"),
        (5.35, 2.8, 1.45, 0.85, "Verified local\nanswer"),
        (7.0, 2.8, 1.3, 0.85, "MiniMax M3\ngeneral"),
        (8.55, 2.8, 1.35, 0.85, "Kimi K2P7\nlogic + code"),
        (6.25, 1.0, 3.0, 0.82, "Normalize answer\nand atomic checkpoint"),
    ]
    for x, y, w, h, label in items:
        box(ax, x, y, w, h, label, GREEN if "Proof" in label or "Verified local" in label else BLUE)
    for i in range(4):
        x, y, w, h, _ = items[i]; nx, ny, _, nh, _ = items[i + 1]
        arrow(ax, (x + w, y + h / 2), (nx, ny + nh / 2))
    arrow(ax, (6.3, 4.8), (6.05, 3.65))
    arrow(ax, (8.65, 4.8), (7.65, 3.65)); arrow(ax, (8.65, 4.8), (9.2, 3.65))
    arrow(ax, (6.05, 2.8), (6.8, 1.82)); arrow(ax, (7.65, 2.8), (7.65, 1.82)); arrow(ax, (9.2, 2.8), (8.75, 1.82))
    ax.text(5.55, 4.2, "verified", fontsize=7, color=GREEN)
    ax.text(7.62, 4.4, "otherwise", fontsize=7, color=GRAY)
    save(fig, "system_architecture")


def timeline() -> None:
    data = rows("project_timeline.csv")
    fig, ax = plt.subplots(figsize=(7.0, 3.5))
    y = list(range(len(data)))
    ax.hlines(y, 0, 1, color="#D8DEE8", lw=2)
    ax.scatter([0.08] * len(y), y, s=45, color=[BLUE if i < len(y)-2 else ORANGE for i in y], zorder=3)
    for i, row in enumerate(data):
        ax.text(0.12, i, f'{row["date"]}  {row["phase"]} ({row["commit"]})', va="center", fontsize=8)
    ax.set_xlim(0, 1); ax.set_ylim(-0.7, len(y)-0.3); ax.invert_yaxis(); ax.axis("off")
    save(fig, "project_timeline")


def pareto() -> None:
    data = rows("pareto_points.csv")
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    markers = {"post895_seal": "o", "validation64": "s", "ultimate_seal": "^", "public_hidden": "D"}
    colors = {"post895_seal": BLUE, "validation64": GREEN, "ultimate_seal": ORANGE, "public_hidden": RED}
    for row in data:
        group = row["comparable_group"]
        x, y = int(row["total_tokens"]), float(row["accuracy"]) * 100
        ax.scatter(x, y, marker=markers[group], color=colors[group], s=55)
        ax.annotate(row["candidate"], (x, y), xytext=(4, 4), textcoords="offset points", fontsize=7)
    ax.set_xlabel("Provider tokens (suite total)"); ax.set_ylabel("Accuracy (%)")
    ax.set_ylim(70, 100); ax.grid(alpha=0.25)
    ax.text(0.01, 0.01, "Marker shape denotes evaluation suite; do not compare x across suites.", transform=ax.transAxes, fontsize=7, color=GRAY)
    save(fig, "accuracy_token_pareto")


def domains() -> None:
    data = rows("per_domain_results.csv")
    names = list(dict.fromkeys(row["domain"] for row in data))
    by = {(r["candidate"], r["domain"]): int(r["correct"]) for r in data}
    pos = list(range(len(names))); width = 0.36
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    ax.bar([p - width/2 for p in pos], [by[("A0", n)] for n in names], width, label="A0", color="#9CB7E5")
    ax.bar([p + width/2 for p in pos], [by[("A6.1", n)] for n in names], width, label="A6.1", color=BLUE)
    ax.set_xticks(pos, [n.replace(" ", "\n") for n in names], fontsize=7); ax.set_ylim(0, 16.8); ax.set_ylabel("Correct of 16")
    ax.legend(frameon=False, ncol=2); ax.grid(axis="y", alpha=0.2)
    save(fig, "per_domain_performance")


def routing_tree() -> None:
    fig, ax = plt.subplots(figsize=(6.8, 4.0))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
    nodes = [(4,6,2,0.65,"Prompt only"),(4,4.7,2,0.65,"Proof route?"),(0.7,3.1,2.2,0.8,"Verified local\nanswer"),(4,3.1,2,0.8,"Logic or code?"),(3.1,1.2,2.2,0.8,"MiniMax M3"),(6.3,1.2,2.2,0.8,"Kimi K2P7 Code")]
    for x,y,w,h,t in nodes: box(ax,x,y,w,h,t,GREEN if "local" in t else BLUE)
    arrow(ax,(5,6),(5,5.35)); arrow(ax,(4,4.95),(2.9,3.9)); arrow(ax,(5,4.7),(5,3.9)); arrow(ax,(4.7,3.1),(4.2,2.0)); arrow(ax,(5.8,3.1),(7.0,2.0))
    ax.text(3.1,4.3,"yes",fontsize=7); ax.text(5.15,4.25,"no",fontsize=7); ax.text(3.7,2.55,"no",fontsize=7); ax.text(6.2,2.55,"yes",fontsize=7)
    save(fig,"routing_decision_tree")


def token_composition() -> None:
    data = rows("primary_results.csv")
    names = [r["candidate"] for r in data]
    prompt = [int(r["prompt_tokens"]) for r in data]; completion = [int(r["completion_tokens"]) for r in data]
    fig, ax = plt.subplots(figsize=(5.8, 3.8))
    ax.bar(names, prompt, label="Prompt", color="#9CB7E5")
    ax.bar(names, completion, bottom=prompt, label="Completion", color=ORANGE)
    ax.set_ylabel("Provider tokens"); ax.legend(frameon=False); ax.grid(axis="y", alpha=0.2)
    for i, r in enumerate(data): ax.text(i, int(r["total_tokens"])+350, f'{int(r["total_tokens"]):,}', ha="center", fontsize=8)
    ax.set_ylim(0, 29000)
    save(fig,"token_composition")


def lifecycle() -> None:
    fig, ax = plt.subplots(figsize=(7.0, 1.55))
    ax.set_xlim(0, 10); ax.set_ylim(0, 2); ax.axis("off")
    labels = ["Validate\ninput", "Write ordered\nfallbacks", "Solve task in\nexception boundary", "Atomic per-task\ncheckpoint", "Final atomic\nwrite"]
    xs = [0.1, 2.1, 4.15, 6.25, 8.25]
    for x, label in zip(xs, labels): box(ax,x,0.9,1.55,0.62,label,BLUE)
    for x in xs[:-1]: arrow(ax,(x+1.55,1.21),(x+2.0,1.21))
    ax.text(5.0,0.35,"The last valid results.json survives task failure and forced termination.",ha="center",fontsize=8,color=GRAY)
    save(fig,"output_safe_lifecycle")


def paired_changes() -> None:
    data = rows("paired_results.csv")
    row = next(r for r in data if r["comparison"] == "A0_to_A6.1")
    labels = ["Wrong -> correct", "Correct -> wrong", "Net"]
    values = [int(row["wrong_to_correct"]), -int(row["correct_to_wrong"]), int(row["net_correct"])]
    fig, ax = plt.subplots(figsize=(5.5, 3.5))
    ax.bar(labels, values, color=[GREEN, RED, BLUE])
    ax.axhline(0,color="#444",lw=0.8); ax.set_ylabel("Task count"); ax.set_ylim(-3,7); ax.grid(axis="y",alpha=0.2)
    for i,v in enumerate(values): ax.text(i, v + (0.2 if v>=0 else -0.45), str(v),ha="center",fontsize=9)
    save(fig,"paired_changes")


def main() -> int:
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    architecture(); timeline(); pareto(); domains(); routing_tree(); token_composition(); lifecycle(); paired_changes()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
