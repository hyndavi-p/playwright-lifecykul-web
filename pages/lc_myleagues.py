from playwright.sync_api import Page

from pages.base_page import BasePage


class MyLeaguesPage(BasePage):

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

        self.tournament_home_btn = self.page.get_by_role(
            "button", name="Tournament Home"
        )

    def open_tournament_home(self):
        self.click(self.tournament_home_btn)
