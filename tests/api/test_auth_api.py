import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_login_success(api):
    r = api.login("john", "demo123")
    assert r.status_code == 200
    assert r.json()["customer_id"] == "C1"


@pytest.mark.api
def test_login_wrong_password(api):
    r = api.login("john", "wrong")
    assert r.status_code == 401


@pytest.mark.api
def test_login_empty_credentials(api):
    r = api.login("", "")
    assert r.status_code == 401


@pytest.mark.api
def test_accounts_require_authentication(api):
    r = api.accounts()  # no login
    assert r.status_code == 401
