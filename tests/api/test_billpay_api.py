import pytest


@pytest.mark.api
def test_billpay_success(api):
    api.login("john", "demo123")
    r = api.bill_pay(10001, "Electric Co", 50)
    assert r.status_code == 200
    bal = {a["account_id"]: a["balance"] for a in api.accounts().json()}
    assert bal[10001] == 950.0


@pytest.mark.api
def test_billpay_insufficient_funds_rejected(api):
    api.login("john", "demo123")
    r = api.bill_pay(10001, "Electric Co", 999999)
    assert r.status_code == 400


@pytest.mark.api
@pytest.mark.xfail(
    reason="BUG-003: the payee name is not validated, so an empty payee is accepted.",
    strict=True,
)
def test_billpay_requires_payee(api):
    api.login("john", "demo123")
    r = api.bill_pay(10001, "", 50)
    assert r.status_code == 400
