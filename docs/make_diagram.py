"""Generate the QA workflow diagram (docs/images/workflow.svg + .png).

Run:  python docs/make_diagram.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = Path(__file__).resolve().parent / "images"
GREY = "#475569"
BLUE = "#2563eb"
GREEN = "#059669"
RED = "#dc2626"
LIGHT = "#eef2ff"


def box(ax, x, y, w, h, title, lines, edge=GREY, face="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                linewidth=1.6, edgecolor=edge, facecolor=face))
    ax.text(x + w / 2, y + h - 0.26, title, ha="center", va="top",
            fontsize=11, fontweight="bold", color="#0f172a")
    for i, ln in enumerate(lines):
        ax.text(x + w / 2, y + h - 0.60 - i * 0.30, ln, ha="center", va="top",
                fontsize=8.5, color=GREY)


def arrow(ax, x1, y1, x2, y2, color=GREY, double=False):
    style = "<|-|>" if double else "-|>"
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                 mutation_scale=13, linewidth=1.4, color=color))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10.5, 7.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 12)
    ax.axis("off")

    ax.text(0.2, 11.6, "QA workflow — UI + API tests against the demo bank",
            fontsize=15, fontweight="bold", color="#0f172a")
    ax.text(0.2, 11.15, "Every test re-seeds the app, then drives it through two layers.",
            fontsize=9.5, color=GREY)

    # trigger
    box(ax, 0.4, 9.4, 8.5, 1.1, "git push  /  make test", ["pytest collects the suite"], edge=BLUE)

    # runner
    box(ax, 0.4, 7.6, 8.5, 1.2, "pytest runner + fixtures",
        ["start demo app once · reset state before EVERY test (isolation)"], edge=GREY, face=LIGHT)

    # two layers
    box(ax, 0.4, 5.6, 4.1, 1.5, "API tests", ["httpx client", "status codes, balances,",
        "authorization (403)"], edge=GREEN)
    box(ax, 4.8, 5.6, 4.1, 1.5, "UI tests", ["Playwright + Page Object Model",
        "real browser journeys,", "auto-wait (no sleep)"], edge=GREEN)

    # system under test
    box(ax, 0.4, 3.4, 8.5, 1.5, "Demo bank app  (system under test)",
        ["FastAPI: HTML UI + JSON API, session login",
         "3 bugs seeded on purpose, each with a report"], edge=RED, face="white")

    # results
    box(ax, 0.4, 1.3, 4.1, 1.5, "Pass", ["21 tests green", "core flows proven"], edge=GREEN, face=LIGHT)
    box(ax, 4.8, 1.3, 4.1, 1.5, "xfail -> bug reports",
        ["6 expected-fail tests", "BUG-001 / 002 / 003", "kept visible, CI stays green"], edge=RED, face=LIGHT)

    # vertical arrows
    arrow(ax, 4.65, 9.4, 4.65, 8.8)
    arrow(ax, 4.65, 7.6, 2.45, 7.1)
    arrow(ax, 4.65, 7.6, 6.85, 7.1)
    arrow(ax, 2.45, 5.6, 3.6, 4.9, double=True)
    arrow(ax, 6.85, 5.6, 5.7, 4.9, double=True)
    arrow(ax, 3.1, 3.4, 2.45, 2.8)
    arrow(ax, 6.2, 3.4, 6.85, 2.8)

    # CI rail
    box(ax, 9.3, 3.4, 2.4, 5.4, "CI (GitHub Actions)",
        ["install deps", "install Playwright", "browser", "", "run full suite", "",
         "on failure:", "save trace +", "screenshot"], edge="#7c3aed", face="white")
    arrow(ax, 9.3, 8.1, 8.9, 8.1, color="#7c3aed")

    fig.tight_layout()
    fig.savefig(OUT / "workflow.svg", bbox_inches="tight")
    fig.savefig(OUT / "workflow.png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    print(f"[make_diagram] wrote {OUT / 'workflow.svg'} and workflow.png")


if __name__ == "__main__":
    main()
