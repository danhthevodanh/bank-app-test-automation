# BUG-003 — Bill pay accepts an empty payee

| Field | Value |
| --- | --- |
| Severity | **Medium** |
| Priority | Medium |
| Component | Bill Pay (UI `/billpay`, API `POST /api/billpay`) |
| Status | Open |
| Found by | Automated test (API + UI) |

## Summary
A bill payment is accepted with an empty payee name. Money leaves the account
with no record of who was paid, which is both a data-quality and an audit problem.

## Steps to reproduce (API)
1. `POST /api/login` as `john / demo123`.
2. `POST /api/billpay` with `{"from_account": 10001, "payee": "", "amount": 50}`.

## Expected
`400 Bad Request` ("Payee is required"); no payment recorded.

## Actual
`200 OK`; the payment is recorded as "Bill pay to (none)" and the balance drops.

## Evidence
- `tests/api/test_billpay_api.py::test_billpay_requires_payee` (`xfail`, BUG-003)
- `tests/ui/test_billpay.py::test_billpay_empty_payee_shows_error` (`xfail`, BUG-003)

## Suggested fix
In `store.bill_pay`, validate the payee first:
`if not (payee or "").strip(): raise BankError(400, "Payee is required")`.
