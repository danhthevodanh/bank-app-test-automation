import pytest

from pages.login_page import LoginPage
from pages.overview_page import OverviewPage


@pytest.mark.ui
@pytest.mark.smoke
def test_valid_login_lands_on_overview(page, base_url):
    LoginPage(page, base_url).load().login("john", "demo123")
    assert "John Doe" in OverviewPage(page, base_url).welcome_text()


@pytest.mark.ui
def test_invalid_password_shows_error(page, base_url):
    login = LoginPage(page, base_url).load()
    login.login("john", "wrong")
    assert "Invalid" in (login.error_text() or "")


@pytest.mark.ui
def test_empty_credentials_show_error(page, base_url):
    login = LoginPage(page, base_url).load()
    login.login("", "")
    assert login.error_text() is not None
