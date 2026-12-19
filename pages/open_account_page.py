from __future__ import annotations

from .base_page import BasePage


class OpenAccountPage(BasePage):
    path = "/open-account"

    def open_account(self, acc_type: str, initial_balance) -> "OpenAccountPage":
        self.page.select_option("#acc-type", acc_type)
        self.page.fill("#initial-balance", str(initial_balance))
        self.page.click("#open-btn")
        return self

    def opened_account_id(self) -> int | None:
        el = self.page.locator("#opened-id")
        return int(el.inner_text()) if el.count() else None
