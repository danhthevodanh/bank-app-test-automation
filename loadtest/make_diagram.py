"""Generate the load-test workflow diagram (docs/images/loadtest-workflow.svg).

Run:  python loadtest/make_diagram.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "images"
GREY = "#475569"
BLUE = "#2563eb"
GREEN = "#059669"
AMBER = "#b7791f"
LIGHT = "#eef2ff"


def box(ax, x, y, w, h, title, lines, edge=GREY, face="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                linewidth=1.6, edgecolor=edge, facecolor=face))
    ax.text(x + w / 2, y + h - 0.26, title, ha="center", va="top",
            fontsize=11, fontweight="bold", color="#0f172a")
    for i, ln in enumerate(lines):
        ax.text(x + w / 2, y + h - 0.60 - i * 0.30, ln, ha="center", va="top",
                fontsize=8.5, color=GREY)


def arrow(ax, x1, y1, x2, y2, color=GREY):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=13, linewidth=1.4, color=color))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11.5, 5.4))
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    box(ax, 0.3, 2.4, 2.2, 1.7, "run_loadtest.py", ["spawns uvicorn", "waits /api/health", "POST /_test/reset"],
        edge=GREY)
    box(ax, 2.9, 2.4, 2.2, 1.7, "Locust", ["locustfile.py", "weighted tasks:", "accounts/txns/transfer/billpay"],
        edge=BLUE)
    box(ax, 5.5, 2.4, 2.2, 1.7, "demo bank app", ["same FastAPI app", "as functional tests", "(Project 2)"],
        edge=GREEN)
    box(ax, 8.4, 3.3, 2.8, 1.5, "stats_*.csv", ["per-second history", "+ per-endpoint", "percentiles"],
        edge=AMBER, face=LIGHT)
    box(ax, 8.4, 1.3, 2.8, 1.5, "report.html", ["Locust's own", "interactive report", "(not embeddable)"],
        edge=GREY, face=LIGHT)

    arrow(ax, 2.5, 3.25, 2.9, 3.25, GREY)
    arrow(ax, 5.1, 3.25, 5.5, 3.25, BLUE)
    arrow(ax, 7.7, 3.4, 8.4, 4.0, GREEN)
    arrow(ax, 7.7, 3.1, 8.4, 2.1, GREEN)

    box(ax, 4.9, 0.1, 3.0, 1.0, "build_charts.py", ["reads stats_*.csv →", "docs/images/loadtest-*.svg"],
        edge=AMBER, face=LIGHT)
    arrow(ax, 8.4, 3.6, 7.9, 0.75, AMBER)

    fig.tight_layout()
    fig.savefig(OUT / "loadtest-workflow.svg", format="svg")
    fig.savefig(OUT / "loadtest-workflow.png", dpi=150)
    plt.close(fig)
    print(f"Wrote {OUT / 'loadtest-workflow.svg'}")


if __name__ == "__main__":
    main()
