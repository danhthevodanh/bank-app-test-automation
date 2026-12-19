"""Pytest fixtures shared by the UI and API tests.

- `app_server` starts the demo bank once per session on a free port and waits
  until it answers, then tears it down.
- `reset_state` re-seeds the app before every test (autouse), so tests are
  independent and can run in parallel or in any order.
- `base_url` points Playwright and the API client at the running server.
- `api` is a ready-to-use API client.
"""
from __future__ import annotations

import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

from api_client.bank_api import BankApiClient

ROOT = Path(__file__).resolve().parent


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def app_server():
    port = _free_port()
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port), "--log-level", "warning"],
        cwd=ROOT,
    )
    base = f"http://127.0.0.1:{port}"
    # Wait for the server to answer before any test runs.
    for _ in range(100):
        try:
            if httpx.get(f"{base}/api/health", timeout=0.5).status_code == 200:
                break
        except httpx.HTTPError:
            time.sleep(0.1)
    else:
        proc.terminate()
        raise RuntimeError("demo app did not start in time")
    yield base
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()


@pytest.fixture(scope="session")
def base_url(app_server):
    """Overrides pytest-playwright's base_url so page.goto('/path') works.

    Session-scoped to match pytest-playwright's browser_context_args, which also
    requests base_url at session scope.
    """
    return app_server


@pytest.fixture(autouse=True)
def reset_state(app_server):
    """Re-seed the app to a known state before each test."""
    httpx.post(f"{app_server}/api/_test/reset", timeout=2)
    yield


@pytest.fixture
def api(app_server) -> BankApiClient:
    client = BankApiClient(app_server)
    yield client
    client.close()
