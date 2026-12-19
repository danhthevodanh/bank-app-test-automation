"""UI-only helper: a page already logged in as John."""
from __future__ import annotations

import pytest

from pages.login_page import LoginPage


@pytest.fixture
def logged_in(page, base_url):
    LoginPage(page, base_url).load().login("john", "demo123")
    return page
