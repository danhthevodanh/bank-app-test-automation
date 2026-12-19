from __future__ import annotations

from .base_page import BasePage


class BillPayPage(BasePage):
    path = "/billpay"

    def pay(self, from_account: int, payee: str, amount) -> "BillPayPage":
        self.page.select_option("#from-account", str(from_account))
        self.page.fill("#payee", payee)
        self.page.fill("#amount", str(amount))
        self.page.click("#pay-btn")
        return self

    def success_shown(self) -> bool:
        return self.page.locator("#success-msg").count() > 0
