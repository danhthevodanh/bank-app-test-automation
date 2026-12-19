# BUG-001 — Transfer accepts a negative (non-positive) amount

| Field | Value |
| --- | --- |
| Severity | **High** |
| Priority | High |
| Component | Transfer (UI `/transfer`, API `POST /api/transfer`) |
| Status | Open |
| Found by | Automated test (API + UI) |

## Summary
A transfer with a negative amount is accepted instead of being rejected. Because
the amount is subtracted from the source and added to the destination, a negative
amount **moves money the wrong way** — it increases the source balance and
decreases the destination. A zero amount is also accepted.

## Steps to reproduce (API)
1. `POST /api/login` as `john / demo123`.
2. `POST /api/transfer` with `{"from_account": 10001, "to_account": 10002, "amount": -100}`.

## Expected
`400 Bad Request` with a validation error ("Amount must be positive"); balances unchanged.

## Actual
`200 OK`. Account 10001 balance **increases** by 100 and 10002 **decreases** by 100.

## Evidence
- `tests/api/test_transfer_api.py::test_transfer_rejects_non_positive_amount` (params `0`, `-100`)
- `tests/ui/test_transfer.py::test_transfer_negative_amount_shows_error`

Both are marked `xfail` with this bug id so the suite stays green until it is fixed.

## Suggested fix
In `store.transfer`, reject non-positive amounts before touching balances:
`if amount_cents <= 0: raise BankError(400, "Amount must be positive")`.
