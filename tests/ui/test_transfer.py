import pytest

from pages.overview_page import OverviewPage
from pages.transfer_page import TransferPage


@pytest.mark.ui
@pytest.mark.smoke
def test_transfer_updates_both_balances(logged_in, base_url):
    page = logged_in
    TransferPage(page, base_url).load().transfer(10001, 10002, 100)
    overview = OverviewPage(page, base_url).load()
    assert overview.balance_of(10001) == 900.0
    assert overview.balance_of(10002) == 5100.0


@pytest.mark.ui
def test_transfer_insufficient_funds_shows_error(logged_in, base_url):
    page = logged_in
    transfer = TransferPage(page, base_url).load().transfer(10001, 10002, 999999)
    assert "Insufficient" in (transfer.error_text() or "")


@pytest.mark.ui
@pytest.mark.xfail(
    reason="BUG-001: a negative transfer amount is accepted instead of being rejected.",
    strict=True,
)
def test_transfer_negative_amount_shows_error(logged_in, base_url):
    page = logged_in
    transfer = TransferPage(page, base_url).load().transfer(10001, 10002, -50)
    assert transfer.error_text() is not None
