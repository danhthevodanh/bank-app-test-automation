# BUG-002 — Broken access control (IDOR) on account lookup

| Field | Value |
| --- | --- |
| Severity | **Critical** |
| Priority | Critical |
| Component | Accounts API (`GET /api/accounts/{id}`) |
| Status | Open |
| Found by | Automated test (API) |

## Summary
Any authenticated user can read **any** account by guessing or iterating its id.
The endpoint checks that the caller is logged in, but not that the account
belongs to them (an Insecure Direct Object Reference). This exposes other
customers' balances.

## Steps to reproduce (API)
1. `POST /api/login` as `jane / demo123` (customer C2).
2. `GET /api/accounts/10001` — an account that belongs to John (customer C1).

## Expected
`403 Forbidden`; Jane cannot see John's account.

## Actual
`200 OK` with John's account id, type and balance returned to Jane.

## Evidence
- `tests/api/test_accounts_api.py::test_cannot_read_another_users_account` (`xfail`, BUG-002)

## Suggested fix
In `store.get_account`, enforce ownership:
`if acc.customer_id != customer_id: raise BankError(403, "Forbidden")`.

## Notes
This is the highest-severity finding: it is a confidentiality breach, not just a
validation gap. It should block release until fixed.
