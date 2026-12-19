import pytest

from pages.open_account_page import OpenAccountPage
from pages.overview_page import OverviewPage


@pytest.mark.ui
def test_open_checking_account(logged_in, base_url):
    page = logged_in
    opened = OpenAccountPage(page, base_url).load().open_account("CHECKING", 300)
    new_id = opened.opened_account_id()
    assert new_id is not None
    # The new account shows up on the overview with the right balance.
    overview = OverviewPage(page, base_url).load()
    assert new_id in overview.account_ids()
    assert overview.balance_of(new_id) == 300.0


@pytest.mark.ui
def test_open_account_negative_deposit_shows_error(logged_in, base_url):
    page = logged_in
    opened = OpenAccountPage(page, base_url).load().open_account("CHECKING", -50)
    assert opened.error_text() is not None
