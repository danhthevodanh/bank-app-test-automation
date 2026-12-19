"""Render two static charts from the Locust CSV output, so the README can
embed them (GitHub renders SVG inline; Locust's own report.html is
interactive and not embeddable as a picture).

Run after run_loadtest.py, which writes docs/loadtest/stats_*.csv.
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
IN = ROOT / "docs" / "loadtest"
OUT = ROOT / "docs" / "images"


def _read_history():
    rows = []
    with open(IN / "stats_stats_history.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["Name"] == "Aggregated":
                rows.append(row)
    t0 = int(rows[0]["Timestamp"])
    return rows, t0


def chart_throughput():
    rows, t0 = _read_history()
    t = [int(r["Timestamp"]) - t0 for r in rows]
    users = [int(r["User Count"]) for r in rows]
    rps = [float(r["Requests/s"]) for r in rows]

    fig, ax1 = plt.subplots(figsize=(8, 4.2))
    ax1.plot(t, rps, color="#2b6cb0", label="Requests/s")
    ax1.set_xlabel("seconds into the run")
    ax1.set_ylabel("requests/s", color="#2b6cb0")
    ax1.tick_params(axis="y", labelcolor="#2b6cb0")

    ax2 = ax1.twinx()
    ax2.plot(t, users, color="#b7791f", linestyle="--", label="Users")
    ax2.set_ylabel("concurrent users", color="#b7791f")
    ax2.tick_params(axis="y", labelcolor="#b7791f")

    ax1.set_title("Throughput ramps with concurrent users, no failures")
    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "loadtest-throughput.svg", format="svg")
    plt.close(fig)


def chart_latency_by_endpoint():
    with open(IN / "stats_stats.csv", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["Name"] != "Aggregated"]
    names = [r["Name"] for r in rows]
    p50 = [float(r["50%"]) for r in rows]
    p95 = [float(r["95%"]) for r in rows]
    p99 = [float(r["99%"]) for r in rows]

    x = range(len(names))
    width = 0.25
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar([i - width for i in x], p50, width, label="p50", color="#2f855a")
    ax.bar(list(x), p95, width, label="p95", color="#2b6cb0")
    ax.bar([i + width for i in x], p99, width, label="p99", color="#b7791f")
    ax.set_xticks(list(x))
    ax.set_xticklabels(names, rotation=20, ha="right")
    ax.set_ylabel("response time (ms)")
    ax.set_title("Latency by endpoint (p50 / p95 / p99)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT / "loadtest-latency.svg", format="svg")
    plt.close(fig)


if __name__ == "__main__":
    chart_throughput()
    chart_latency_by_endpoint()
    print(f"Wrote {OUT / 'loadtest-throughput.svg'} and {OUT / 'loadtest-latency.svg'}")
