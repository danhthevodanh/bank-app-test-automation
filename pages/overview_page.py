from __future__ import annotations

from .base_page import BasePage


class OverviewPage(BasePage):
    path = "/overview"

    def welcome_text(self) -> str:
        return self.page.locator("#welcome").inner_text()

    def account_ids(self) -> list[int]:
        cells = self.page.locator("#accounts-table tbody .acc-id")
        return [int(cells.nth(i).inner_text()) for i in range(cells.count())]

    def balance_of(self, account_id: int) -> float:
        row = self.page.locator(f'#accounts-table tbody tr[data-account-id="{account_id}"]')
        text = row.locator(".acc-balance").inner_text()
        return float(text.replace(",", ""))
