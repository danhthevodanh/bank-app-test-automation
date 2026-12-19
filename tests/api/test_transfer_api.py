import pytest


def _balances(api) -> dict[int, float]:
    return {a["account_id"]: a["balance"] for a in api.accounts().json()}


@pytest.mark.api
@pytest.mark.smoke
def test_transfer_moves_money(api):
    api.login("john", "demo123")
    r = api.transfer(10001, 10002, 100)
    assert r.status_code == 200
    bal = _balances(api)
    assert bal[10001] == 900.0
    assert bal[10002] == 5100.0


@pytest.mark.api
def test_transfer_insufficient_funds_rejected(api):
    api.login("john", "demo123")
    r = api.transfer(10001, 10002, 999999)
    assert r.status_code == 400
    assert _balances(api)[10001] == 1000.0  # unchanged


@pytest.mark.api
def test_transfer_from_account_not_owned_rejected(api):
    api.login("jane", "demo123")           # C2
    r = api.transfer(10001, 20001, 10)     # 10001 is John's
    assert r.status_code == 403


@pytest.mark.api
@pytest.mark.parametrize("amount", [0, -100])
@pytest.mark.xfail(
    reason="BUG-001: non-positive transfer amounts are accepted; a negative amount "
    "moves money the wrong way.",
    strict=True,
)
def test_transfer_rejects_non_positive_amount(api, amount):
    api.login("john", "demo123")
    r = api.transfer(10001, 10002, amount)
    assert r.status_code == 400
