from __future__ import annotations

from .base_page import BasePage


class TransferPage(BasePage):
    path = "/transfer"

    def transfer(self, from_account: int, to_account: int, amount) -> "TransferPage":
        self.page.select_option("#from-account", str(from_account))
        self.page.select_option("#to-account", str(to_account))
        self.page.fill("#amount", str(amount))
        self.page.click("#transfer-btn")
        return self

    def success_shown(self) -> bool:
        return self.page.locator("#success-msg").count() > 0
