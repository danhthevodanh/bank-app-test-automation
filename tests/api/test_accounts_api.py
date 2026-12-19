import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_list_accounts(api):
    api.login("john", "demo123")
    r = api.accounts()
    assert r.status_code == 200
    ids = {a["account_id"] for a in r.json()}
    assert ids == {10001, 10002}


@pytest.mark.api
def test_open_account(api):
    api.login("john", "demo123")
    r = api.open_account("CHECKING", 250)
    assert r.status_code == 201
    assert r.json()["balance"] == 250.0


@pytest.mark.api
def test_open_account_invalid_type_rejected(api):
    api.login("john", "demo123")
    r = api.open_account("CRYPTO", 100)
    assert r.status_code == 400


@pytest.mark.api
def test_open_account_negative_deposit_rejected(api):
    api.login("john", "demo123")
    r = api.open_account("CHECKING", -100)
    assert r.status_code == 400


@pytest.mark.api
@pytest.mark.xfail(
    reason="BUG-002: broken access control (IDOR) — ownership is not enforced on "
    "GET /api/accounts/{id}, so one user can read another user's account.",
    strict=True,
)
def test_cannot_read_another_users_account(api):
    api.login("jane", "demo123")   # Jane is customer C2
    r = api.account(10001)         # 10001 belongs to John (C1)
    assert r.status_code == 403
