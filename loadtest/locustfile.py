"""Locust load test for the demo bank app (the same system under test as
tests/). Chosen over k6 for this project because the rest of the stack is
already Python (FastAPI + pytest): no second language/toolchain, and the
scenarios below reuse the same seeded demo accounts as the functional suite.

Run against a server already started separately (see README for the
make load-test target), so load numbers reflect one running app instance
rather than a fresh subprocess per Locust worker.

Scenarios, weighted roughly like real banking traffic: mostly reads
(dashboard, transaction history), occasional writes (transfer, bill pay).
"""
from __future__ import annotations

import random

from locust import HttpUser, between, task

# Seeded demo users from app/store.py. John has two accounts, which is what
# makes him usable for transfers (between his own two accounts).
JOHN = {"username": "john", "password": "demo123", "accounts": (10001, 10002)}
JANE = {"username": "jane", "password": "demo123", "accounts": (20001,)}


class BankUser(HttpUser):
    """A single logged-in customer, repeatedly hitting the JSON API."""

    wait_time = between(0.2, 1.5)

    def on_start(self):
        self.customer = random.choice([JOHN, JANE])
        resp = self.client.post(
            "/api/login",
            json={"username": self.customer["username"], "password": self.customer["password"]},
            name="/api/login",
        )
        if resp.status_code != 200:
            resp.failure(f"login failed: {resp.status_code} {resp.text}")

    @task(5)
    def view_accounts(self):
        self.client.get("/api/accounts", name="/api/accounts")

    @task(3)
    def view_transactions(self):
        self.client.get("/api/transactions", name="/api/transactions")

    @task(1)
    def transfer_between_own_accounts(self):
        accs = self.customer["accounts"]
        if len(accs) < 2:
            # Jane only has one account; fall back to a read so she still
            # contributes load without tripping BUG-002-style cross-account
            # errors that would pollute the pass/fail stats of this test.
            self.client.get("/api/accounts", name="/api/accounts")
            return
        # Randomize direction so balances random-walk instead of one account
        # draining to zero over a long run (which would turn "insufficient
        # funds" errors into a test-design artifact, not a real load signal).
        from_acc, to_acc = random.sample(accs, 2)
        self.client.post(
            "/api/transfer",
            json={"from_account": from_acc, "to_account": to_acc, "amount": 1.00},
            name="/api/transfer",
        )

    @task(1)
    def bill_pay(self):
        from_acc = random.choice(self.customer["accounts"])
        self.client.post(
            "/api/billpay",
            json={"from_account": from_acc, "payee": "Electric Co", "amount": 5.00},
            name="/api/billpay",
        )
