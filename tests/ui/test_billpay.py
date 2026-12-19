import pytest

from pages.billpay_page import BillPayPage


@pytest.mark.ui
def test_billpay_success(logged_in, base_url):
    page = logged_in
    billpay = BillPayPage(page, base_url).load().pay(10001, "Water Co", 40)
    assert billpay.success_shown()


@pytest.mark.ui
@pytest.mark.xfail(
    reason="BUG-003: a bill payment with an empty payee is accepted.",
    strict=True,
)
def test_billpay_empty_payee_shows_error(logged_in, base_url):
    page = logged_in
    billpay = BillPayPage(page, base_url).load().pay(10001, "", 40)
    assert billpay.error_text() is not None
