"""Thin HTTP client for the demo bank API.

One place that knows the endpoint shapes, so the API tests read as intent
("transfer 100 from A to B") and the request details live here. Every method
returns the raw httpx.Response, so tests can assert on status codes and bodies —
including the error cases, which is most of what QA cares about.
"""
from __future__ import annotations

import httpx


class BankApiClient:
    def __init__(self, base_url: str):
        # follow_redirects stays off: the API returns JSON, not redirects, and a
        # test should see a real status code, not a redirected 200.
        self._c = httpx.Client(base_url=base_url, timeout=5)

    def close(self) -> None:
        self._c.close()

    # --- auth ---
    def login(self, username: str, password: str) -> httpx.Response:
        return self._c.post("/api/login", json={"username": username, "password": password})

    def logout(self) -> httpx.Response:
        return self._c.post("/api/logout")

    # --- accounts ---
    def accounts(self) -> httpx.Response:
        return self._c.get("/api/accounts")

    def account(self, account_id: int) -> httpx.Response:
        return self._c.get(f"/api/accounts/{account_id}")

    def open_account(self, acc_type: str, initial_balance=0) -> httpx.Response:
        return self._c.post("/api/accounts", json={"type": acc_type, "initial_balance": initial_balance})

    # --- money movement ---
    def transfer(self, from_account: int, to_account: int, amount) -> httpx.Response:
        return self._c.post("/api/transfer", json={
            "from_account": from_account, "to_account": to_account, "amount": amount})

    def bill_pay(self, from_account: int, payee: str, amount) -> httpx.Response:
        return self._c.post("/api/billpay", json={
            "from_account": from_account, "payee": payee, "amount": amount})

    def transactions(self) -> httpx.Response:
        return self._c.get("/api/transactions")
