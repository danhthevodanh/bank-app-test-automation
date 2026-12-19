"""In-memory data store for the demo bank (the system under test).

Money is held as integer cents to avoid floating-point rounding, and exposed as
dollars at the edges. The store can be reset to a known seed between tests, which
is what makes every test independent.

Three defects are seeded on purpose and tagged `# BUG-00x`. Each has a matching
report in docs/bug-reports/ and an xfail test, so the suite demonstrates finding
and documenting real bugs while keeping CI green.
"""
from __future__ import annotations

import itertools
import secrets
from dataclasses import dataclass, field
from datetime import date


class BankError(Exception):
    """Raised for an invalid operation; carries an HTTP status and message."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


@dataclass
class Account:
    account_id: int
    customer_id: str
    acc_type: str
    balance_cents: int


@dataclass
class Txn:
    txn_id: int
    account_id: int
    kind: str
    amount_cents: int
    description: str
    on_date: str


@dataclass
class Store:
    users: dict = field(default_factory=dict)        # username -> {...}
    accounts: dict = field(default_factory=dict)      # account_id -> Account
    txns: list = field(default_factory=list)
    sessions: dict = field(default_factory=dict)      # token -> customer_id
    _acc_seq: itertools.count = field(default_factory=lambda: itertools.count(30001))
    _txn_seq: itertools.count = field(default_factory=lambda: itertools.count(1))

    # --- lifecycle -------------------------------------------------------
    def seed(self) -> None:
        """Reset to a known starting state."""
        self.users = {
            "john": {"password": "demo123", "customer_id": "C1", "name": "John Doe"},
            "jane": {"password": "demo123", "customer_id": "C2", "name": "Jane Roe"},
        }
        self.accounts = {
            10001: Account(10001, "C1", "CHECKING", 100000),  # $1,000.00
            10002: Account(10002, "C1", "SAVINGS", 500000),   # $5,000.00
            20001: Account(20001, "C2", "CHECKING", 50000),   # $500.00 (Jane)
        }
        self.txns = []
        self.sessions = {}
        self._acc_seq = itertools.count(30001)
        self._txn_seq = itertools.count(1)

    # --- auth ------------------------------------------------------------
    def login(self, username: str, password: str) -> str:
        user = self.users.get(username)
        if not user or user["password"] != password:
            raise BankError(401, "Invalid username or password")
        token = secrets.token_hex(16)
        self.sessions[token] = user["customer_id"]
        return token

    def customer_for(self, token: str | None) -> str:
        cid = self.sessions.get(token or "")
        if cid is None:
            raise BankError(401, "Not authenticated")
        return cid

    def logout(self, token: str | None) -> None:
        self.sessions.pop(token or "", None)

    # --- accounts --------------------------------------------------------
    def accounts_for(self, customer_id: str) -> list[Account]:
        return [a for a in self.accounts.values() if a.customer_id == customer_id]

    def get_account(self, customer_id: str, account_id: int) -> Account:
        acc = self.accounts.get(account_id)
        if acc is None:
            raise BankError(404, "Account not found")
        # BUG-002 (IDOR): ownership is not checked here, so any logged-in user can
        # read any account by id. Correct behaviour would be:
        #     if acc.customer_id != customer_id: raise BankError(403, "Forbidden")
        return acc

    def open_account(self, customer_id: str, acc_type: str, initial_cents: int) -> Account:
        if acc_type not in ("CHECKING", "SAVINGS"):
            raise BankError(400, "Invalid account type")
        if initial_cents < 0:
            raise BankError(400, "Initial deposit cannot be negative")
        acc = Account(next(self._acc_seq), customer_id, acc_type, initial_cents)
        self.accounts[acc.account_id] = acc
        return acc

    # --- transfer --------------------------------------------------------
    def transfer(self, customer_id: str, from_id: int, to_id: int, amount_cents: int) -> None:
        src = self.accounts.get(from_id)
        dst = self.accounts.get(to_id)
        if src is None or dst is None:
            raise BankError(404, "Account not found")
        if src.customer_id != customer_id:
            raise BankError(403, "You do not own the source account")
        # BUG-001: non-positive amounts are not rejected. A negative amount flows
        # straight through and moves money the wrong way. Correct behaviour:
        #     if amount_cents <= 0: raise BankError(400, "Amount must be positive")
        if src.balance_cents < amount_cents:
            raise BankError(400, "Insufficient funds")
        src.balance_cents -= amount_cents
        dst.balance_cents += amount_cents
        self._record(from_id, "TRANSFER_OUT", amount_cents, f"Transfer to {to_id}")
        self._record(to_id, "TRANSFER_IN", amount_cents, f"Transfer from {from_id}")

    # --- bill pay --------------------------------------------------------
    def bill_pay(self, customer_id: str, from_id: int, payee: str, amount_cents: int) -> None:
        src = self.accounts.get(from_id)
        if src is None:
            raise BankError(404, "Account not found")
        if src.customer_id != customer_id:
            raise BankError(403, "You do not own the source account")
        # BUG-003: the payee name is not validated, so an empty payee is accepted.
        # Correct behaviour:
        #     if not (payee or "").strip(): raise BankError(400, "Payee is required")
        if amount_cents <= 0:
            raise BankError(400, "Amount must be positive")
        if src.balance_cents < amount_cents:
            raise BankError(400, "Insufficient funds")
        src.balance_cents -= amount_cents
        self._record(from_id, "BILLPAY", amount_cents, f"Bill pay to {payee or '(none)'}")

    # --- history ---------------------------------------------------------
    def txns_for(self, customer_id: str) -> list[Txn]:
        owned = {a.account_id for a in self.accounts_for(customer_id)}
        return [t for t in self.txns if t.account_id in owned]

    def _record(self, account_id: int, kind: str, amount_cents: int, desc: str) -> None:
        self.txns.append(
            Txn(next(self._txn_seq), account_id, kind, amount_cents, desc, date.today().isoformat())
        )


store = Store()
store.seed()
