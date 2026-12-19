"""End-to-end load test runner: start the demo app, reset it to a known
state, drive Locust headless for a fixed window, save its HTML/CSV reports,
then render a chart from the CSV so the README can embed a static picture
(Locust's own web UI is interactive and nothing to embed in a page).

Usage: python loadtest/run_loadtest.py [--users 30] [--spawn-rate 5] [--run-time 60s]
"""
from __future__ import annotations

import argparse
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "loadtest"


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--users", default="30")
    ap.add_argument("--spawn-rate", default="5")
    ap.add_argument("--run-time", default="60s")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"

    print(f"Starting demo app on {base_url} ...")
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port), "--log-level", "warning"],
        cwd=ROOT,
    )
    try:
        for _ in range(100):
            try:
                if httpx.get(f"{base_url}/api/health", timeout=0.5).status_code == 200:
                    break
            except httpx.HTTPError:
                time.sleep(0.1)
        else:
            raise RuntimeError("demo app did not start in time")

        httpx.post(f"{base_url}/api/_test/reset", timeout=2)
        print(f"Running Locust: {args.users} users, spawn rate {args.spawn_rate}, {args.run_time} ...")
        result = subprocess.run(
            [
                sys.executable, "-m", "locust",
                "-f", str(ROOT / "loadtest" / "locustfile.py"),
                "--headless",
                "--host", base_url,
                "--users", args.users,
                "--spawn-rate", args.spawn_rate,
                "--run-time", args.run_time,
                "--html", str(OUT / "report.html"),
                "--csv", str(OUT / "stats"),
                "--csv-full-history",
            ],
            cwd=ROOT,
        )
        print(f"Reports written to {OUT}")
        return result.returncode
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == "__main__":
    raise SystemExit(main())
