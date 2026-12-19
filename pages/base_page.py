"""Base page: every page object shares the Playwright page and the base URL.

No fixed waits (`sleep`) anywhere — Playwright auto-waits for elements, which is
what keeps the suite fast and non-flaky.
"""
from __future__ import annotations

from playwright.sync_api import Page


class BasePage:
    path = "/"

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def load(self):
        self.page.goto(self.base_url + self.path)
        return self

    def error_text(self) -> str | None:
        el = self.page.locator("#error-msg")
        return el.inner_text() if el.count() else None
