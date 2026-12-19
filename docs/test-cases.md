# Test Cases — Demo Bank

Technique key: EP = equivalence partitioning, BVA = boundary value analysis,
DT = decision table, SEC = security. All cases are automated.

| ID | Area | Case | Technique | Expected | Priority | Automated test |
| --- | --- | --- | --- | --- | --- | --- |
| TC-01 | Login | Valid credentials | EP | Lands on overview, shows name | High | `ui/test_login.py::test_valid_login_lands_on_overview`, `api/test_auth_api.py::test_login_success` |
| TC-02 | Login | Wrong password | EP | Error shown / 401 | High | `ui/test_login.py::test_invalid_password_shows_error`, `api/test_auth_api.py::test_login_wrong_password` |
| TC-03 | Login | Empty credentials | EP | Error shown / 401 | Medium | `ui/test_login.py::test_empty_credentials_show_error`, `api/test_auth_api.py::test_login_empty_credentials` |
| TC-04 | Auth | Accounts require login | SEC | 401 without session | High | `api/test_auth_api.py::test_accounts_require_authentication` |
| TC-05 | Accounts | List own accounts | EP | Exactly the caller's accounts | High | `api/test_accounts_api.py::test_list_accounts` |
| TC-06 | Open account | Valid checking account | EP | 201 / shown on overview | Medium | `api/test_accounts_api.py::test_open_account`, `ui/test_open_account.py::test_open_checking_account` |
| TC-07 | Open account | Invalid type | EP | 400 | Low | `api/test_accounts_api.py::test_open_account_invalid_type_rejected` |
| TC-08 | Open account | Negative deposit | BVA | 400 / error | Medium | `api/test_accounts_api.py::test_open_account_negative_deposit_rejected`, `ui/test_open_account.py::test_open_account_negative_deposit_shows_error` |
| TC-09 | Transfer | Valid transfer | EP | Both balances update | High | `api/test_transfer_api.py::test_transfer_moves_money`, `ui/test_transfer.py::test_transfer_updates_both_balances` |
| TC-10 | Transfer | Insufficient funds | BVA | 400 / error, no change | High | `api/test_transfer_api.py::test_transfer_insufficient_funds_rejected`, `ui/test_transfer.py::test_transfer_insufficient_funds_shows_error` |
| TC-11 | Transfer | Source not owned | DT/SEC | 403 | High | `api/test_transfer_api.py::test_transfer_from_account_not_owned_rejected` |
| TC-12 | Transfer | Non-positive amount | BVA | 400 / error | High | `test_transfer_rejects_non_positive_amount` (**BUG-001**, xfail) |
| TC-13 | Accounts | Read another user's account | SEC | 403 | Critical | `test_cannot_read_another_users_account` (**BUG-002**, xfail) |
| TC-14 | Bill pay | Valid payment | EP | 200 / success | Medium | `api/test_billpay_api.py::test_billpay_success`, `ui/test_billpay.py::test_billpay_success` |
| TC-15 | Bill pay | Insufficient funds | BVA | 400 | Medium | `api/test_billpay_api.py::test_billpay_insufficient_funds_rejected` |
| TC-16 | Bill pay | Empty payee | EP | 400 / error | Medium | `test_billpay_requires_payee` (**BUG-003**, xfail) |

## Traceability

| Bug | Severity | Covering tests |
| --- | --- | --- |
| BUG-001 negative transfer | High | TC-12 (API ×2, UI ×1) |
| BUG-002 IDOR account access | Critical | TC-13 |
| BUG-003 empty payee | Medium | TC-16 (API, UI) |
